import asyncio
from datetime import date

import pytest
from browser_helpers import sign_in_locally, signed_in_page
from playwright.async_api import expect

from app.services.timezones import local_today

pytestmark = pytest.mark.asyncio(loop_scope="session")


async def open_account_menu(page):
    menu = page.locator("details.account-menu")
    if not await menu.evaluate("element => element.open"):
        await menu.locator("summary").click()
    return menu


async def open_account_theme_switch(page):
    await open_account_menu(page)
    return page.locator("#theme-toggle")


@pytest.mark.parametrize("width", [390, 1280])
async def test_main_breadcrumb_alignment(browser, browser_app, width):
    base = browser_app["base_url"]
    page = await browser.new_page(viewport={"width": width, "height": 844})
    await sign_in_locally(page, base)
    for path in ("/", "/programs", "/progress", "/sessions", "/discover/programs"):
        await page.goto(base + path)
        await page.evaluate("document.fonts.ready")
        header = await page.locator("body > header").bounding_box()
        crumb = await page.get_by_role("navigation", name="Breadcrumb").bounding_box()
        assert crumb["x"] == header["x"], path
        assert crumb["y"] == header["y"] + header["height"] + 16, path


async def test_local_sign_in_sign_out_navigation_and_theme(browser, browser_app):
    base_url = browser_app["base_url"]
    context = await browser.new_context(viewport={"width": 1280, "height": 900})
    page = await context.new_page()
    response = await page.goto(base_url)
    assert response is not None and response.status == 200
    sign_in = page.get_by_role("link", name="Sign in with Google")
    await expect(sign_in).to_have_attribute("href", "/auth/login")
    await sign_in.click()
    await expect(page.get_by_role("heading", name="Local")).to_be_visible()
    breadcrumb = page.locator('main > nav[aria-label="Breadcrumb"]:first-child')
    await expect(breadcrumb).to_have_text("/ Dashboard")
    await expect(breadcrumb).to_be_visible()
    links = ["Dashboard", "Library", "Progress", "Sessions", "Discover"]
    await expect(page.locator("header nav:visible a")).to_have_text(links)
    await expect(page.locator('header nav a[href="/settings"]')).to_have_count(0)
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
    await expect(page.get_by_label("Time zone")).to_have_value("Europe/Helsinki")
    await expect(page.get_by_role("link", name="Progress", exact=True)).to_be_visible()
    await page.get_by_role("link", name="Progress", exact=True).click()
    await expect(
        page.get_by_role("navigation", name="Breadcrumb").get_by_text(
            "Progress", exact=True
        )
    ).to_be_visible()
    await expect(page.get_by_role("heading", name="Sessions per week")).to_be_visible()
    await expect(page.get_by_role("heading", name="Training calendar")).to_be_visible()
    await expect(
        page.get_by_label("Activity intensity scale: 0, 1, 2, 3 or more sessions")
    ).to_be_visible()
    await page.get_by_role("button", name="Activity by day").click()
    await expect(
        page.get_by_role("table", name="Daily qualifying sessions during the past year")
    ).to_be_visible()
    await page.keyboard.press("Escape")
    await (await open_account_theme_switch(page)).click()
    await expect(page.locator("html")).to_have_class("light")
    await page.reload()
    await expect(page.locator("html")).to_have_class("light")
    await page.set_viewport_size({"width": 390, "height": 844})
    await (await open_account_theme_switch(page)).click()
    await page.keyboard.press("Escape")
    mobile_menu = page.get_by_role("navigation", name="Main")
    for link in await mobile_menu.get_by_role("link").all():
        bounds = await link.bounding_box()
        assert bounds and bounds["height"] >= 44 and bounds["y"] >= 740
    await expect(mobile_menu.get_by_role("link")).to_have_text(links)
    await expect(mobile_menu.get_by_role("link", name="Progress")).to_be_visible()
    await mobile_menu.get_by_role("link", name="Dashboard").click()
    await expect(breadcrumb).to_be_visible()
    await expect(breadcrumb).to_have_text("/ Dashboard")
    await mobile_menu.get_by_role("link", name="Progress").click()
    await expect(page).to_have_url(f"{base_url}/progress")
    await open_account_menu(page)
    await page.get_by_role("button", name="Log out").click()
    await expect(page.get_by_role("link", name="Sign In", exact=True)).to_be_visible()
    await expect(page.get_by_role("navigation", name="Main")).to_have_count(0)
    response = await page.goto(f"{base_url}/programs")
    assert response is not None and response.status == 403
    await expect(page.get_by_role("heading", name="Login required")).to_be_visible()
    await expect(
        page.locator("main").get_by_role("link", name="Sign In")
    ).to_have_attribute("href", "/auth/login")
    response = await page.goto(f"{base_url}/this-page-does-not-exist")
    assert response is not None and response.status == 404
    await expect(page.get_by_role("link", name="Go Back")).to_be_visible()
    await expect(page.get_by_role("link", name="Browse Exercises")).to_be_visible()


