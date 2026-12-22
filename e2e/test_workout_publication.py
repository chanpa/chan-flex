import re

import pytest
from browser_helpers import sign_in_locally, signed_in_page, start_workout
from playwright.async_api import expect

pytestmark = pytest.mark.asyncio(loop_scope="session")


async def test_publish_workout_variation_on_phone(browser, browser_app):
    base = browser_app["base_url"]
    page = await signed_in_page(browser, browser_app, 390)
    page.set_default_timeout(5000)
    await page.goto(base + "/discover/programs")
    await (
        page.get_by_role("navigation", name="Discover destinations")
        .get_by_role("link", name="Workouts")
        .click()
    )
    await page.locator('a[href="/discover/workouts/full-body-ab-1"]').click()
    await page.get_by_role("button", name="Create personal copy").click()
    source = page.url
    anchor = await page.locator("[data-workout-exercise-id]").first.get_attribute(
        "data-workout-exercise-id"
    )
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
    await expect(page.get_by_role("link", name="Replace Quiet swim")).to_be_visible()
    await page.get_by_label("Publish Quiet swim").check()
    await page.get_by_role("button", name="Preview all publications").click()
    await expect(page.get_by_text("Gentle kick").first).to_be_visible()
    position = page.get_by_role("region", name="Exercise 01")
    swim = position.get_by_role("article").filter(has_text="Quiet swim")
    await expect(swim.get_by_role("heading")).to_have_text("Quiet swim")
    await expect(swim.get_by_text("Gentle kick")).to_be_visible()
    await expect(swim.get_by_text("By Mobile coach")).to_be_visible()
    await expect(swim.get_by_role("link")).to_have_count(0)
    await expect(
        page.get_by_text(
            "Variation based on Full Body A · Squat and Bench by Chan Flex"
        )
    ).to_be_visible()
    await page.get_by_role("button", name="Confirm publication").click()
    await expect(page.get_by_text("By Mobile coach").first).to_be_visible()
    public = page.url
    await expect(page.get_by_role("button", name="Create personal copy")).to_have_count(
        0
    )
    await expect(page.get_by_role("button", name="Save for later")).to_have_count(0)
    own_workout = page.get_by_role("link", name="Open your Workout")
    await expect(own_workout).to_have_attribute("href", source.removeprefix(base))
    await expect(own_workout.locator('svg[aria-hidden="true"]')).to_be_visible()
    reader = await browser.new_page(viewport={"width": 1280, "height": 900})
    await sign_in_locally(reader, base)
    assert (await reader.request.get(source)).status == 404
    await reader.goto(public)
    await expect(reader.get_by_role("link", name="Open your Workout")).to_have_count(0)
    option = reader.get_by_role("article").filter(has_text="Quiet swim")
    await expect(option.get_by_text("By Mobile coach")).to_be_visible()
    await option.get_by_title("Equipment and instructions").click()
    await expect(option.get_by_text("Gentle kick")).to_be_visible()
    await reader.get_by_text("Report inappropriate Workout").click()
    await expect(reader.get_by_text("Private report · Revision 1")).to_be_visible()
    await reader.get_by_label("Reason").fill("Confidential concern")
    await reader.get_by_role("button", name="Submit report").click()
    await expect(reader.get_by_role("status")).to_contain_text("Report submitted")
    await reader.get_by_role("button", name="Save for later").click()
    await reader.get_by_role("button", name="Create personal copy").click()
    private_copy = reader.url
    await expect(
        reader.get_by_role("link", name="Quiet swim · By Mobile coach")
    ).to_be_visible()
    await page.reload()
    await expect(page.get_by_text("Confidential concern")).to_have_count(0)
    await expect(page.get_by_text("Report submitted")).to_have_count(0)
    await page.goto(source)
    await page.get_by_role("button", name="Archive Workout").click()
    await (
        page.get_by_role("dialog", name="Archive workout?")
        .get_by_role("button", name="Archive", exact=True)
        .click()
    )
    await page.goto(base + "/programs/published")
    await (
        page.get_by_role("navigation", name="Library destinations")
        .get_by_role("link", name="Workouts")
        .click()
    )
    await page.get_by_role("link", name="Published", exact=True).click()
    published = page.url
    archived = page.get_by_role("link", name="View archived Workout")
    await expect(archived).to_be_visible()
    await expect(page.get_by_role("link", name="Preview update")).to_have_count(0)
    await page.get_by_role("button", name="Withdraw").click()
    await expect(page.get_by_role("link", name="Review and republish")).to_have_count(0)
    assert (await reader.request.get(public)).status == 404
    await reader.goto(base + "/workouts/saved")
    await expect(reader.get_by_text("Unavailable", exact=True)).to_be_visible()
    await expect(
        reader.get_by_text("Withdrawal leaves private copies unchanged.")
    ).to_be_visible()
    await expect(reader.get_by_role("link", name="View Workout")).to_have_count(0)
    await reader.goto(private_copy)
    await expect(
        reader.get_by_role("link", name="Quiet swim · By Mobile coach")
    ).to_be_visible()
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
    await expect(page).to_have_url(public + "?from_published=true")
    await reader.goto(base + "/workouts/saved")
    await reader.get_by_role("link", name="View Workout").click()
    await expect(reader).to_have_url(public + "?from_saved=true")
    await expect(reader.locator("main header")).to_contain_text("Revision 2")
    await reader.context.close()
    await page.get_by_role("link", name="Back to Published").click()
    await expect(page).to_have_url(published)
    await page.get_by_role("link", name="View public listing").click()
    await expect(
        page.locator("main header").get_by_text("Revision 2", exact=False)
    ).to_be_visible()
    for collection, path in (
        ("/workouts", source.removeprefix(base)),
        ("/exercises", f"/exercises/{private['id']}"),
    ):
        await page.goto(base + collection)
        badge = page.locator(f'a[href="{path}"]').get_by_text("Published", exact=True)
        for layout in ("Grid view", "List view"):
            button = page.get_by_role("button", name=layout)
            await button.click()
            await expect(button).to_have_attribute("aria-pressed", "true")
            await expect(badge).to_be_visible()


