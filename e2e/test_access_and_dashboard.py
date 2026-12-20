from datetime import date

import pytest
from playwright.async_api import async_playwright, expect


async def open_account_menu(page):
    menu = page.locator("details.account-menu")
    if not await menu.evaluate("element => element.open"):
        await menu.locator("summary").click()
    return menu


async def open_account_theme_switch(page):
    await open_account_menu(page)
    return page.locator("#theme-toggle")


@pytest.mark.asyncio
async def test_local_sign_in_sign_out_navigation_and_theme(browser_app):
    base_url = browser_app["base_url"]
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
            context = await browser.new_context(viewport={"width": 1280, "height": 900})
            page = await context.new_page()
            await page.goto(base_url)
            await page.get_by_role("link", name="Sign in with Google").click()
            await expect(page.get_by_role("heading", name="Local")).to_be_visible()
            breadcrumb = page.locator('main > nav[aria-label="Breadcrumb"]:first-child')
            await expect(breadcrumb).to_have_text("/ Dashboard")
            await expect(breadcrumb).to_be_visible()
            links = ["Dashboard", "Library", "Progress", "Sessions", "Discover"]
            await expect(page.locator("header nav:visible a")).to_have_text(links)
            await expect(page.locator('header nav a[href="/settings"]')).to_have_count(
                0
            )
            menu = await open_account_menu(page)
            await menu.get_by_role("link", name="Settings", exact=True).click()
            await expect(page.get_by_role("heading", name="Settings")).to_be_visible()
            timezone_field = page.get_by_label("Time zone")
            await expect(timezone_field).to_have_value("Europe/Helsinki")
            await timezone_field.select_option("America/Los_Angeles")
            await page.get_by_role("button", name="Save time zone").click()
            await expect(timezone_field).to_have_value("America/Los_Angeles")
            await page.reload()
            timezone_field = page.get_by_label("Time zone")
            await expect(timezone_field).to_have_value("America/Los_Angeles")
            await timezone_field.select_option("Europe/Helsinki")
            await page.get_by_role("button", name="Save time zone").click()
            await expect(page.get_by_label("Time zone")).to_have_value(
                "Europe/Helsinki"
            )
            await expect(
                page.get_by_role("link", name="Progress", exact=True)
            ).to_be_visible()
            await page.get_by_role("link", name="Progress", exact=True).click()
            await expect(
                page.get_by_role("navigation", name="Breadcrumb").get_by_text(
                    "Progress", exact=True
                )
            ).to_be_visible()
            await expect(
                page.get_by_role("heading", name="Weekly sessions")
            ).to_be_visible()
            await expect(
                page.get_by_role("heading", name="Daily activity · past year")
            ).to_be_visible()
            await expect(
                page.get_by_label(
                    "Activity intensity scale: 0, 1, 2, 3 or more sessions"
                )
            ).to_be_visible()
            await page.get_by_text("Daily activity table").click()
            await expect(
                page.get_by_role(
                    "table", name="Daily qualifying sessions during the past year"
                )
            ).to_be_visible()
            await (await open_account_theme_switch(page)).click()
            await expect(page.locator("html")).to_have_class("light")
            await page.reload()
            await expect(page.locator("html")).to_have_class("light")

            await page.set_viewport_size({"width": 390, "height": 844})
            await (await open_account_theme_switch(page)).click()
            await page.locator('button[onclick="toggleMobileMenu()"]').click()
            mobile_menu = page.locator("#mobile-menu")
            await expect(mobile_menu.get_by_role("link")).to_have_text(links)
            await expect(
                mobile_menu.get_by_role("link", name="Progress")
            ).to_be_visible()
            await mobile_menu.get_by_role("link", name="Dashboard").click()
            await expect(breadcrumb).to_be_visible()
            await expect(breadcrumb).to_have_text("/ Dashboard")
            await page.locator('button[onclick="toggleMobileMenu()"]').click()
            await mobile_menu.get_by_role("link", name="Progress").click()
            await expect(page).to_have_url(f"{base_url}/progress")

            await open_account_menu(page)
            await page.get_by_role("button", name="Log out").click()
            await expect(
                page.get_by_role("link", name="Sign In", exact=True)
            ).to_be_visible()
            await expect(
                page.get_by_role("button", name="Navigation menu")
            ).to_have_count(0)
            response = await page.goto(f"{base_url}/programs")
            assert response is not None and response.status == 403
            await expect(
                page.get_by_role("heading", name="Login required")
            ).to_be_visible()
            await expect(
                page.locator("main").get_by_role("link", name="Sign In")
            ).to_have_attribute("href", "/auth/login")

            response = await page.goto(f"{base_url}/this-page-does-not-exist")
            assert response is not None and response.status == 404
            await expect(page.get_by_role("link", name="Go Back")).to_be_visible()
            await expect(
                page.get_by_role("link", name="Browse Exercises")
            ).to_be_visible()
        finally:
            await browser.close()


