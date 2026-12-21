import re
from urllib.parse import parse_qs, urlsplit

import pytest
from playwright.async_api import expect

pytestmark = pytest.mark.asyncio(loop_scope="session")


@pytest.mark.parametrize(("detail", "width"), [("Program", 1280), ("Workout", 390)])
async def test_progress_chart_and_table_keep_the_return_path(
    browser, browser_app, detail, width
):
    base_url = browser_app["base_url"]
    origin = f"/programs/{browser_app['program_id']}"
    if detail == "Workout":
        origin += f"/workouts/{browser_app['workout_id']}"
    page = await browser.new_page(viewport={"width": width, "height": 844})
    await page.context.add_cookies(
        [
            {
                "name": "session",
                "value": browser_app["session_cookie"],
                "url": base_url,
            }
        ]
    )
    await page.goto(base_url + origin)
    await page.get_by_role("link", name=f"View {detail} Progress").click()
    tabs = page.get_by_role("navigation", name="Progress views")
    await tabs.get_by_role("link", name="Overview").click()
    await page.wait_for_load_state()
    await page.get_by_label("Date range").select_option("4w")
    await expect(page).to_have_url(re.compile(r"[?&]range=4w\b"))
    filtered = page.url
    destinations = []
    for index, link in enumerate(
        [
            page.locator(".frequency-chart a").last,
            page.get_by_role("table", name="Training sessions by week")
            .get_by_role("link")
            .last,
        ]
    ):
        if index:
            await page.get_by_role("link", name="Show frequency table").click()
        await link.click()
        address = urlsplit(page.url)
        destinations.append((address.path, parse_qs(address.query)))
        await page.goto(page.url)
        await expect(page.get_by_label("Date range")).to_have_value("4w")
        await expect(page.locator("#focused-sessions a")).to_have_attribute(
            "href", f"/sessions/{browser_app['current_session_id']}"
        )
        back = tabs.get_by_role("link", name=f"Back to {detail}")
        await expect(back).to_have_attribute("href", origin)
        await back.click()
        await expect(page).to_have_url(base_url + origin)
        await page.goto(filtered)
    assert destinations[0] == destinations[1]


async def test_workout_progress_switches_metric_and_links_finished_attempts(
    browser,
    browser_app,
):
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
    await page.goto(
        f"{base_url}/progress/workouts?workout_id={browser_app['workout_id']}&range=all&metric=volume"
    )
    await expect(
        page.get_by_role("heading", name="Browser Test Workout")
    ).to_be_visible()
    await expect(page.get_by_role("cell", name="682 kg", exact=True)).to_be_visible()
    await expect(
        page.locator(f'td a[href="/sessions/{browser_app["current_session_id"]}"]')
    ).to_be_visible()
    await expect(
        page.get_by_text("Recorded Exercises or set counts changed")
    ).to_be_visible()
    await page.locator('select[name="metric"]').select_option("sets")
    await expect(page).to_have_url(
        f"{base_url}/progress/workouts?workout_id={browser_app['workout_id']}&range=all&metric=sets"
    )
    await expect(page.get_by_role("cell", name="3", exact=True).first).to_be_visible()
    await expect(page.locator('select[name="metric"]')).to_have_value("sets")


async def test_personal_records_agree_across_exercise_overview_and_finished_session(
    browser,
    browser_app,
):
    base_url = browser_app["base_url"]
    session_id = browser_app["current_session_id"]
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
    await page.goto(f"{base_url}/progress")
    await expect(
        page.get_by_role("heading", name="Recent personal records")
    ).to_be_visible()
    await expect(page.get_by_text("Playwright Bench Press").first).to_be_visible()
    await page.goto(f"{base_url}/progress?tab=exercises&q=Playwright%20Bench&range=all")
    await page.get_by_role("link", name="Playwright Bench Press").click()
    current_point = page.locator(f'svg a[href="#sets-{session_id}"]')
    await expect(current_point).to_have_attribute(
        "aria-label", re.compile("Personal record")
    )
    await expect(page.get_by_text("★ Weight record", exact=False).first).to_be_visible()
    await current_point.click()
    await page.locator(f'tr:target a[href="/sessions/{session_id}"]').click()
    await expect(page.get_by_text("Personal record", exact=False).first).to_be_visible()
    await expect(page.get_by_text("Training volume", exact=False).first).to_be_visible()


@pytest.mark.parametrize("width", [390, 1280])
async def test_review_next_targets(browser, browser_app, width):
    page = await browser.new_page(viewport={"width": width, "height": 844})
    base = browser_app["base_url"]
    await page.context.add_cookies(
        [{"name": "session", "value": browser_app["session_cookie"], "url": base}]
    )
    await page.goto(f"{base}/sessions/{browser_app['current_session_id']}")
    report_url = page.url
    opener = page.get_by_role("link", name="Next targets")
    await opener.click()
    dialog = page.get_by_role("dialog", name="Next targets")
    await expect(dialog).to_be_visible()
    await expect(page).to_have_url(report_url)
    await expect(dialog.get_by_role("button", name="Review changes")).to_be_disabled()
    await expect(page.locator("main")).to_contain_text("11 @ 62 kg")
    await page.get_by_label("Reps").first.fill("9")
    await page.get_by_role("button", name="Review changes").click()
    await expect(page.get_by_role("dialog", name="Apply next targets?")).to_be_visible()
    await expect(page.locator("main")).to_contain_text("1 × 9 reps")
    await page.get_by_role("button", name="Back", exact=True).click()
    await expect(page.get_by_label("Reps").first).to_have_value("9")
    await page.get_by_role("link", name="Cancel").click()
    await expect(opener).to_be_focused()
    await expect(page).to_have_url(report_url)
    await page.get_by_role("link", name="Next targets").click()
    await expect(page.get_by_label("Reps").first).to_have_value("8")
    await page.get_by_label("Weight · kg").first.fill("1.125")
    await page.get_by_role("button", name="+2.5 kg").first.click()
    await page.get_by_role("button", name="Review changes").click()
    await page.get_by_role("button", name="Apply changes").click()
    await page.get_by_role("link", name="Next targets").click()
    await expect(page.get_by_label("Weight · kg").first).to_have_value("3.625")
    await page.get_by_label("Weight · kg").first.fill("")
    await page.get_by_role("button", name="Review changes").click()
    await page.get_by_role("button", name="Apply changes").click()
    await expect(opener).to_be_visible()
    await expect(page).to_have_url(report_url)
    await (
        page.get_by_role("heading", name="Browser Test Workout")
        .get_by_role("link")
        .click()
    )
    workout_url = page.url
    await opener.click()
    await expect(dialog).to_be_visible()
    await expect(page).to_have_url(workout_url)
    await page.keyboard.press("Escape")
    await expect(opener).to_be_focused()
    await page.close()