@pytest.mark.parametrize(("width", "day"), [(390, 1), (1280, 2)])
async def test_catalog_workout_actions(browser, browser_app, width, day):
    from test_dashboard_training import finish_workout

    base = browser_app["base_url"]
    page = await signed_in_page(browser, browser_app, width)
    page.set_default_timeout(4000)
    post = page.request.post
    await post(base + "/sessions/" + browser_app["active_session_id"] + "/abandon")

    def button(label):
        return page.get_by_role("button", name=label, exact=True)

    async def qualify():
        await expect(page.locator("#exercise-list")).to_be_visible()
        choose = page.locator('form[action$="/choose"] button')
        if await choose.count():
            await choose.first.click()
        row = page.locator(".set-row").first
        await row.locator('[name="weight_kg"]').fill("20")
        await row.locator('[name="reps_completed"]').fill("5")
        await page.get_by_role("button", name="Log set 1").click()
        await expect(row.get_by_role("status", include_hidden=True)).to_have_text(
            "Saved."
        )
        await finish_workout(page)

    await page.goto(base + "/discover/workouts")
    await page.get_by_label("Search Workouts").fill("Chan Flex")
    await page.get_by_role("button", name="Filters", exact=True).click()
    await page.get_by_role("combobox", name="Source").select_option("official")
    await page.get_by_label("Equipment setup").select_option("dumbbell")
    await button("Apply filters").click()
    results = page.url
    listing = f"/discover/workouts/full-body-ab-{day}"
    result = page.locator(f'a[href^="{listing}?"]')
    await expect(result).to_contain_text("Chan Flex")
    assert await result.evaluate(
        "a => getComputedStyle(a.closest('#catalog')).gridTemplateColumns.split(' ').length"
    ) == (1 if width == 390 else 3)
    if day == 2:
        await page.get_by_role("button", name="Show more").click()
    await page.locator(f'a[href^="{listing}?"]').click()
    dialog = page.get_by_role("dialog")
    await expect(dialog.get_by_text("Fits Dumbbell setup")).to_be_visible()
    cover = await dialog.locator(".preview-banner").evaluate(
        "node => getComputedStyle(node).backgroundImage"
    )
    assert f"/static/cover-{day + 1}.webp" in cover
    preview = page.url
    crumb = dialog.get_by_role("navigation", name="Breadcrumb")
    workout_name = (await dialog.get_by_role("heading", level=1).text_content()).strip()
    await expect(crumb).to_have_text(f"/ Discover / Workouts / {workout_name}")
    await expect(crumb.get_by_role("link", name="Discover")).to_have_attribute(
        "href", "/discover"
    )
    back = page.get_by_role("link", name="Back to results")
    await expect(crumb.get_by_role("link", name="Workouts")).to_have_attribute(
        "href", results.removeprefix(base)
    )
    back_box = await back.bounding_box()
    metadata = (
        await page.locator("main header")
        .get_by_text("Official", exact=True)
        .bounding_box()
    )
    assert metadata["y"] >= back_box["y"] + back_box["height"] + 20
    actions = page.get_by_role("region", name="Workout actions")
    controls = actions.locator("button, select")
    await expect(controls).to_have_count(3)
    await expect(
        button("Add to Program").locator('svg[aria-hidden="true"]')
    ).to_be_visible()
    await expect(
        dialog.get_by_role("button", name="Create personal copy")
    ).to_be_in_viewport()
    await expect(dialog.get_by_role("button", name="Start workout")).to_be_in_viewport()
    await expect(dialog.get_by_role("button", name="Save for later")).to_be_visible()
    assert await controls.evaluate_all(
        """controls => controls.every((node, i) => {
                    const box = node.getBoundingClientRect();
                    if (box.left < 0 || box.right > innerWidth) return false;
                    if (!i) return true;
                    const prev = controls[i - 1].getBoundingClientRect();
                    return box.top >= prev.bottom + 12 || box.left >= prev.right + 12;
                })"""
    )
    await dialog.get_by_role("link", name="Add to program").click()
    await expect(dialog.get_by_label("Destination Program")).to_be_focused()
    await start_workout(button("Start workout"))
    await expect(page.get_by_text("Progression", exact=True)).to_have_count(0)
    await expect(page.locator("#finish-form")).to_be_visible()
    assert (await post(page.url + "/abandon")).ok
    await page.goto(preview)
    await expect(
        page.locator("main header").get_by_role("link", name="Progress", exact=True)
    ).to_have_attribute("href", re.compile(r"/progress/workouts\?workout_id=.+"))
    await button("Save for later").click()
    await expect(button("Remove bookmark")).to_be_visible()
    await page.get_by_role("link", name="Back to results").click()
    await expect(page).to_have_url(results)
    await page.goto(base + "/workouts/saved")
    await page.locator(f'a[href^="{listing}?"]').click()
    await expect(crumb).to_have_text(f"/ Library / Saved Workouts / {workout_name}")
    await expect(crumb.get_by_role("link", name="Saved Workouts")).to_have_attribute(
        "href", "/workouts/saved"
    )
    await button("Create personal copy").click()
    await expect(page.get_by_role("link", name="Publish Workout")).to_be_visible()
    assert cover in await page.locator(".plan-cover").evaluate(
        "node => getComputedStyle(node, '::before').backgroundImage"
    )
    personal = page.url
    assert (await post(personal + "/edit", form={"name": "My edited copy"})).ok
    await page.goto(preview)
    await expect(page.get_by_role("heading", level=1)).to_have_text(workout_name)
    copy = page.get_by_role("group", name="My edited copy")
    await expect(
        copy.get_by_role("link").locator('svg[aria-hidden="true"]')
    ).to_have_count(2)
    await copy.get_by_role("link", name="Workout Progress").click()
    await expect(page).to_have_url(
        base
        + "/progress/workouts?workout_id="
        + personal.split("/")[-1]
        + "&return_to=%2Fworkouts%2F"
        + personal.split("/")[-1]
    )
    await page.go_back()
    await copy.get_by_role("link", name="Open existing copy").click()
    await expect(page).to_have_url(personal)
    await expect(page.get_by_role("heading", level=1)).to_have_text("My edited copy")
    for name in ("Morning", "Evening"):
        plan = (await post(base + "/programs", form={"name": f"{name} {width}"})).url
        if name == "Morning":
            await page.goto(plan + "/workouts/new")
            await expect(button("Create workout")).to_be_in_viewport(ratio=1)
            draft = await page.locator("#workout-draft").bounding_box()
            options = await page.locator("main aside").bounding_box()
            assert options["y"] >= draft["y"] + draft["height"] + 16
            assert options["x"] >= 0
            assert options["x"] + options["width"] <= width
            await page.get_by_role("link", name="Add from Discover").click()
            # A prior publication can shift either listing onto the next page.
            target = page.locator(f'a[href^="{listing}?"]')
            await expect(target).to_have_count(1)
            if not await target.is_visible():
                await page.get_by_role("button", name="Show more").click()
            await target.click()
            await expect(page.get_by_label("Destination Program")).to_have_value(
                plan.split("/")[-1]
            )
        else:
            await page.goto(preview)
            await page.get_by_label("Destination Program").select_option(
                label=f"{name} {width}"
            )
        await page.get_by_label("Program role").select_option("supplementary")
        await button("Add to Program").click()
        await expect(
            page.get_by_text("Supplementary Workout", exact=True)
        ).to_be_visible()
        assert page.url.startswith(plan + "/workouts/")
        assert (
            await post(page.url + "/reminder", form={"mode": "days", "every": 3})
        ).ok
    await page.goto(preview)
    await start_workout(button("Train independently"))
    await qualify()
    await expect(page.get_by_text("Standalone Session", exact=True)).to_be_visible()
    await page.goto(preview)
    await expect(page.get_by_role("button").filter(has_text="· Due ")).to_have_count(2)
    evening = page.get_by_role("button", name=f"Start Evening {width}")
    await expect(evening.locator('svg[aria-hidden="true"]')).to_be_visible()
    await start_workout(evening)
    await qualify()
    await page.goto(preview)
    await expect(evening).to_contain_text("Upcoming")
    await expect(
        page.get_by_role("button", name=f"Start Morning {width}")
    ).to_contain_text("Due ")