@pytest.mark.parametrize("width", [390, 1280])
async def test_dashboard_shortcuts_and_empty_state(browser, browser_app, width):
    base_url = browser_app["base_url"]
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
    await page.set_viewport_size({"width": width, "height": 844})
    active = page.get_by_role("region", name="Active Session")
    await expect(active).to_contain_text("0 efforts saved")
    await expect(active.get_by_role("progressbar")).to_have_attribute("max", "3")
    today = local_today("Europe/Helsinki")
    await expect(page.get_by_text(today.strftime("%A, %-d %B"))).to_be_visible()
    trend = page.get_by_role("link", name="See trends")
    await expect(trend).to_have_attribute("href", "/progress")
    recent = page.get_by_role("region", name="Recent Sessions")
    assert (await active.bounding_box())["y"] < (await recent.bounding_box())["y"]
    if width == 390:
        assert (await recent.bounding_box())["y"] < (await trend.bounding_box())["y"]
    else:
        assert (await active.bounding_box())["x"] < (await trend.bounding_box())["x"]
    stats = page.get_by_role("navigation", name="Training counts")
    await expect(stats).to_contain_text("Program")
    await expect(stats).to_contain_text("Workout")
    await expect(stats).to_contain_text("Exercises")
    # The seeded placement and shared exercises are not Library items.
    await expect(stats.locator("b")).to_have_text(["1", "0", "0"])
    for index, path in enumerate(("/programs/mine", "/workouts", "/exercises")):
        await expect(stats.get_by_role("link").nth(index)).to_have_attribute(
            "href", path
        )
    await expect(active).to_contain_text("Browser Test Program")
    clock = active.locator("time")
    await expect(clock).to_be_visible()
    await expect(clock).not_to_have_text(await clock.inner_text())
    await expect(page.get_by_role("link", name="Browser Test Program")).to_be_visible()
    await expect(
        page.get_by_role("link", name="Browser Test Workout", exact=True)
    ).to_be_visible()
    create = stats.locator("summary", has_text="Create")
    await create.press("Enter")
    dialog = page.get_by_role("dialog", name="Create")
    close = dialog.get_by_role("button", name="Close")
    await expect(close).to_be_focused()
    await page.keyboard.press("Tab")
    first = dialog.get_by_role("link", name="New Program", exact=True)
    await expect(first).to_be_focused()
    await expect(first).to_have_attribute("href", "/programs/new")
    await page.keyboard.press("Escape")
    await expect(dialog).to_be_hidden()
    await expect(create).to_be_focused()
    await expect(page.get_by_role("link", name="Browse Exercises")).to_have_attribute(
        "href", "/discover/exercises"
    )
    await expect(active).to_contain_text("In progress")
    await expect(page.get_by_text("Done")).to_have_count(2)
    await page.get_by_role("link", name="Resume session").click()
    await expect(page).to_have_url(
        f"{base_url}/sessions/{browser_app['active_session_id']}"
    )
    await page.goto(base_url)
    await active.get_by_role("link", name="Resume workout").click()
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
    await expect(page).to_have_url(f"{base_url}/programs/{browser_app['program_id']}")
    await page.goto(f"{base_url}/progress")
    current_session_date = date.fromisoformat(browser_app["current_session_local_date"])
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
    ).to_have_attribute("href", f"/sessions/{browser_app['current_session_id']}")
    await context.clear_cookies()
    await page.goto(base_url)
    await page.get_by_role("link", name="Sign in with Google").click()
    await expect(page.get_by_role("heading", name="Local")).to_be_visible()
    await create.click()
    await expect(first).to_be_visible()
    await close.click()
    await expect(create).to_be_focused()
    await expect(page.get_by_text("No sessions yet")).to_be_visible()
    await expect(page.get_by_role("link", name="Go to Library")).to_have_attribute(
        "href", "/programs"
    )


