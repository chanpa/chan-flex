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
                page.get_by_text(
                    "Variation based on Full Body A · Squat and Bench by Chan Flex"
                )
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


@pytest.mark.parametrize(("width", "day"), [(390, 1), (1280, 2)])
async def test_catalog_workout_actions(browser_app, width, day):
    from test_dashboard_training import finish_workout

    base = browser_app["base_url"]
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
            page = await browser.new_page(viewport={"width": width, "height": 844})
            page.set_default_timeout(4000)
            await page.context.add_cookies(
                [
                    {
                        "name": "session",
                        "value": browser_app["session_cookie"],
                        "url": base,
                    }
                ]
            )
            post = page.request.post
            await post(
                base + "/sessions/" + browser_app["active_session_id"] + "/abandon"
            )

            def button(label):
                return page.get_by_role("button", name=label, exact=True)

            async def qualify():
                choose = page.locator('form[action$="/choose"] button')
                if await choose.count():
                    await choose.first.click()
                row = page.locator(".set-row").first
                await row.locator('[name="weight_kg"]').fill("20")
                await row.locator('[name="reps_completed"]').fill("5")
                await row.get_by_role("button", name="Complete set 1").click()
                await expect(row.get_by_role("status")).to_have_text("Saved.")
                await finish_workout(page)

            await page.goto(base + "/workouts/discover")
            await page.get_by_label("Search Workouts").fill("Chan Flex")
            await page.get_by_role("combobox", name="Source").select_option("official")
            await page.get_by_label("Equipment setup").select_option("dumbbell")
            await button("Apply filters").click()
            results = page.url
            listing = f"/workouts/discover/full-body-ab-{day}"
            await page.locator(f'a[href^="{listing}?"]').click()
            preview = page.url
            await expect(page.get_by_text("Fits Dumbbell setup")).to_be_visible()
            await button("Start workout").click()
            await expect(page.locator("#finish-form")).to_be_visible()
            assert (await post(page.url + "/abandon")).ok
            await page.goto(preview)
            await button("Save for later").click()
            await expect(button("Remove bookmark")).to_be_visible()
            await page.get_by_role("link", name="Back to results").click()
            await expect(page).to_have_url(results)
            await page.goto(base + "/workouts/saved")
            await page.locator(f'a[href^="{listing}?"]').click()
            await button("Create personal copy").click()
            await expect(
                page.get_by_role("link", name="Publish Workout")
            ).to_be_visible()
            for name in ("Morning", "Evening"):
                plan = (
                    await post(base + "/programs", form={"name": f"{name} {width}"})
                ).url
                if name == "Morning":
                    await page.goto(plan + "/workouts/new")
                    await page.get_by_role("link", name="Add from Discover").click()
                    await page.locator(f'a[href^="{listing}?"]').click()
                    await expect(
                        page.get_by_label("Destination Program")
                    ).to_have_value(plan.split("/")[-1])
                else:
                    await page.goto(preview)
                    await page.get_by_label("Destination Program").select_option(
                        label=f"{name} {width}"
                    )
                await button("Add to Program").click()
                assert page.url.startswith(plan + "/workouts/")
                assert (
                    await post(
                        page.url + "/edit",
                        form={"name": "Practice", "role": "supplementary"},
                    )
                ).ok
                assert (
                    await post(
                        page.url + "/reminder", form={"mode": "days", "every": 3}
                    )
                ).ok
            await page.goto(preview)
            await button("Train independently").click()
            await qualify()
            await expect(
                page.get_by_text("Standalone Session", exact=True)
            ).to_be_visible()
            await page.goto(preview)
            await expect(
                page.get_by_role("button").filter(has_text="· Due ")
            ).to_have_count(2)
            evening = page.get_by_role("button", name=f"Start Evening {width}")
            await evening.click()
            await qualify()
            await page.goto(preview)
            await expect(evening).to_contain_text("Upcoming")
            await expect(
                page.get_by_role("button", name=f"Start Morning {width}")
            ).to_contain_text("Due ")
        finally:
            await browser.close()


@pytest.mark.asyncio
@pytest.mark.parametrize("width", [390, 1280])
async def test_tendon_discovery(browser_app, width):
    base = browser_app["base_url"]
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
            page = await browser.new_page(viewport={"width": width, "height": 844})
            page.set_default_timeout(4000)
            await page.context.add_cookies(
                [
                    {
                        "name": "session",
                        "value": browser_app["session_cookie"],
                        "url": base,
                    }
                ]
            )
            await page.request.post(
                base + "/sessions/" + browser_app["active_session_id"] + "/abandon"
            )
            await page.goto(base + "/workouts/discover")
            await page.get_by_label("Search Workouts").fill("Tendon")
            await page.get_by_label("Equipment setup").select_option("bodyweight")
            await page.get_by_role("button", name="Apply filters").click()
            results = page.url
            for area in (
                "Knee",
                "Achilles",
                "Shoulder",
                "Elbow and Forearm",
                "Upper Body",
                "Lower Body",
            ):
                await page.get_by_role(
                    "heading", name=f"{area} Tendon Conditioning", exact=True
                ).click()
                await expect(page.get_by_text("Fits Bodyweight setup")).to_be_visible()
                await expect(
                    page.get_by_text("3 sets × 30 seconds", exact=False).first
                ).to_be_visible()
                await page.get_by_role(
                    "button", name="Start workout", exact=True
                ).click()
                await expect(page.locator("#finish-form")).to_be_visible()
                assert (await page.request.post(page.url + "/abandon")).ok
                await page.goto(results)
        finally:
            await browser.close()
