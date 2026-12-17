import re
from urllib.parse import parse_qs, urlsplit

import pytest
from playwright.async_api import async_playwright, expect


@pytest.mark.asyncio
@pytest.mark.parametrize(("detail", "width"), [("Program", 1280), ("Workout", 390)])
async def test_progress_chart_and_table_keep_the_return_path(
    browser_app, detail, width
):
    base_url = browser_app["base_url"]
    origin = f"/programs/{browser_app['program_id']}"
    if detail == "Workout":
        origin += f"/workouts/{browser_app['workout_id']}"
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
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
            for link in [
                page.locator(".frequency-chart a").last,
                page.get_by_role("table", name="Training sessions by week")
                .get_by_role("link")
                .last,
            ]:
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
        finally:
            await browser.close()


@pytest.mark.asyncio
async def test_workout_progress_switches_metric_and_links_finished_attempts(
    browser_app,
):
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
            await page.goto(
                f"{base_url}/progress/workouts?workout_id={browser_app['workout_id']}&range=all&metric=volume"
            )

            await expect(
                page.get_by_role("heading", name="Browser Test Workout")
            ).to_be_visible()
            await expect(page.get_by_text("682 kg", exact=True)).to_be_visible()
            await expect(
                page.locator(
                    f'td a[href="/sessions/{browser_app["current_session_id"]}"]'
                )
            ).to_be_visible()
            await expect(
                page.get_by_text("Recorded Exercises or set counts changed")
            ).to_be_visible()

            await page.locator('select[name="metric"]').select_option("sets")
            await expect(page).to_have_url(
                f"{base_url}/progress/workouts?workout_id={browser_app['workout_id']}&range=all&metric=sets"
            )
            await expect(
                page.get_by_role("cell", name="3", exact=True).first
            ).to_be_visible()
            await expect(page.locator('select[name="metric"]')).to_have_value("sets")
        finally:
            await browser.close()


@pytest.mark.asyncio
async def test_personal_records_agree_across_exercise_overview_and_finished_session(
    browser_app,
):
    base_url = browser_app["base_url"]
    session_id = browser_app["current_session_id"]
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
            await page.goto(f"{base_url}/progress")
            await expect(
                page.get_by_role("heading", name="Recent personal records")
            ).to_be_visible()
            await expect(
                page.get_by_text("Playwright Bench Press").first
            ).to_be_visible()

            await page.goto(
                f"{base_url}/progress?tab=exercises&q=Playwright%20Bench&range=all"
            )
            await page.get_by_role("link", name="Playwright Bench Press").click()
            current_point = page.locator(f'a[href="/sessions/{session_id}"]').first
            await expect(current_point).to_have_attribute(
                "aria-label", re.compile("Personal record")
            )
            await expect(
                page.get_by_text("★ Weight record", exact=False).first
            ).to_be_visible()

            await page.goto(f"{base_url}/sessions/{session_id}")
            await expect(
                page.get_by_text("Personal record", exact=False).first
            ).to_be_visible()
            await expect(
                page.get_by_text("Training volume", exact=False).first
            ).to_be_visible()
        finally:
            await browser.close()