async def test_contextual_progress_shortcuts_and_return_navigation(
    browser, browser_app
):
    base_url = browser_app["base_url"]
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
    trend = page.get_by_role("region", name="Weekly activity")
    await expect(trend.get_by_text("Current streak")).to_be_visible()
    await expect(trend.get_by_role("listitem")).to_have_count(8)
    await expect(
        page.get_by_role("link", name="View Progress activity")
    ).to_have_attribute("href", "/progress?range=1y")
    await page.get_by_role("link", name="View Progress activity").click()
    await expect(page).to_have_url(f"{base_url}/progress?range=1y")
    await page.goto(f"{base_url}/discover/exercises/{browser_app['exercise_id']}")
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
    back = page.get_by_role("link", name="Back to Workout")
    await expect(back.locator("svg")).to_be_visible()
    await back.click()
    await expect(page).to_have_url(
        f"{base_url}/programs/{browser_app['program_id']}/workouts/{browser_app['workout_id']}"
    )
    await page.goto(f"{base_url}/programs/{browser_app['program_id']}")
    await page.get_by_role("link", name="View Program Progress").click()
    await expect(page).to_have_url(
        f"{base_url}/progress/programs?program_id={browser_app['program_id']}&return_to=%2Fprograms%2F{browser_app['program_id']}"
    )
    await page.get_by_role("link", name="Back to Program").click()
    await expect(page).to_have_url(f"{base_url}/programs/{browser_app['program_id']}")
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
    await expect(page.get_by_role("link", name="View Program Progress")).to_be_visible()
    await page.get_by_role("link", name="View Program Progress").click()
    await expect(page.get_by_role("link", name="Back to Program")).to_be_visible()
    await page.goto(f"{base_url}/discover/exercises/{browser_app['exercise_id']}")
    await expect(
        page.get_by_role("link", name="Track personal progress")
    ).to_be_visible()
    await page.get_by_role("link", name="Track personal progress").click()
    await expect(page.get_by_role("link", name="Back to Exercise")).to_be_visible()
    await (await open_account_theme_switch(page)).click()
    await expect(page.locator("html")).not_to_have_class("light")
    await page.goto(
        f"{base_url}/programs/{browser_app['program_id']}/workouts/{browser_app['workout_id']}"
    )
    await expect(page.get_by_role("link", name="View Workout Progress")).to_be_visible()
    await page.get_by_role("link", name="View Workout Progress").click()
    await expect(page.get_by_role("link", name="Back to Workout")).to_be_visible()
    await page.set_viewport_size({"width": 1280, "height": 900})
    await (await open_account_theme_switch(page)).click()
    await expect(page.locator("html")).to_have_class("light")
    await page.goto(f"{base_url}/programs/{browser_app['program_id']}")
    await expect(page.get_by_role("link", name="View Program Progress")).to_be_visible()
    await page.get_by_role("link", name="View Program Progress").click()
    await expect(page.get_by_role("link", name="Back to Program")).to_be_visible()