@pytest.mark.asyncio
async def test_dashboard_shortcuts_and_empty_state(browser_app):
    base_url = browser_app["base_url"]
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
            context = await browser.new_context()
            await context.add_cookies(
                [
                    {
                        "name": "session",
                        "value": browser_app["session_cookie"],
                        "url": base_url,
                    }
                ]
            )
            page = await context.new_page()
            await page.goto(base_url)
            await expect(page.get_by_role("heading", name="Playwright")).to_be_visible()
            stats = page.locator("main > div.grid-cols-3")
            await expect(stats).to_contain_text("Program")
            await expect(stats).to_contain_text("Workout")
            await expect(stats).to_contain_text("Exercises")
            await expect(stats.locator("p.display").nth(0)).to_have_text("1")
            await expect(stats.locator("p.display").nth(1)).to_have_text("1")
            await expect(
                page.get_by_role("link", name="Browser Test Program")
            ).to_be_visible()
            await expect(
                page.get_by_role("link", name="Browser Test Workout", exact=True)
            ).to_be_visible()
            await expect(
                page.get_by_role("link", name="New Program")
            ).to_have_attribute("href", "/programs/new")
            await expect(
                page.get_by_role("link", name="Browse Exercises")
            ).to_have_attribute("href", "/discover/exercises")
            await expect(page.get_by_text("In Progress")).to_be_visible()
            await expect(page.get_by_text("Done")).to_have_count(2)
            await page.get_by_role(
                "button", name="Start next workout: Browser Test Workout"
            ).click()
            await expect(page).to_have_url(
                f"{base_url}/sessions/{browser_app['active_session_id']}"
            )
            await page.goto(base_url)
            await page.get_by_text("In Progress").locator("xpath=ancestor::a").click()
            await expect(page).to_have_url(
                f"{base_url}/sessions/{browser_app['active_session_id']}"
            )
            await page.goto(base_url)
            await page.get_by_text("Done").first.locator("xpath=ancestor::a").click()
            await expect(page).to_have_url(
                f"{base_url}/sessions/{browser_app['current_session_id']}"
            )
            await page.goto(base_url)
            await page.get_by_role("link", name="Browser Test Program").click()
            await expect(page).to_have_url(
                f"{base_url}/programs/{browser_app['program_id']}"
            )
            await page.goto(f"{base_url}/progress")
            current_session_date = date.fromisoformat(
                browser_app["current_session_local_date"]
            )
            await page.get_by_role(
                "link",
                name=f"{browser_app['current_session_local_label']}: 1 session. View sessions",
            ).click()
            await expect(
                page.get_by_role(
                    "heading",
                    name=f"Sessions on {current_session_date.strftime('%b %-d, %Y')}",
                )
            ).to_be_visible()
            await expect(
                page.get_by_role("link", name="Browser Test Workout", exact=True)
            ).to_have_attribute(
                "href", f"/sessions/{browser_app['current_session_id']}"
            )

            await context.clear_cookies()
            await page.goto(base_url)
            await page.get_by_role("link", name="Sign in with Google").click()
            await expect(page.get_by_role("heading", name="Local")).to_be_visible()
            await expect(page.get_by_role("link", name="New Program")).to_be_visible()
            await expect(page.get_by_text("No sessions yet")).to_be_visible()
            await expect(
                page.get_by_role("link", name="Go to Library")
            ).to_have_attribute("href", "/programs")
        finally:
            await browser.close()


