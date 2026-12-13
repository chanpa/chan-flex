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