@pytest.mark.parametrize("width", [320, 390, 781, 1280])
async def test_theme_and_account_keyboard_navigation(browser, browser_app, width):
    page = await browser.new_page(viewport={"width": width, "height": 568})
    base = browser_app["base_url"]
    await page.goto(base)
    await expect(page.locator("body")).to_have_css(
        "background-color", "rgb(11, 13, 14)"
    )
    await page.get_by_role("link", name="Sign in with Google").click()
    trigger = page.get_by_label("Account menu for Local")
    await trigger.press("Enter")
    saved = page.get_by_role("dialog").get_by_role("link", name="Saved Programs")
    await expect(saved.locator("svg").first).to_have_css("width", "46px")
    await expect(saved.locator("svg").last).to_have_css("width", "16px")
    settings = page.get_by_role("link", name="Settings", exact=True)
    await page.keyboard.press("Tab")
    await expect(settings).to_be_focused()
    await page.keyboard.press("Escape")
    await expect(trigger).to_be_focused()
    await expect(settings).to_be_hidden()
    await trigger.press("Enter")
    await settings.press("Enter")
    zone = page.get_by_label("Time zone")
    await zone.select_option("Asia/Tokyo")
    await page.get_by_role("button", name="Switch to light mode").click()
    await expect(zone).to_have_value("Asia/Tokyo")
    await trigger.press("Enter")
    await expect(
        page.get_by_role("dialog").get_by_role("button", name="Switch to dark mode")
    ).to_be_visible()
    await page.keyboard.press("Escape")
    await expect(page.get_by_role("button", name="Switch to dark mode")).to_be_visible()
    await page.reload()
    await expect(page.locator("body")).to_have_css(
        "background-color", "rgb(241, 244, 241)"
    )
    assert await page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    await trigger.press("Enter")
    await page.get_by_role("button", name="Log out").press("Enter")
    await page.get_by_role("link", name="Sign in with Google").click()
    await expect(page.locator("body")).to_have_css(
        "background-color", "rgb(241, 244, 241)"
    )
    await page.context.close()


async def test_featured_workout_and_current_schedule(browser, browser_app):
    base = browser_app["base_url"]
    page = await signed_in_page(browser, browser_app, 390)
    await page.request.post(
        f"{base}/sessions/{browser_app['active_session_id']}/abandon"
    )
    await page.goto(base)
    card = page.get_by_role("article", name="Browser Test Program")
    preview = card.get_by_role("link", name="Preview")
    await expect(preview).to_have_attribute(
        "href",
        f"/programs/{browser_app['program_id']}/workouts/{browser_app['workout_id']}",
    )
    await expect(card).to_contain_text("3 sets")
    await expect(card).to_contain_text("~3 min")
    await expect(card.locator("header")).to_be_hidden()
    await card.locator(".feature-controls > summary").click()
    assert (await preview.bounding_box())["y"] < (
        await card.locator("header").bounding_box()
    )["y"]
    await page.goto(base + "/programs")
    await card.get_by_role("link", name="Schedule", exact=True).click()
    sheet = page.get_by_role("dialog", name="Weekly schedule")
    await expect(sheet).to_be_visible()
    await expect(sheet.get_by_role("combobox")).to_have_count(7)
    monday = sheet.get_by_label("Monday")
    flexible = await monday.evaluate("field => getComputedStyle(field).backgroundColor")
    await monday.select_option(label="Browser Test Workout")
    await expect(monday).not_to_have_css("background-color", flexible)
    await sheet.get_by_role("button", name="Clear week").click()
    await expect(monday).to_have_value("")
    await expect(monday).to_have_css("background-color", flexible)
    await monday.select_option(label="Browser Test Workout")
    await sheet.get_by_role("button", name="Save schedule").click()
    await expect(page).to_have_url(base + "/programs")
    await card.get_by_label("Monday, Browser Test Workout").click()
    await expect(monday).to_be_focused()
    await expect(monday).not_to_have_css("background-color", flexible)
    await sheet.get_by_role("button", name="Clear schedule").click()
    await expect(card.get_by_label("Monday, Browser Test Workout")).to_have_count(0)