@pytest.mark.asyncio
async def test_contextual_progress_shortcuts_and_return_navigation(browser_app):
    base_url = browser_app["base_url"]
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
            context = await browser.new_context(viewport={"width": 1280, "height": 900})
            await context.add_cookies(
                [
                    {
                        "name": "session",
                        "value": browser_app["session_cookie"],
                        "url": base_url,
                    }
                ]
            )
            page = await context.new_page()
            await page.goto(base_url)
            chart = page.get_by_role(
                "img", name="Daily training activity during the past year"
            )
            await expect(chart).to_be_visible()
            await expect(
                page.get_by_role("link", name="View Progress activity")
            ).to_have_attribute("href", "/progress?range=1y")
            await page.get_by_role("link", name="View Progress activity").click()
            await expect(page).to_have_url(f"{base_url}/progress?range=1y")

            await page.goto(
                f"{base_url}/discover/exercises/{browser_app['exercise_id']}"
            )
            exercise_progress = page.get_by_role("link", name="Track personal progress")
            await expect(exercise_progress).to_be_visible()
            await exercise_progress.click()
            await expect(page).to_have_url(
                f"{base_url}/progress/exercises?exercise_id={browser_app['exercise_id']}&return_to=%2Fdiscover%2Fexercises%2F{browser_app['exercise_id']}"
            )
            await expect(
                page.get_by_role("heading", name="Playwright Bench Press")
            ).to_be_visible()
            await page.get_by_role("link", name="Back to Exercise").click()
            await expect(page).to_have_url(
                f"{base_url}/discover/exercises/{browser_app['exercise_id']}"
            )

            await page.goto(
                f"{base_url}/programs/{browser_app['program_id']}/workouts/{browser_app['workout_id']}"
            )
            await page.get_by_role("link", name="View Workout Progress").click()
            await expect(page).to_have_url(
                f"{base_url}/progress/workouts?workout_id={browser_app['workout_id']}&return_to=%2Fprograms%2F{browser_app['program_id']}%2Fworkouts%2F{browser_app['workout_id']}"
            )
            await page.get_by_role("link", name="Back to Workout").click()
            await expect(page).to_have_url(
                f"{base_url}/programs/{browser_app['program_id']}/workouts/{browser_app['workout_id']}"
            )

            await page.goto(f"{base_url}/programs/{browser_app['program_id']}")
            await page.get_by_role("link", name="View Program Progress").click()
            await expect(page).to_have_url(
                f"{base_url}/progress/programs?program_id={browser_app['program_id']}&return_to=%2Fprograms%2F{browser_app['program_id']}"
            )
            await page.get_by_role("link", name="Back to Program").click()
            await expect(page).to_have_url(
                f"{base_url}/programs/{browser_app['program_id']}"
            )

            await page.goto(f"{base_url}/sessions/{browser_app['current_session_id']}")
            await page.get_by_role(
                "link", name="Open personal Progress for this Exercise"
            ).first.click()
            await expect(page).to_have_url(
                f"{base_url}/progress/exercises?exercise_id={browser_app['exercise_id']}&return_to=%2Fsessions%2F{browser_app['current_session_id']}"
            )
            await page.get_by_role("link", name="Back to Finished Session").click()
            await expect(page).to_have_url(
                f"{base_url}/sessions/{browser_app['current_session_id']}"
            )

            await page.set_viewport_size({"width": 390, "height": 844})
            await (await open_account_theme_switch(page)).click()
            await expect(page.locator("html")).to_have_class("light")
            await page.goto(f"{base_url}/programs/{browser_app['program_id']}")
            await expect(
                page.get_by_role("link", name="View Program Progress")
            ).to_be_visible()
            await page.get_by_role("link", name="View Program Progress").click()
            await expect(
                page.get_by_role("link", name="Back to Program")
            ).to_be_visible()

            await page.goto(
                f"{base_url}/discover/exercises/{browser_app['exercise_id']}"
            )
            await expect(
                page.get_by_role("link", name="Track personal progress")
            ).to_be_visible()
            await page.get_by_role("link", name="Track personal progress").click()
            await expect(
                page.get_by_role("link", name="Back to Exercise")
            ).to_be_visible()

            await (await open_account_theme_switch(page)).click()
            await expect(page.locator("html")).not_to_have_class("light")
            await page.goto(
                f"{base_url}/programs/{browser_app['program_id']}/workouts/{browser_app['workout_id']}"
            )
            await expect(
                page.get_by_role("link", name="View Workout Progress")
            ).to_be_visible()
            await page.get_by_role("link", name="View Workout Progress").click()
            await expect(
                page.get_by_role("link", name="Back to Workout")
            ).to_be_visible()

            await page.set_viewport_size({"width": 1280, "height": 900})
            await (await open_account_theme_switch(page)).click()
            await expect(page.locator("html")).to_have_class("light")
            await page.goto(f"{base_url}/programs/{browser_app['program_id']}")
            await expect(
                page.get_by_role("link", name="View Program Progress")
            ).to_be_visible()
            await page.get_by_role("link", name="View Program Progress").click()
            await expect(
                page.get_by_role("link", name="Back to Program")
            ).to_be_visible()
        finally:
            await browser.close()