@pytest.mark.parametrize("width", [390, 1280])
async def test_tendon_discovery(browser, browser_app, width):
    base = browser_app["base_url"]
    page = await signed_in_page(browser, browser_app, width)
    page.set_default_timeout(4000)
    await page.request.post(
        base + "/sessions/" + browser_app["active_session_id"] + "/abandon"
    )
    await page.goto(base + "/discover/workouts")
    await page.get_by_label("Search Workouts").fill("Tendon")
    await page.get_by_role("button", name="Filters", exact=True).click()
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
            page.get_by_text("3 × 30 seconds", exact=False).first
        ).to_be_visible()
        await page.get_by_role("button", name="Start workout", exact=True).click()
        await expect(page.locator("#finish-form")).to_be_visible()
        assert (await page.request.post(page.url + "/abandon")).ok
        await page.goto(results)


@pytest.mark.parametrize("width", [390, 1280])
async def test_workout_preview_alternatives(browser, browser_app, width):
    base = browser_app["base_url"]
    page = await signed_in_page(browser, browser_app, width, height=900)
    page.set_default_timeout(4000)
    await page.goto(base + "/discover/workouts/beginner-5x5-1")
    anatomy = page.get_by_role("region", name="Muscles worked")
    await expect(anatomy.locator("svg")).to_be_visible()
    await expect(anatomy.locator('use[href$="#quads_back"]')).to_have_css(
        "fill", "rgb(239, 68, 68)"
    )
    header = page.locator("main header")
    await expect(header).to_contain_text("3 exercises")
    await expect(header).to_contain_text("15 sets")
    await expect(header).to_contain_text("By Chan Flex · Revision 2")
    await expect(header).to_contain_text("Warm up with lighter sets")
    heading = header.get_by_role("heading", level=1)
    await expect(heading).to_have_css("text-transform", "uppercase")
    await expect(heading).to_have_css("font-size", "36px" if width == 390 else "60px")
    title = await heading.bounding_box()
    diagram = await anatomy.bounding_box()
    if width == 390:
        assert diagram["y"] >= title["y"] + title["height"]
    else:
        assert diagram["x"] >= title["x"] + title["width"]
    assert await page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    await page.goto(base + "/discover/workouts/classic-body-part-split-4")
    card = page.get_by_role("region", name="Exercise 01")
    await expect(card).to_be_visible()
    options = card.get_by_role("article")
    await expect(options.get_by_role("heading")).to_have_text(
        ["Dumbbell Shoulder Press", "Overhead Press"]
    )
    first, second = [await option.bounding_box() for option in await options.all()]
    separator = await card.get_by_text("or", exact=True).bounding_box()
    assert first["y"] + first["height"] <= separator["y"]
    assert separator["y"] + separator["height"] <= second["y"]
    assert first["x"] == second["x"]
    await expect(
        options.first.get_by_text("Required equipment · Dumbbells")
    ).to_be_hidden()
    await expect(
        options.first.get_by_text("Keep the wrists stacked over the elbows.")
    ).to_be_visible()
    for option, rest in zip(await options.all(), (120, 150), strict=True):
        await expect(option.get_by_text("3 × 8 reps", exact=True)).to_be_visible()
        await expect(option.get_by_text(f"{rest}s rest")).to_be_visible()
        await expect(option.get_by_role("listitem")).to_have_count(0)
        await option.get_by_title("Equipment and instructions").press("Enter")
        await expect(option.get_by_role("link", name="Watch Demo")).to_be_visible()
    await expect(
        options.first.get_by_text("Required equipment · Dumbbells")
    ).to_be_visible()
    await expect(options.first.get_by_role("listitem")).to_have_count(4)
    instructions = await options.first.get_by_role("list").bounding_box()
    assert instructions["width"] >= first["width"] - 1
    assert await page.evaluate("document.documentElement.scrollWidth <= innerWidth")