async def test_create_links_without_javascript(browser, browser_app):
    base = browser_app["base_url"]
    page = await browser.new_page(
        java_script_enabled=False, viewport={"width": 320, "height": 568}
    )
    await page.goto(base)
    await page.get_by_role("link", name="Sign in with Google").click()
    for path in ("/", "/programs"):
        await page.goto(base + path)
        await page.get_by_text("Create", exact=True).click()
        for item in ("Program", "Workout", "Exercise"):
            link = page.get_by_role("link", name=f"New {item}", exact=True)
            await expect(link).to_be_in_viewport(ratio=1)
            await expect(link).to_have_attribute("href", f"/{item.lower()}s/new")
        await page.get_by_role("link", name="New Exercise", exact=True).click()
        await expect(page).to_have_url(base + "/exercises/new")


async def test_account_links_without_javascript(browser, browser_app):
    base = browser_app["base_url"]
    page = await browser.new_page(
        java_script_enabled=False, viewport={"width": 320, "height": 568}
    )
    await page.goto(base)
    await page.get_by_role("link", name="Sign in with Google").click()
    await page.get_by_title("Change weekly goal").click()
    await expect(page).to_have_url(base + "/settings#weekly-goal")
    await page.get_by_label("Weekly goal", exact=True).select_option("5")
    await page.get_by_role("button", name="Save weekly goal").click()
    await expect(page.get_by_title("Change weekly goal")).to_have_accessible_name(
        "0 of 5 sessions. Change weekly goal"
    )
    await page.goto(base + "/unavailable")
    await page.locator("summary.account-menu-trigger").click()
    await page.get_by_role("link", name="Settings", exact=True).click()
    await expect(page.get_by_label("Time zone")).to_be_visible()
    trigger = page.get_by_label("Account menu for Local")
    await trigger.press("Enter")
    await expect(page.get_by_role("link", name="Saved Programs")).to_have_attribute(
        "href", "/programs/saved"
    )
    await page.get_by_role("link", name="Training preferences").press("Enter")
    await expect(page).to_have_url(base + "/settings#weekly-goal")
    await expect(page.get_by_role("link", name="Training preferences")).to_contain_text(
        "5 sessions per week"
    )
    await page.get_by_role("button", name="Log out").press("Enter")
    await expect(page.get_by_role("link", name="Sign in with Google")).to_be_visible()
    await expect(page.get_by_role("navigation", name="Main")).to_have_count(0)
    await page.context.close()


@pytest.mark.parametrize(
    ("path", "label"),
    [("weight-step", "Save increment"), ("hold", "Save timer settings")],
)
async def test_settings_announces_native_save(browser, browser_app, path, label):
    page = await signed_in_page(browser, browser_app)
    await page.goto(browser_app["base_url"] + "/settings")
    release = asyncio.Event()

    async def delay(route):
        await release.wait()
        await route.continue_()

    url = browser_app["base_url"] + "/settings/" + path
    await page.route(url, delay)
    save = page.get_by_role("button", name=label)
    try:
        async with page.expect_request(url) as pending:
            # Read the live regions synchronously before navigation replaces the form.
            result = await save.evaluate("""button => {
                button.click();
                const statuses = [...button.form.querySelectorAll('[role=status]')];
                return {
                    disabled: button.disabled,
                    visible: statuses.filter(item => item.checkVisibility())
                                     .map(item => item.textContent)
                };
            }""")
        assert (await pending.value).method == "POST"
        assert result["disabled"]
        assert "Saving…" in result["visible"]
    finally:
        release.set()
    await expect(save).to_be_enabled()
