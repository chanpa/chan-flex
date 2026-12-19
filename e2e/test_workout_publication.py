import pytest
from playwright.async_api import async_playwright, expect


@pytest.mark.asyncio
async def test_publish_workout_variation_on_phone(browser_app):
    base = browser_app["base_url"]
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
            page = await browser.new_page(viewport={"width": 390, "height": 844})
            page.set_default_timeout(5000)
            await page.context.add_cookies(
                [
                    {
                        "name": "session",
                        "value": browser_app["session_cookie"],
                        "url": base,
                    }
                ]
            )
            await page.goto(base + "/programs/discover")
            await (
                page.get_by_role("navigation", name="Discover destinations")
                .get_by_role("link", name="Workouts")
                .click()
            )
            await page.locator('a[href="/workouts/discover/full-body-ab-1"]').click()
            await page.get_by_role("button", name="Create personal copy").click()
            source = page.url
            anchor = await page.locator(
                "[data-workout-exercise-id]"
            ).first.get_attribute("data-workout-exercise-id")
            await page.request.post(
                base + "/exercises",
                form={
                    "name": "Quiet swim",
                    "exercise_type": "cardio",
                    "activity_type": "swimming",
                    "instructions": "Gentle kick",
                },
            )
            [private] = await (
                await page.request.get(base + "/exercises/search?q=Quiet+swim")
            ).json()
            assert (
                await page.request.post(
                    page.url + "/exercises",
                    form={
                        "exercise_id": private["id"],
                        "duration": "00:10:00",
                        "alternative_to": anchor,
                    },
                )
            ).ok
            await page.get_by_role("link", name="Publish Workout").click()
            await page.get_by_label("Public author name").fill("Mobile coach")
            await page.get_by_label("Recommended frequency").fill("Every other day")
            await page.get_by_role("button", name="Preview publication").click()
            await expect(
                page.get_by_role("link", name="Replace Quiet swim")
            ).to_be_visible()
            await page.get_by_label("Publish Quiet swim").check()
            await page.get_by_role("button", name="Preview all publications").click()
            await expect(page.get_by_text("Gentle kick").first).to_be_visible()
            await expect(
                page.get_by_text("Variation based on Full Body A by Chan Flex")
            ).to_be_visible()
            await page.get_by_role("button", name="Confirm publication").click()
            await expect(page.get_by_text("By Mobile coach").first).to_be_visible()
            public = page.url
            await page.goto(source)
            await page.get_by_role("button", name="Archive Workout").click()
            await page.goto(base + "/programs/published")
            await (
                page.get_by_role("navigation", name="Content type")
                .get_by_role("link", name="Workouts")
                .click()
            )
            published = page.url
            archived = page.get_by_role("link", name="View archived Workout")
            await expect(archived).to_be_visible()
            await expect(page.get_by_role("link", name="Preview update")).to_have_count(
                0
            )
            await page.get_by_role("button", name="Withdraw").click()
            await expect(
                page.get_by_role("link", name="Review and republish")
            ).to_have_count(0)
            await archived.click()
            await expect(page).to_have_url(source)
            await page.get_by_role("button", name="Restore Workout").click()
            await page.goto(published)
            await page.get_by_role("link", name="Review and republish").click()
            await expect(page.get_by_label("Recommended frequency")).to_have_value(
                "Every other day"
            )
            await page.get_by_role("button", name="Preview publication").click()
            await page.get_by_label("Update Quiet swim").check()
            await page.get_by_role("button", name="Preview all publications").click()
            await page.get_by_role("button", name="Republish Workout").click()
            await expect(page).to_have_url(public)
            await expect(
                page.get_by_text("Community Workout · Revision 2")
            ).to_be_visible()
        finally:
            await browser.close()
