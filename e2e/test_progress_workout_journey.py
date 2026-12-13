import re

import pytest
from playwright.async_api import async_playwright, expect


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