@pytest.mark.parametrize("width", [390, 1280])
async def test_program_preview_alternatives(browser, browser_app, width):
    base = browser_app["base_url"]
    page = await signed_in_page(browser, browser_app, width, height=900)
    page.set_default_timeout(4000)
    await page.goto(base + "/discover/programs/classic-body-part-split")
    await expect(page.get_by_role("heading", level=1)).to_have_css(
        "text-transform", "uppercase"
    )
    chest = page.get_by_role("list", name="Workout sequence").locator("summary").first
    await expect(chest).to_contain_text("Workout 01")
    await expect(chest).to_contain_text("Chest")
    await expect(page.get_by_role("region", name="Exercise 01")).to_have_count(0)
    await chest.press("Enter")
    await expect(page.get_by_role("region", name="Exercise 01")).to_be_visible()
    await chest.press("Enter")
    await expect(page.get_by_role("region", name="Exercise 01")).to_have_count(0)
    await page.goto(base + "/discover/programs/beginner-5x5")
    sequence = page.get_by_role("list", name="Workout sequence")
    workouts = sequence.locator(":scope > li")
    await expect(workouts).to_have_count(2)
    for index, name in enumerate(
        ("5×5 A · Bench and Row", "5×5 B · Overhead Press and Deadlift"), 1
    ):
        workout = workouts.nth(index - 1)
        await expect(
            workout.get_by_text(f"Workout {index:02}", exact=True)
        ).to_be_visible()
        summary = workout.locator(":scope > details > summary")
        await expect(summary.get_by_text(name, exact=True)).to_be_visible()
        await expect(summary).to_contain_text("3 Exercises")
        cards = workout.get_by_role("region", name=re.compile("^Exercise "))
        await expect(cards).to_have_count(0)
        await summary.click()
        await expect(cards).to_have_count(3)
        await expect(workout.get_by_text("Muscle focus", exact=True)).to_be_visible()
        await expect(workout.get_by_role("definition")).to_have_count(0)
        await workout.get_by_text("Show names", exact=True).click()
        await expect(workout.get_by_role("definition").first).to_contain_text("Quads")
        await workout.get_by_text("Hide names", exact=True).click()
        await expect(workout.get_by_role("definition")).to_have_count(0)
        assert await workout.evaluate(
            """workout => {
                        const parent = workout.getBoundingClientRect();
                        return [...workout.querySelectorAll('section')].every(card => {
                            const box = card.getBoundingClientRect();
                            return box.left >= parent.left && box.right <= parent.right &&
                                box.top > parent.top && box.bottom <= parent.bottom;
                        });
                    }"""
        )
    first_cards = sequence.get_by_role("region", name="Exercise 01")
    await expect(first_cards).to_have_count(2)
    card = first_cards.first
    options = card.get_by_role("article")
    await expect(options.get_by_role("heading")).to_have_text(
        ["Barbell Squat", "Goblet Squat"]
    )
    first, second = [await option.bounding_box() for option in await options.all()]
    separator = await card.get_by_text("or", exact=True).bounding_box()
    assert first["y"] + first["height"] <= separator["y"]
    assert separator["y"] + separator["height"] <= second["y"]
    assert first["x"] == second["x"]
    await expect(options.first.get_by_text("180s rest")).to_be_visible()
    await expect(
        options.first.get_by_text("Required equipment ·", exact=False)
    ).to_be_hidden()
    await options.first.get_by_title("Equipment and instructions").click()
    await expect(
        options.first.get_by_text("Required equipment ·", exact=False)
    ).to_be_visible()
    await expect(options.first.get_by_role("listitem")).to_have_count(4)
    assert await page.evaluate("document.documentElement.scrollWidth <= innerWidth")


