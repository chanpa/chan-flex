from datetime import date

import pytest
from playwright.async_api import async_playwright, expect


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
            await expect(
                page.get_by_role("link", name="Exercises", exact=True)
            ).to_be_visible()
            await expect(
                page.get_by_role("link", name="Programs", exact=True)
            ).to_be_visible()
            await expect(
                page.get_by_role("link", name="Sessions", exact=True)
            ).to_be_visible()
            await page.get_by_role("link", name="Settings", exact=True).click()
            await expect(page.get_by_role("heading", name="Settings")).to_be_visible()
            timezone_field = page.get_by_label("Time zone")
            await expect(timezone_field).to_have_value("Europe/Helsinki")
            await timezone_field.fill("America/Los_Angeles")
            await page.get_by_role("button", name="Save time zone").click()
            await expect(timezone_field).to_have_value("America/Los_Angeles")
            await page.reload()
            timezone_field = page.get_by_label("Time zone")
            await expect(timezone_field).to_have_value("America/Los_Angeles")
            await timezone_field.fill("Not/A_Zone")
            await page.get_by_role("button", name="Save time zone").click()
            await expect(page.get_by_role("alert")).to_be_visible()
            await expect(timezone_field).to_have_value("Not/A_Zone")
            await timezone_field.fill("Europe/Helsinki")
            await page.get_by_role("button", name="Save time zone").click()
            await expect(page.get_by_label("Time zone")).to_have_value(
                "Europe/Helsinki"
            )
            await expect(
                page.get_by_role("link", name="Progress", exact=True)
            ).to_be_visible()
            await page.get_by_role("link", name="Progress", exact=True).click()
            await expect(page.get_by_role("heading", name="Progress")).to_be_visible()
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
            await page.get_by_role("button", name="Toggle theme").click()
            await expect(page.locator("html")).to_have_class("light")
            await page.reload()
            await expect(page.locator("html")).to_have_class("light")

            await page.set_viewport_size({"width": 390, "height": 844})
            await page.get_by_role("button", name="Toggle theme").click()
            await page.locator('button[onclick="toggleMobileMenu()"]').click()
            mobile_menu = page.locator("#mobile-menu")
            await expect(mobile_menu).to_be_visible()
            await expect(
                mobile_menu.get_by_role("link", name="Progress")
            ).to_be_visible()
            await mobile_menu.get_by_role("link", name="Progress").click()
            await expect(page).to_have_url(f"{base_url}/progress")

            await page.get_by_role("button", name="Logout").click()
            await expect(
                page.get_by_role("link", name="Sign In", exact=True)
            ).to_be_visible()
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
            ).to_have_attribute("href", "/exercises")
            await expect(page.get_by_text("In Progress")).to_be_visible()
            await expect(page.get_by_text("Done")).to_have_count(2)
            await page.get_by_role("button", name="▶ Start").click()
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
                    name=f"Sessions · {current_session_date.strftime('%b %-d')}–{current_session_date.strftime('%b %-d, %Y')}",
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
                page.get_by_role("link", name="Go to Programs")
            ).to_have_attribute("href", "/programs")
        finally:
            await browser.close()