async def test_remove_supplementary_workout(browser, browser_app):
    base = browser_app["base_url"]
    page = await signed_in_page(browser, browser_app, 390)
    created = await page.request.post(
        base + "/programs", form={"name": "Test rotation"}
    )
    assert created.ok
    plan = created.url
    await page.goto(plan + "/workouts/new")
    await page.get_by_label("Workout Name").fill("Optional mobility")
    role = page.get_by_role("group", name="Program role")
    await expect(role.get_by_role("radio", name="Regular")).to_be_checked()
    await role.get_by_role("radio", name="Supplementary").check()
    await page.get_by_role("button", name="Create Workout").click()
    await page.wait_for_url(re.compile(r"/workouts/[a-f0-9-]{36}$"))
    await page.get_by_role("link", name="Test rotation").click()
    await expect(
        page.get_by_role("heading", name="Supplementary Workouts", exact=True)
    ).to_be_visible()
    await expect(page.locator("[data-workout-number]")).to_have_count(0)
    await page.get_by_role("link", name="Optional mobility 0 exercises").click()
    await page.get_by_role("button", name="Remove from Program").click()
    await (
        page.get_by_role("dialog", name="Remove from program?")
        .get_by_role("button", name="Remove from program", exact=True)
        .click()
    )
    await expect(page).to_have_url(plan)
    await expect(page.get_by_text("No workouts yet", exact=True)).to_be_visible()
    await expect(page.get_by_text("Optional mobility")).to_have_count(0)
    await page.goto(base + "/workouts")
    await expect(page.get_by_role("link", name="Optional mobility")).to_be_visible()


@pytest.mark.parametrize(("width", "height"), [(320, 568), (390, 844), (1280, 900)])
async def test_nested_workout_exercise_return(browser, browser_app, width, height):
    page = await signed_in_page(browser, browser_app, width, height=height)
    page.set_default_timeout(3000)
    await page.goto(browser_app["base_url"] + "/discover/workouts?q=Shoulder")
    result = page.locator('a[href^="/discover/workouts/classic-body-part-split-4?"]')
    await result.press("Enter")
    preview = page.get_by_role("dialog")
    await expect(preview).to_be_visible()
    assert await preview.evaluate("dialog => dialog.scrollWidth <= dialog.clientWidth")
    await expect(preview.get_by_role("button", name="Close")).to_be_in_viewport(ratio=1)
    url = page.url
    await expect(preview.get_by_text("Includes all alternatives")).to_be_visible()
    await preview.get_by_text("Show names", exact=True).click()
    await expect(preview.get_by_text("Hide names", exact=True)).to_be_visible()
    await expect(preview.get_by_role("definition").first).to_contain_text("Delts")
    link = preview.get_by_role("link", name="Overhead Press", exact=True)
    await link.scroll_into_view_if_needed()
    await link.focus()
    before = await link.bounding_box()
    await link.press("Enter")
    await expect(preview.get_by_role("heading", level=1)).to_have_text("Overhead Press")
    await preview.get_by_role("button", name="Back", exact=True).click()
    await expect(page).to_have_url(url)
    await expect(link).to_be_focused()
    assert (await link.bounding_box())["y"] == pytest.approx(before["y"], abs=1)
    await expect(preview.get_by_text("Hide names", exact=True)).to_be_visible()
    await expect(
        preview.get_by_role("button", name="Start workout")
    ).to_be_in_viewport()
    await page.keyboard.press("Escape")
    await expect(result).to_be_focused()
