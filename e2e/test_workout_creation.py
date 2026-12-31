import os
import re
import subprocess
import sys
from datetime import timedelta

import pytest
from browser_helpers import signed_in_page
from playwright.async_api import expect
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db.models import Exercise, Program, Workout, WorkoutExercise
from app.db.models.exercise import ActivityType, ExerciseType

pytestmark = pytest.mark.asyncio(loop_scope="session")


async def test_person_can_create_and_reopen_a_prescribed_workout(browser, browser_app):
    base_url = browser_app["base_url"]
    page = await signed_in_page(browser, browser_app)
    await page.goto(f"{base_url}/programs/new")
    await page.get_by_label("Program Name").fill("Planning Journey")
    await page.get_by_label("Description").fill("A browser planned program")
    await page.get_by_label("Weeks").fill("8")
    await page.get_by_role("button", name="Create Program").click()
    await expect(page.get_by_role("heading", name="Planning Journey")).to_be_visible()
    for name in ("Upper Day", "Lower Day"):
        await page.get_by_role("link", name="New workout").first.click()
        await page.get_by_label("Workout Name").fill(name)
        await page.get_by_label("Notes · optional").fill(f"Notes for {name}")
        await page.get_by_role("button", name="Create Workout").click()
        await page.wait_for_url(re.compile(r"/workouts/[a-f0-9-]{36}$"))
        await page.get_by_role("link", name="Planning Journey").click()
    await expect(page.get_by_role("link", name="1 Upper Day")).to_be_visible()
    await expect(page.get_by_role("link", name="2 Lower Day")).to_be_visible()
    await expect(page.get_by_role("link", name="Upper Day")).to_be_visible()
    await expect(page.get_by_role("link", name="Lower Day")).to_be_visible()
    await page.get_by_role("link", name="Upper Day").click()
    await expect(page.get_by_role("heading", name="Upper Day")).to_be_visible()
    await page.get_by_placeholder("Search exercises...").fill("Playwright Bench")
    result = page.get_by_role("button", name="Playwright Bench Press")
    await expect(result).to_be_visible()
    await result.click()
    await page.locator('input[name="sets"]').fill("4")
    await page.locator('input[name="reps"]').fill("8")
    await page.locator('input[name="rest_seconds"]').fill("75")
    await page.locator('input[name="notes"]').fill("Leave two reps in reserve")
    await page.get_by_role("button", name="Add to Workout").click()
    await expect(page.get_by_text("Playwright Bench Press")).to_be_visible()
    await expect(page.get_by_text("4 sets × 8 reps")).to_be_visible()
    await expect(page.get_by_text("Leave two reps in reserve").first).to_be_visible()
    await page.get_by_role("link", name="Planning Journey").click()
    await expect(page.get_by_role("link", name="Upper Day")).to_be_visible()
    await page.get_by_role("link", name="Upper Day").press("Enter")
    await expect(page.get_by_text("Playwright Bench Press")).to_be_visible()
    await page.goto(f"{browser_app['base_url']}/programs")
    await page.get_by_role("link", name="Browser Test Program").click()
    placement = page.locator("main").get_by_role("link", name="Browser Test Workout")
    await expect(placement).to_be_visible()
    await placement.click()
    await expect(
        page.get_by_role("heading", name="Browser Test Workout")
    ).to_be_visible()
    await expect(
        page.get_by_role("link", name="Playwright Bench Press")
    ).to_be_visible()
    await expect(page.get_by_text("Weight up 2 kg")).to_be_hidden()
    await page.get_by_label("Details for Playwright Bench Press").click()
    await expect(page.get_by_text("Weight up 2 kg")).to_be_visible()
    await expect(page.get_by_text("Reps up 3")).to_be_visible()
    await expect(page.get_by_role("button", name="Start workout")).to_be_visible()
    await page.goto(f"{base_url}/programs")
    await page.get_by_role("link", name="Planning Journey").click()
    await page.get_by_role("link", name="Lower Day").click()
    await page.get_by_role("button", name="Archive Workout").click()
    await (
        page.get_by_role("dialog", name="Archive workout?")
        .get_by_role("button", name="Archive", exact=True)
        .click()
    )
    await page.get_by_role("link", name="Archived Workouts", exact=True).click()
    await page.get_by_role("link", name="Lower Day").click()
    await expect(page.get_by_text("Archived Workout", exact=True)).to_be_visible()
    await expect(page.get_by_role("button", name="Start workout")).to_have_count(0)


async def test_plans_two_walks_around_a_lift(browser, browser_app):
    base_url = browser_app["base_url"]
    page = await signed_in_page(browser, browser_app, 390)
    await page.goto(f"{base_url}/programs/new")
    await page.get_by_label("Program Name").fill("Mixed Planning Journey")
    await page.get_by_role("button", name="Create Program").click()
    await page.get_by_role("link", name="New workout").first.click()
    await page.get_by_label("Workout Name").fill("Walk Lift Walk")
    await page.get_by_role("button", name="Create Workout").click()

    async def select_exercise(name):
        search = page.get_by_placeholder("Search exercises...")
        await expect(search).to_be_visible()
        await page.wait_for_load_state("domcontentloaded")
        await search.fill(name)
        await (
            page.locator("#exercise-results")
            .get_by_role("button", name=name)
            .click(timeout=5000)
        )
        await expect(page.locator("#selected-exercise-name")).to_have_text(name)

    add = page.get_by_role("button", name="Add to Workout")
    await select_exercise("Planning Outdoor Walk")
    await expect(page.get_by_label("Incline (%)")).to_be_hidden()
    await select_exercise("Planning Treadmill Walk")
    await expect(page.locator('input[name="sets"]')).to_be_hidden()
    await expect(page.get_by_label("Average power (W)")).to_be_hidden()
    await page.get_by_label("Duration (hh:mm:ss)").fill("00:10:00")
    await page.get_by_label("Incline (%)").fill("8")
    await page.get_by_label("Notes (optional)").fill("Warm up walk")
    await add.click()
    await select_exercise("Playwright Bench Press")
    await expect(page.get_by_label("Duration (hh:mm:ss)")).to_be_hidden()
    await page.locator('input[name="sets"]').fill("4")
    await page.locator('input[name="reps"]').fill("8")
    await add.click()
    await select_exercise("Planning Treadmill Walk")
    await expect(page.locator('label[for="target-distance"]')).to_have_text(
        "Distance (km)"
    )
    await page.locator("#target-distance").fill("2.5")
    await page.get_by_label("Incline (%)").fill("3")
    await add.click()
    cards = page.locator("[data-workout-exercise-id]")
    await expect(cards).to_have_count(3)
    await page.reload()
    await expect(
        cards.first.get_by_role("button", name="Remove Planning Treadmill Walk")
    ).to_be_hidden()
    await expect(cards.first.get_by_text("10:00", exact=True)).to_be_visible()
    await expect(cards.nth(1).locator('[data-strength-target="reps"]')).to_be_visible()
    await cards.first.locator("summary").press("Enter")
    await expect(cards.nth(0)).to_contain_text("10:00")
    await expect(cards.nth(0)).to_contain_text("8%")
    await expect(cards.nth(0)).to_contain_text("Warm up walk", use_inner_text=True)
    await expect(cards.nth(1)).to_contain_text("Playwright Bench Press")
    await expect(cards.nth(1)).to_contain_text("4 sets × 8 reps")
    await expect(cards.nth(2)).to_contain_text("2.5 km")
    await expect(cards.nth(2)).to_contain_text("3%")
    page.once("dialog", lambda dialog: dialog.accept())
    await (
        cards.nth(0)
        .get_by_role("button", name="Remove Planning Treadmill Walk")
        .click()
    )
    await expect(cards).to_have_count(2)
    await expect(cards.nth(0)).to_contain_text("Playwright Bench Press")
    await expect(cards.nth(1)).to_contain_text("2.5 km")


@pytest.mark.parametrize("nested", [False, True])
async def test_mixed_draft(browser, browser_app, nested):
    page = await signed_in_page(browser, browser_app, 390)
    if nested:
        await page.goto(browser_app["base_url"] + "/programs/new")
        await page.get_by_role("button", name="New workout").click()
        draft = page.frame_locator("#child-editor iframe")
    else:
        await page.goto(browser_app["base_url"] + "/workouts/new")
        draft = page
    save = draft.get_by_role(
        "button", name="Add to program" if nested else "Create Workout"
    )
    await draft.get_by_label("Workout Name").fill("Evening training")
    await draft.get_by_label("Cover 4").check(timeout=2000)
    await draft.get_by_role("button", name="Use template").click()
    await (
        draft.get_by_role("dialog").get_by_role("button", name="Preview").first.click()
    )
    await expect(draft.get_by_text("Replace draft")).to_be_visible()
    await page.keyboard.press("Escape")
    await expect(draft.get_by_label("Workout Name")).to_have_value("Evening training")

    async def choose(action, name):
        await draft.get_by_role("button", name=action, exact=False).first.click()
        await draft.get_by_label("Search Exercises").fill(name)
        await draft.get_by_role("button", name=name).first.click()

    await choose("Add Exercise", "Playwright Bench Press")
    await draft.get_by_role("button", name="Add 1 exercise").click()
    await draft.get_by_label("Load (kg)").fill("52.5")
    await draft.get_by_label("Rest (s)").fill("75")
    await draft.get_by_label("Coaching notes").fill("Pause on chest")
    identity = draft.locator('[name="draft_id"]')
    original = await identity.input_value()
    await draft.get_by_role("button", name="Use template").click()
    await (
        draft.get_by_role("dialog").get_by_role("button", name="Preview").first.click()
    )
    await draft.get_by_role("button", name="Replace draft").click()
    await expect(draft.get_by_label("Workout Name")).not_to_have_value(
        "Evening training"
    )
    await draft.get_by_role("button", name="Undo replacement").click()
    await expect(identity).to_have_value(original)
    await expect(draft.get_by_label("Load (kg)")).to_have_value("52.5")
    await expect(draft.get_by_label("Coaching notes")).to_have_value("Pause on chest")
    await choose("Add alternative", "Planning Treadmill Walk")
    await draft.get_by_role("button", name="Collapse targets").click()
    first = draft.locator("#positions summary").first
    await expect(first).to_contain_text("2 choices")
    await expect(first).to_contain_text("1 alternative")
    duration = draft.get_by_label("Duration (hh:mm:ss)")
    error = draft.locator("#draft-error")
    await expect(duration).to_be_hidden()
    await save.click()
    await expect(error).to_contain_text("Exercise 1, choice 2")
    await expect(duration).to_be_visible()
    await expect(draft.locator(".draft-choice :focus")).to_contain_text(
        "Planning Treadmill Walk"
    )
    await draft.get_by_label("Reps", exact=True).fill("8")
    await expect(error).to_contain_text("Exercise 1, choice 2")
    await draft.get_by_role("button", name="Remove choice").first.click()
    await expect(error).to_be_empty()
    await save.click()
    await expect(error).to_contain_text("Exercise 1, choice 1")
    await expect(error).to_contain_text("Enter a duration")
    await duration.fill("00:12:30")
    await expect(error).to_be_empty()
    await draft.get_by_label("Incline (%)").fill("2")
    await expect(draft.locator("#draft-count")).to_have_text("1 exercise · 12:30")
    await draft.get_by_role("button", name="Undo removal").click()
    await expect(draft.get_by_label("Load (kg)")).to_have_value("52.5")
    await expect(draft.locator("#draft-count")).to_have_text(
        "1 exercise · Varies by choice"
    )
    await expect(first).to_be_focused()
    choices = draft.locator(".draft-choice")
    await draft.get_by_role("button", name="Move choice up").last.press("Enter")
    await expect(choices.first.locator(":focus")).to_contain_text(
        "Planning Treadmill Walk"
    )
    await expect(choices.first.get_by_label("Duration (hh:mm:ss)")).to_have_value(
        "00:12:30"
    )
    await expect(choices.last.get_by_label("Load (kg)")).to_have_value("52.5")
    await expect(choices.last.get_by_label("Coaching notes")).to_have_value(
        "Pause on chest"
    )
    if nested:
        await draft.get_by_role("radio", name="Supplementary").check()
        await save.click()
        placement = page.locator("#placements summary")
        await expect(placement).to_contain_text("Evening training")
        await expect(placement).to_contain_text("Supplementary")
        await placement.press("Enter")
        await page.get_by_role("button", name="Edit workout").click()
        await expect(draft.get_by_role("radio", name="Supplementary")).to_be_checked()
        await expect(identity).to_have_value(original)
        await first.press("Enter")
        await expect(choices.first.get_by_label("Incline (%)")).to_have_value("2")
        await expect(choices.last.get_by_label("Rest (s)")).to_have_value("75")
        await expect(choices.last.get_by_label("Coaching notes")).to_have_value(
            "Pause on chest"
        )
    await draft.get_by_role("button", name="Move choice down").first.press("Enter")
    await expect(choices.last.locator(":focus")).to_contain_text(
        "Planning Treadmill Walk"
    )
    await expect(choices.first.get_by_label("Reps", exact=True)).to_have_value("8")
    if nested:
        await draft.get_by_role("button", name="Update workout").click()
        await expect(page.locator("#child-editor")).to_be_hidden()
        return
    await choose("Add Exercise", "Playwright Bench Press")
    await page.get_by_role("button", name="Add 1 exercise").click()
    await duration.fill("")
    await save.click()
    await expect(error).to_contain_text("Exercise 1, choice 2")
    await page.get_by_role("button", name="Move down").first.click()
    await expect(error).to_be_empty()
    await page.get_by_role("button", name="Move up").last.click()
    await duration.fill("00:12:30")
    await page.get_by_role("button", name="Replace exercise").last.click()
    await page.get_by_role("button", name="New private Exercise").click()
    editor = page.frame_locator('iframe[title="New private Exercise"]')
    await editor.get_by_label("Exercise Name").fill("Quiet private hold")
    await editor.get_by_label("Set target").select_option("seconds")
    await editor.get_by_role("combobox", name="Equipment").select_option("bodyweight")
    await editor.locator('[data-region="chest"]').click()
    await editor.get_by_role("button", name="Create Exercise").click()
    chest = re.compile("--chest: #ef4444")
    await expect(
        page.locator(".draft-choice svg.workout-anatomy-map").last
    ).to_have_attribute("style", chest)
    await page.get_by_label("Seconds", exact=True).fill("45", timeout=5000)
    await page.get_by_role("combobox", name="Side").last.select_option("separate")
    await page.get_by_label("Coaching notes").last.fill("Keep steady")
    await page.get_by_role("button", name="Collapse targets").click()
    await page.get_by_role("button", name="Move up").last.press("Enter")
    await expect(first).to_be_focused()
    await expect(first).to_contain_text("45s · Each separately")
    await page.get_by_role("button", name="Remove position").last.press("Enter")
    await expect(page.locator("#positions summary")).to_have_count(1)
    await page.get_by_role("button", name="Undo removal").press("Enter")
    await expect(page.locator("#positions summary").last).to_contain_text("2 choices")
    await page.get_by_role("button", name="Create Workout").click()
    await page.wait_for_url(re.compile(r"/workouts/[a-f0-9-]{36}$"), timeout=5000)
    await expect(page.get_by_role("heading", name="Evening training")).to_be_visible()
    await page.reload()
    await expect(page.locator("main")).to_contain_text("52.5")
    await expect(page.locator("main")).to_contain_text("12:30")

    await expect(page.locator("main")).to_contain_text("Keep steady")
    await expect(page.locator("main")).to_contain_text("45")
    text = await page.locator("main").text_content()
    assert text.index("Quiet private hold") < text.index("Playwright Bench Press")
    await page.get_by_role("link", name="Edit workout").click()
    await expect(first).to_contain_text("45s · Each separately")
    thumbnail = first.locator("svg.workout-anatomy-map")
    await expect(thumbnail).to_have_attribute("style", chest)
    assert 0 < (await thumbnail.bounding_box())["height"] <= 60
    await first.press("Enter")
    await expect(page.locator(".draft-choice").first).to_contain_text("bodyweight")
    await expect(page.get_by_label("Coaching notes").first).to_have_value("Keep steady")


async def check_saved_history(page, origin):
    saved = page.url
    await page.go_back()
    assert page.url == origin
    if origin.endswith("/programs"):
        await expect(
            page.get_by_role("navigation", name="Library destinations")
        ).to_be_visible(timeout=1200)
    await page.go_forward()
    await expect(page).to_have_url(saved)


async def test_apply_workout_template(browser, browser_app):
    page = await signed_in_page(browser, browser_app)
    await page.goto(browser_app["base_url"] + "/programs")
    origin = page.url
    await page.goto(browser_app["base_url"] + "/workouts/new")
    await page.get_by_label("Workout Name").fill("Discard this")
    await page.get_by_role("button", name="Use template").click()
    template = page.locator('[data-template="full-body-ab-1"]')
    cover = re.compile("cover-2")
    await expect(template.locator(".order-art")).to_have_css("background-image", cover)
    await template.click()
    await expect(page.locator("#template-preview .workout-cover")).to_have_attribute(
        "style", cover
    )
    await page.get_by_role("button", name="Replace draft").click()
    await expect(page.get_by_label("Workout Name")).not_to_have_value("Discard this")
    await expect(page.get_by_label("Cover 3")).to_be_checked()
    await page.get_by_role("button", name="Expand all targets").click()
    await page.get_by_label("Sets", exact=True).first.fill("7")
    await page.get_by_role("button", name="Create Workout").click()
    await page.wait_for_url(re.compile(r"/workouts/[a-f0-9-]{36}$"), timeout=5000)
    await check_saved_history(page, origin)
    await expect(page.locator(".routine-cover")).to_have_attribute("style", cover)
    await expect(page.locator('[data-strength-target="sets"]').first).to_contain_text(
        "7"
    )


async def test_cancel_workout_keeps_saved_exercise(browser, browser_app):
    page = await signed_in_page(browser, browser_app, 390)
    await page.goto(browser_app["base_url"] + "/workouts/new")
    await page.get_by_label("Workout Name").fill("Unsaved strength")
    await page.get_by_role("button", name="Add Exercise").click()
    await page.get_by_role("button", name="New private Exercise").click()
    editor = page.frame_locator('iframe[title="New private Exercise"]')
    await expect(editor.get_by_label("Exercise Name")).to_be_focused()
    await editor.get_by_role("button", name="Cancel").press("Enter")
    await expect(page.locator("#private-editor")).to_be_hidden()
    await expect(page.get_by_label("Workout Name")).to_have_value("Unsaved strength")
    await page.get_by_role("button", name="New private Exercise").click()
    await expect(editor.get_by_label("Exercise Name")).to_be_focused()
    await editor.get_by_label("Exercise Name").fill("Saved private press")
    await editor.get_by_role("combobox", name="Equipment").select_option("bodyweight")
    await editor.locator('[data-region="chest"]').click()
    await editor.get_by_role("button", name="Create Exercise").click()
    private = page.locator(".draft-choice").filter(has_text="Saved private press")
    await expect(private.get_by_text(re.compile(".*Private.*"))).to_be_visible()
    await page.get_by_role("link", name="Cancel").click()
    await expect(page.locator("main")).not_to_contain_text("Unsaved strength")
    await page.goto(browser_app["base_url"] + "/exercises")
    await expect(page.get_by_role("link", name="Saved private press")).to_be_visible()


async def test_nested_program_builder(browser, browser_app):
    base = browser_app["base_url"]
    page = await signed_in_page(browser, browser_app)
    page.set_default_timeout(4000)
    await page.goto(base + "/programs/new")
    await page.get_by_label("Program Name").fill("Nested block")
    await page.get_by_label("Description").fill("Retain my notes")
    await page.get_by_role("button", name="Use template").click()
    await page.locator("[data-program]").first.click()
    await expect(page.get_by_text("Replace draft")).to_be_visible()
    await page.keyboard.press("Escape")
    child = page.frame_locator("#child-editor iframe")
    await page.get_by_role("button", name="New Workout").click()
    await child.get_by_label("Workout Name").fill("Nested lift")
    for reps in ("8", "10"):
        await child.get_by_role("button", name="Add Exercise").click()
        await child.get_by_role("searchbox").fill("Playwright Bench")
        await child.get_by_role(
            "button", name=re.compile("Playwright Bench")
        ).first.click()
        await child.get_by_role("button", name="Add 1 exercise").click()
        await child.get_by_label("Reps").last.fill(reps)
    await child.get_by_role("button", name="Add to program").click()
    nested = page.locator("#placements summary").filter(has_text="Nested lift")
    await expect(nested).to_contain_text("Regular · 2 exercises")
    await nested.click()
    await page.get_by_role("button", name="Edit Workout").click()
    await expect(child.get_by_label("Workout Name")).to_have_value("Nested lift")
    await child.get_by_label("Workout Name").fill("Discard this")
    await child.locator("#positions summary").first.press("Enter")
    await child.get_by_label("Reps").first.fill("12")
    await child.get_by_role("button", name="Remove position").last.click()
    await child.get_by_role("button", name="Cancel").click()
    await expect(page.locator("#child-editor")).to_be_hidden()
    await expect(page.get_by_label("Description")).to_have_value("Retain my notes")
    await page.get_by_role("button", name="Edit Workout").click()
    await expect(child.get_by_label("Reps").first).to_have_value("8")
    await expect(child.get_by_label("Reps").last).to_have_value("10")
    await child.get_by_label("Notes · optional").fill("Keep this note")
    await child.get_by_role("button", name="Update workout").click()
    await expect(page.locator("#child-editor")).to_be_hidden()
    await page.get_by_label("Program Name").fill(" ")
    await page.get_by_role("button", name="Create Program").click()
    await expect(page.get_by_text("Name is required").first).to_be_visible()
    await page.get_by_label("Program Name").fill("Nested block")
    await page.get_by_role("button", name="Add existing").click()
    await page.get_by_role("button", name="Discover").click()
    await (
        page.get_by_role("dialog")
        .get_by_role("button", name="Full Body A · Squat and Bench")
        .click()
    )
    await page.get_by_role("button", name="Add 1 workout").click()
    imported = page.locator("#placements summary").last
    await expect(imported).to_be_focused()
    await imported.press("Enter")
    await page.get_by_label("Program role").last.select_option("supplementary")
    await expect(imported).to_contain_text("Supplementary")
    cadence = page.get_by_label("Remind me every").last
    await cadence.fill("0")
    await imported.press("Enter")
    await expect(cadence).to_be_hidden()
    await page.get_by_role("button", name="Create Program").click()
    await expect(cadence).to_be_focused()
    await cadence.fill("4")
    await page.get_by_role("button", name="Create Program").click()
    await page.get_by_role("link", name="1 Nested lift").click()
    await page.reload()
    await expect(page.locator("main")).to_contain_text("Keep this note")
    for reps in ("8", "10"):
        await expect(page.locator("main")).to_contain_text(f"× {reps} reps")
    await page.goto(base + "/programs")
    await expect(page.get_by_text("Nested block").first).to_be_visible()


async def test_program_template_and_library_copy(browser, browser_app):
    base = browser_app["base_url"]
    page = await signed_in_page(browser, browser_app)
    page.set_default_timeout(5000)
    await page.goto(base + "/workouts/new")
    await page.get_by_label("Workout Name").fill("Independent source")
    await page.get_by_label("Cover 1").check()
    await page.get_by_role("button", name="Create Workout").click()
    await expect(page.get_by_role("heading", name="Independent source")).to_be_visible()
    await page.wait_for_url(re.compile(r"/workouts/[a-f0-9-]{36}$"))
    source = page.url
    await page.goto(base + "/programs/new")
    await page.get_by_role("button", name="Use template").click()
    template = page.locator('[data-program="beginner-5x5"]')
    cover = re.compile("cover-2")
    await expect(template.locator(".order-art")).to_have_css("background-image", cover)
    await template.click()
    await expect(page.locator("#template-preview .preview-banner")).to_have_attribute(
        "style", cover
    )
    await page.get_by_role("button", name="Replace draft").click()
    await expect(page.get_by_label("Program Name")).to_have_value(re.compile(".* copy"))
    await expect(page.get_by_label("Cover 3")).to_be_checked()
    await page.get_by_role("button", name="Add existing").click()
    dialog = page.get_by_role("dialog")
    await dialog.get_by_role("button", name="Discover").click(timeout=1500)
    extra = dialog.get_by_role("button", name="Full Body A · Squat and Bench")
    await expect(extra.locator(".order-art")).to_have_css("background-image", cover)
    await extra.click()
    await dialog.get_by_role("button", name="Library").click()
    await dialog.get_by_role("button", name=re.compile("Independent source")).click()
    await dialog.get_by_role("button", name="Add 2 workouts").click()
    await expect(page.locator("#placements strong").nth(-2)).to_contain_text(
        "Full Body A · Squat and Bench"
    )
    await expect(page.locator("#placements strong").last).to_contain_text(
        "Independent source"
    )
    expected_art = [f"var(--cover-{index})" for index in (2, 3, 2, 0)]
    read_art = "items => items.map(item => item.style.getPropertyValue('--art'))"
    rows = page.locator("#placements details")
    assert await rows.evaluate_all(read_art) == expected_art
    await page.get_by_text("Schedule & recovery", exact=True).click()
    monday = page.get_by_label("Monday workout")
    await monday.select_option(label="Independent source")
    await page.get_by_role("button", name="Remove", exact=True).last.click()
    await expect(monday).to_have_value("")
    await page.get_by_role("button", name="Undo removal").click()
    await expect(monday.locator("option:checked")).to_have_text("Independent source")
    names = await rows.locator("strong").all_text_contents()
    await page.get_by_label("Weeks").fill("6")
    await page.get_by_label("Equipment setup").select_option(label="Barbell setup")
    await page.get_by_label("Rest days").fill("2")
    await page.get_by_label("Progression", exact=True).fill("Add one rep")
    await page.get_by_role("button", name="Use template").click()
    await template.click()
    await page.get_by_role("button", name="Replace draft").click()
    await expect(rows).to_have_count(2)
    await page.get_by_role("button", name="Undo replacement").click()
    await expect(rows.locator("strong")).to_have_text(names)
    await expect(monday.locator("option:checked")).to_have_text("Independent source")
    await expect(page.get_by_label("Weeks")).to_have_value("6")
    await expect(
        page.get_by_label("Equipment setup").locator("option:checked")
    ).to_have_text("Barbell setup")
    await expect(page.get_by_label("Rest days")).to_have_value("2")
    await expect(page.get_by_label("Progression", exact=True)).to_have_value(
        "Add one rep"
    )
    await page.get_by_role("button", name="Create Program").click()
    await expect(
        page.get_by_role("button", name=re.compile("Monday Independent source"))
    ).to_be_visible()
    await check_saved_history(page, source)
    await expect(page.locator(".plan-cover")).to_have_attribute("style", cover)
    assert await page.locator(".placement-cover").evaluate_all(read_art) == expected_art
    placement = page.get_by_role("link", name=re.compile(r"\d+ Independent source"))
    await placement.click()
    assert page.url != source
    await page.get_by_role("link", name="Edit workout").click()
    await page.get_by_label("Workout name").fill("Placement only")
    await page.get_by_role("button", name="Save changes").click()
    await expect(page.locator("h1")).to_have_text("Placement only")
    await page.get_by_role("link", name="Library source").click()
    await expect(page).to_have_url(source)
    await expect(page.get_by_role("heading", name="Independent source")).to_be_visible()


@pytest.mark.parametrize(
    ("kind", "nested"), [("Program", False), ("Workout", False), ("Workout", True)]
)
@pytest.mark.parametrize("width", [390, 1280])
async def test_template_return(browser, browser_app, kind, nested, width):
    page = await signed_in_page(browser, browser_app, width, height=844)
    root = "Program" if nested else kind
    await page.goto(browser_app["base_url"] + f"/{root.lower()}s/new")
    editor = page
    if nested:
        await page.get_by_role("button", name="New Workout").click()
        editor = page.frame_locator("#child-editor iframe")
    name = editor.get_by_label(f"{kind} Name")
    await name.fill("Keep my draft")
    if kind != "Program":
        await editor.get_by_role("button", name="Add Exercise").click()
        await editor.get_by_label("Search Exercises").fill("Playwright Bench")
        await editor.get_by_role("button", name="Playwright Bench Press").first.click()
        await editor.get_by_role("button", name="Add 1 exercise").click()
        await editor.get_by_label("Reps").fill("11")
    await editor.get_by_role("button", name="Use template").click()
    picker = editor.get_by_role("dialog", name=re.compile("template"))
    if kind == "Program":
        await picker.get_by_role("searchbox").fill("Beginner")
        title = "Beginner 5×5"
    else:
        title = "Full Body A · Squat and Bench"
    result = picker.get_by_role("button", name=f"Preview {title}")
    await result.press("Enter")
    await expect(picker.get_by_role("button", name="Replace draft")).to_be_in_viewport(
        timeout=2000
    )
    if kind == "Program":
        await picker.get_by_text("Workout 01", exact=True).click()
    await picker.get_by_text("Show names", exact=True).first.click()
    exercise = picker.get_by_role("link").first
    heading = await exercise.text_content()
    await exercise.scroll_into_view_if_needed()
    await exercise.focus()
    before = await exercise.bounding_box()
    await exercise.press("Enter")
    detail = editor.get_by_role("heading", level=1, name=heading.strip())
    await expect(detail).to_be_visible()
    await page.evaluate("history.back()")
    await expect(exercise).to_be_focused()
    await page.evaluate("history.forward()")
    await expect(detail).to_be_visible()
    await page.evaluate("history.back()")
    await expect(exercise).to_be_focused()
    assert (await exercise.bounding_box())["y"] == pytest.approx(before["y"], abs=1)
    await expect(picker.get_by_text("Hide names", exact=True).first).to_be_visible()
    await page.evaluate("history.back()")
    await expect(result).to_be_focused()
    await page.evaluate("history.forward()")
    await expect(picker.get_by_role("button", name="Replace draft")).to_be_visible(
        timeout=2000
    )
    await page.evaluate("history.back()")
    await expect(result).to_be_focused()
    await page.evaluate("history.go(2)")
    await expect(detail).to_be_visible()
    await page.evaluate("history.go(-2)")
    await expect(result).to_be_focused()
    if kind == "Program":
        await expect(picker.get_by_role("searchbox")).to_have_value("Beginner")
    await page.keyboard.press("Escape")
    await expect(name).to_have_value("Keep my draft")
    if kind != "Program":
        await expect(editor.get_by_label("Reps")).to_have_value("11")


async def test_empty_workout_recovery(browser, browser_app):
    page = await signed_in_page(browser, browser_app, 390)
    await page.goto(browser_app["base_url"] + "/programs")
    origin = page.url
    await page.goto(browser_app["base_url"] + "/workouts/new")
    token = await page.locator('[name="draft_id"]').input_value()
    await page.get_by_label("Cover 6").check()
    await page.get_by_label("Workout Name").fill("   ")
    await page.get_by_role("button", name="Create Workout").click()
    await expect(page.get_by_text("Name is required")).to_be_visible()
    await expect(page.get_by_label("Cover 6")).to_be_checked()
    await expect(page.locator('[name="draft_id"]')).to_have_value(token)
    await page.get_by_role("button", name="Use template").click()
    await expect(page.get_by_role("button", name="Preview").first).to_be_visible()
    await page.keyboard.press("Escape")
    await page.get_by_role("button", name="Add Exercise").click()
    await page.get_by_label("Search Exercises").fill("Planning Treadmill Walk")
    await page.get_by_role("button", name="Planning Treadmill Walk").first.click()
    await page.get_by_role("button", name="Add 1 exercise").click()
    await page.get_by_label("Duration (hh:mm:ss)").fill("00:12:30")
    await page.get_by_label("Incline (%)").fill("2")
    await page.get_by_label("Workout Name").fill("Corrected walk")
    await page.get_by_role("button", name="Create Workout").click()
    await page.wait_for_url(re.compile(r"/workouts/[a-f0-9-]{36}$"))
    await expect(page.get_by_role("heading", name="Corrected walk")).to_be_visible()
    await expect(page.locator('[style*="var(--cover-5)"]').first).to_be_visible()
    await check_saved_history(page, origin)


async def test_edit_reps_immediately_after_adding_exercise(
    browser, browser_app, browser_now
):
    page = await signed_in_page(browser, browser_app, 390, height=844)
    await page.clock.install(time=browser_now - timedelta(minutes=1))
    await page.clock.pause_at(browser_now)
    await page.goto(browser_app["base_url"] + "/workouts/new")
    await page.get_by_role("button", name="Add Exercise").click()
    await page.get_by_label("Search Exercises").fill("Playwright Bench")
    await page.get_by_role("button", name="Playwright Bench Press").first.click()

    # Start editing before the browser paints the new position.
    await page.get_by_role("button", name="Add 1 exercise").click()
    reps = page.get_by_label("Reps", exact=True)
    await reps.focus()
    await reps.select_text()
    await page.clock.run_for(32)
    await expect(reps).to_be_focused()
    await page.keyboard.insert_text("13")
    await expect(reps).to_have_value("13")


@pytest.mark.parametrize("kind", ["Program", "Workout"])
@pytest.mark.parametrize("private", [False, True])
async def test_back_after_saving_populated_draft(browser, browser_app, kind, private):
    page = await signed_in_page(browser, browser_app, 390)
    await page.goto(browser_app["base_url"] + "/programs")
    origin = page.url
    await page.get_by_text("Create", exact=True).click()
    await page.get_by_role("link", name=f"New {kind}").click()
    await page.wait_for_url(f"**/{kind.lower()}s/new", wait_until="load")
    name = f"Saved {kind}"
    child = page
    await page.get_by_label(f"{kind} Name").fill(name)
    if kind == "Program":
        await page.get_by_role("button", name="New Workout").click()
        child = page.frame_locator("#child-editor iframe")
        await child.get_by_label("Workout Name").fill("Scheduled lift")
    if private:
        await child.get_by_role("button", name="Add Exercise").click()
        await child.get_by_role("button", name="New private Exercise").click()
        editor = child.frame_locator('iframe[title="New private Exercise"]')
        exercise = f"Private {kind} press"
        await editor.get_by_label("Exercise Name").fill(exercise)
        await editor.get_by_role("combobox", name="Equipment").select_option(
            "bodyweight"
        )
        create = editor.get_by_role("button", name="Create Exercise")
        await create.click()
        await expect(editor.get_by_role("alert")).to_have_text(
            "At least one muscle is required"
        )
        await editor.locator('[data-region="chest"]').click()
        await create.click()
        await child.get_by_label("Reps").fill("11")
    if kind == "Program":
        await child.get_by_role("button", name="Add to program").click()
        recovery = page.get_by_text("Schedule & recovery", exact=True)
        await recovery.click()
        monday = page.get_by_label("Monday workout")
        await monday.select_option(label="Scheduled lift")
        rest = page.get_by_label("Rest days")
        await rest.fill("2.0")
        await recovery.click()
        await page.get_by_role("button", name="Create Program").click()
        await expect(rest).to_be_visible()
        await expect(rest).to_have_accessible_description(
            "Enter 0 to 999999 whole rest days."
        )
        await expect(monday.locator("option:checked")).to_have_text("Scheduled lift")
        await rest.fill("2")
    elif not private:
        await page.get_by_role("button", name="Add Exercise").click()
        await page.get_by_label("Search Exercises").fill("Playwright Bench")
        await page.get_by_role("button", name="Playwright Bench Press").first.click()
        await page.get_by_role("button", name="Add 1 exercise").click()
        await page.get_by_label("Reps").fill("9")
    await page.get_by_role("button", name=f"Create {kind}").click()
    await expect(page.get_by_role("heading", name=name, exact=True)).to_be_visible()
    await page.wait_for_url(re.compile(r"/[a-f0-9-]{36}$"))
    await check_saved_history(page, origin)
    if kind == "Program":
        await expect(
            page.get_by_role("button", name=re.compile("Monday Scheduled lift"))
        ).to_be_visible()
        await page.get_by_role("link", name="1 Scheduled lift").click()
    if private:
        await expect(page.locator("main")).to_contain_text(exercise)
        await expect(page.locator("main")).to_contain_text("× 11 reps")
    elif kind == "Workout":
        await expect(page.locator("main")).to_contain_text("× 9 reps")


@pytest.mark.parametrize("invalid", ["duration", "rest"])
async def test_empty_program_recovery(browser, browser_app, invalid):
    page = await signed_in_page(browser, browser_app, 390)
    await page.goto(browser_app["base_url"] + "/programs")
    origin = page.url
    await page.goto(browser_app["base_url"] + "/programs/new")
    name = f"Recover {invalid}"
    await page.get_by_label("Program Name").fill(name)
    await page.get_by_label("Cover 6").check()
    await page.get_by_text("Schedule & recovery", exact=True).click()
    progression = page.get_by_role("textbox", name="Progression")
    await progression.fill("Add one rep each week")
    setup = page.get_by_label("Equipment setup")
    await setup.select_option(label="Barbell setup")
    rest = page.get_by_label("Rest days")
    duration = page.get_by_label("Weeks")
    await rest.fill("2.0" if invalid == "rest" else "2")
    await expect(page.get_by_text("2 full rest days", exact=False)).to_be_visible(
        timeout=1500
    )
    await duration.fill("4.0" if invalid == "duration" else "4")
    create = page.get_by_role("button", name="Create Program")
    await create.click()
    error = page.get_by_role("alert").filter(has_text="whole")
    await expect(error).to_be_visible()
    await expect(error).to_have_css(
        "color",
        await page.locator("#placements-error").evaluate(
            "el => getComputedStyle(el).color"
        ),
    )
    field = duration if invalid == "duration" else rest
    await expect(field).to_have_attribute("aria-invalid", "true")
    await expect(field).to_have_accessible_description(re.compile("whole"))
    await expect(page.get_by_label("Cover 6")).to_be_checked()
    await expect(progression).to_have_value("Add one rep each week")
    await expect(setup.locator("option:checked")).to_have_text("Barbell setup")
    if invalid == "duration":
        await expect(rest).to_have_value("2")
        await duration.fill("4")
    else:
        await expect(duration).to_have_value("4")
        await rest.fill("2")
    await create.click()
    await page.wait_for_url(re.compile(r"/[a-f0-9-]{36}$"))
    await check_saved_history(page, origin)
    await expect(page.locator(".plan-cover")).to_have_attribute(
        "style", re.compile("--cover-5")
    )
    await expect(page.locator(".plan-cover")).to_contain_text("4 weeks")
    await expect(page.locator(".plan-preferences")).to_contain_text("Barbell")
    notes = page.locator("details").get_by_text("Add one rep each week")
    await expect(notes).to_be_hidden()
    await page.locator("summary").filter(has_text="Progression").click()
    await expect(notes).to_be_visible()
    await expect(page.locator("main")).to_contain_text("2 rest days")
    await page.goto(browser_app["base_url"] + "/programs")
    await expect(page.get_by_role("link", name=re.compile(name))).to_have_count(1)


async def test_ordered_exercise_picker(browser, browser_app):
    url = browser_app["database_url"].replace("sqlite:", "sqlite+aiosqlite:")
    subprocess.run(
        [sys.executable, "-m", "seed_catalog", "default"],
        env={**os.environ, "DATABASE_URL": url},
        check=True,
    )
    page = await signed_in_page(browser, browser_app, 390)
    await page.goto(browser_app["base_url"] + "/workouts/new")
    await page.route("**/exercises/search?*", lambda route: route.abort(), times=1)
    await page.get_by_role("button", name="Add Exercise").click()
    dialog = page.get_by_role("dialog")
    await dialog.get_by_role("button", name="Retry").click(timeout=2500)
    matches = dialog.locator("#draft-results [data-key]")
    await expect(matches).to_have_count(20)
    await matches.first.click()
    await page.route("**/exercises/search?*", lambda route: route.abort(), times=1)
    await dialog.get_by_role("button", name="Show more").click()
    await dialog.get_by_role("button", name="Retry").click()
    await expect(matches).to_have_count(40)
    keys = await matches.evaluate_all("rows => rows.map(row => row.dataset.key)")
    assert len(set(keys)) == 40
    await expect(matches.first).to_have_attribute("aria-pressed", "true")
    await matches.first.click()
    await dialog.get_by_role("button", name="Holds").click()
    await dialog.get_by_role("searchbox").fill("Plank")
    hold = dialog.get_by_role("button", name=re.compile("Plank")).first
    await expect(hold.locator("svg.workout-anatomy-map")).to_be_visible()
    await expect(hold.locator("svg.ui-icon")).to_be_visible()
    await hold.click()
    await expect(dialog.get_by_role("button", name="Add 1 exercise")).to_be_enabled()
    await hold.click()
    await expect(dialog.get_by_role("button", name="Select exercises")).to_be_disabled()
    await dialog.get_by_role("button", name="Cardio", exact=True).click()
    search = dialog.get_by_role("searchbox")
    await search.fill("Planning Treadmill Walk")
    await expect(
        dialog.get_by_role("button", name="Planning Treadmill Walk")
    ).to_have_accessible_name(re.compile(r"Duration.*Distance .*Incline", re.I))
    await dialog.get_by_role("button", name="Planning Treadmill Walk").click()
    await search.fill("Playwright Bench")
    await dialog.get_by_role("button", name="Strength", exact=True).click()
    await dialog.get_by_role("button", name="Playwright Bench Press").click()
    await dialog.get_by_role("button", name="Library", exact=True).click()
    await expect(dialog.get_by_text("No matches", exact=False)).to_be_visible()
    await dialog.get_by_role("button", name="Add 2 exercises").click()
    rows = page.locator("#positions summary")
    await expect(rows).to_have_text(
        [re.compile(".*Treadmill.*"), re.compile(".*Bench.*")]
    )
    await page.get_by_role("button", name="Expand all targets").click(timeout=1500)
    await page.get_by_label("Reps", exact=True).fill("12")
    await page.get_by_role("button", name="Collapse targets").click()
    await expect(page.get_by_text("3 × 12 reps")).to_be_visible()
    await rows.last.click()
    await expect(page.get_by_label("Reps", exact=True)).to_have_value("12")


@pytest.mark.parametrize("kind", ["Program", "Workout"])
@pytest.mark.parametrize("private", [False, True])
async def test_personal_template_undo(browser, browser_app, kind, private):
    page = await signed_in_page(browser, browser_app, 390, height=844)
    page.set_default_timeout(4000)
    url = browser_app["base_url"] + f"/{kind.lower()}s/new"
    await page.goto(url)
    name = page.get_by_label(f"{kind} Name")
    original = "Personal original" if private else "Library original"
    await name.fill(original)
    editor = page
    if kind == "Program":
        await page.get_by_role("button", name="New Workout").click()
        editor = page.frame_locator("#child-editor iframe")
        await editor.get_by_label("Workout Name").fill("Library placement")
    exercise = "Playwright Bench Press"
    if private:
        exercise = f"Private {kind} template press"
        await editor.get_by_role("button", name="Add Exercise").click()
        await editor.get_by_role("button", name="New private Exercise").click()
        form = editor.frame_locator('iframe[title="New private Exercise"]')
        await form.get_by_label("Exercise Name").fill(exercise)
        await form.get_by_role("combobox", name="Equipment").select_option("bodyweight")
        await form.locator('[data-region="chest"]').click()
        await form.get_by_role("button", name="Create Exercise").click()
        await editor.get_by_label("Reps").fill("13")
    for target in ["8"] if private else ["13", "8"]:
        await editor.get_by_role("button", name="Add Exercise").click()
        await editor.get_by_label("Search Exercises").fill("Playwright Bench")
        await editor.get_by_role("button", name="Playwright Bench Press").first.click()
        await editor.get_by_role("button", name="Add 1 exercise").click()
        await editor.get_by_label("Reps").last.fill(target)
    if kind == "Program":
        await editor.get_by_role("button", name="Add to program").click()
        await page.get_by_text("Schedule & recovery", exact=True).click()
        monday = page.get_by_label("Monday workout")
        await monday.select_option(label="Library placement")
    save = page.get_by_role("button", name=f"Create {kind}")
    await save.click()
    await page.wait_for_url(re.compile(r"/[a-f0-9-]{36}$"))
    source = page.url
    await page.goto(url)
    await name.fill("Restore this")
    await page.get_by_label("Cover 6").check()
    dialog = page.get_by_role("dialog")
    for attempt in range(2):
        await page.get_by_role("button", name="Use template").click()
        await dialog.get_by_role("button", name="Library", exact=True).click()
        await dialog.get_by_role("searchbox").fill("original")
        await dialog.get_by_role("button", name=f"Preview {original}").click()
        if kind == "Program":
            await dialog.get_by_text("Workout 01", exact=True).click()
        trigger = dialog.get_by_role("link", name=exercise).first
        await trigger.click()
        await expect(
            page.get_by_role("heading", level=1, name=exercise)
        ).to_be_visible()
        await page.evaluate("history.back()")
        await expect(trigger).to_be_focused()
        await page.evaluate("history.forward()")
        await page.locator("#preview .preview-head [data-close]").click()
        await expect(trigger).to_be_focused()
        await expect(page).to_have_url(url)
        await dialog.get_by_role("button", name="Replace draft").click()
        if not attempt:
            await page.get_by_role("button", name="Undo replacement").click()
            await expect(name).to_have_value("Restore this")
            await expect(page.get_by_label("Cover 6")).to_be_checked()
    if kind == "Program":
        await page.get_by_text("Schedule & recovery", exact=True).click()
        await expect(monday.locator("option:checked")).to_have_text("Library placement")
    else:
        await expect(page.get_by_label("Reps").first).to_have_value("13")
        await expect(page.get_by_label("Reps").last).to_have_value("8")
    await name.fill("Independent clone")
    await save.click()
    await page.wait_for_url(re.compile(r"/[a-f0-9-]{36}$"))
    assert page.url != source
    if kind == "Program":
        await page.get_by_role(
            "link", name=re.compile(r"\d+ Library placement")
        ).click()
    await expect(page.locator('[data-strength-target="reps"]').first).to_contain_text(
        "13"
    )
    await expect(page.locator('[data-strength-target="reps"]').last).to_contain_text(
        "8"
    )
    await page.goto(source)
    await expect(page.get_by_role("heading", name=original)).to_be_visible()


@pytest.mark.parametrize("width", [390, 1280])
async def test_edit_independent_draft(browser, browser_app, width):
    page = await signed_in_page(browser, browser_app, width)
    page.set_default_timeout(4000)
    placement = f"{browser_app['base_url']}/programs/{browser_app['program_id']}/workouts/{browser_app['workout_id']}"
    await page.goto(placement)
    await expect(page.get_by_role("link", name="View details")).to_have_attribute(
        "href", re.compile("/sessions/.+")
    )
    await page.get_by_role("button", name="Save to Library").click()
    await page.wait_for_url(re.compile(r"^https?://[^/]+/workouts/[^/]+$"))
    copy = page.url
    edit = page.get_by_role("link", name="Edit targets")
    await edit.click()
    reps = page.locator("#positions").get_by_label("Reps").first
    await expect(page.get_by_role("group", name="Program role")).to_have_count(0)
    await expect(reps).to_be_hidden()
    first = page.locator("#positions summary").first
    await expect(first).to_contain_text("Playwright Bench Press")
    await first.press("Enter")
    await expect(reps).to_be_visible()
    await reps.fill("16")
    await page.get_by_role("link", name="Cancel").click()
    await expect(page).to_have_url(copy)
    await edit.click()
    await expect(reps).not_to_have_value("16")
    await first.press("Space")
    await reps.fill("")
    await first.press("Space")
    await page.get_by_role("button", name="Save changes").click()
    await expect(reps).to_be_focused()
    await reps.fill("16")
    await page.get_by_label("Workout Name").fill("Independent routine")
    await page.get_by_role("button", name="Save changes").click()
    await expect(page).to_have_url(copy)
    await expect(page.locator("h1")).to_have_text("Independent routine")
    await expect(page.locator('[data-strength-target="reps"]').first).to_contain_text(
        "16"
    )
    assert await page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    await page.get_by_role("button", name="Add to program").click()
    dialog = page.get_by_role("dialog")
    await dialog.get_by_label("Destination Program").select_option(index=1)
    await dialog.get_by_label("Role in destination").select_option("supplementary")
    await dialog.get_by_role("button", name="Add editable copy").click()
    await expect(page.get_by_text("Supplementary Workout", exact=True)).to_be_visible()
    await page.get_by_role("link", name="Edit workout").click()
    await expect(page.get_by_role("radio", name="Supplementary")).to_be_checked()
    await page.get_by_label("Workout Name").fill("Placement only")
    await page.get_by_role("button", name="Remove position").last.click()
    await page.get_by_role("button", name="Save changes").click()
    await expect(page.locator("h1")).to_have_text("Placement only")
    await expect(page.locator("[data-workout-position]")).to_have_count(1)
    await page.get_by_role("link", name="Library source").click()
    await expect(page).to_have_url(copy)
    await expect(page.locator("[data-workout-position]")).to_have_count(2)
    await page.goto(placement)
    await expect(page.locator("h1")).to_have_text("Browser Test Workout")
    await edit.click()
    await page.get_by_role("button", name="Save changes").click()
    await expect(page.locator("#draft-error")).to_contain_text("active session")
    await page.context.close()


async def test_saved_distance_units_in_both_editors(browser, browser_app):
    engine = create_engine(browser_app["database_url"])
    with Session(engine) as db:
        owner = db.get(Program, browser_app["program_id"]).user_id
        run = Exercise(
            name="Copied run",
            exercise_type=ExerciseType.CARDIO,
            activity_type=ActivityType.RUNNING,
        )
        workout = Workout(
            library_user_id=owner, name="Imported distances", day_number=1
        )
        workout.exercises = [
            WorkoutExercise(
                exercise=run,
                position=i,
                targets={"distance": 3},
                measurement_units=units,
                sets=None,
                reps=None,
            )
            for i, units in enumerate(({"distance": "m"}, {}), 1)
        ]
        db.add(workout)
        db.commit()
        url = f"{browser_app['base_url']}/workouts/{workout.id}"
        ids = [row.id for row in workout.exercises]
    engine.dispose()
    page = await signed_in_page(browser, browser_app, 390)
    page.set_default_timeout(3000)
    for value in ("3", "5.0"):
        for row, unit in zip(ids, ("m", "unit unknown"), strict=True):
            await page.goto(f"{url}?edit_id={row}")
            await expect(page.get_by_label(f"Distance ({unit})")).to_have_value(value)
        await page.goto(url + "/draft")
        for unit in ("m", "unit unknown"):
            row = page.locator("#positions summary").filter(has_text=f"{value} {unit}")
            await row.click()
            distance = page.get_by_label(f"Distance ({unit})")
            await expect(distance).to_have_value(value)
            await distance.fill("5")
        await page.get_by_role("button", name="Save changes").click()
        await expect(page).to_have_url(url)


@pytest.mark.parametrize("width", [320, 390])
async def test_draft_actions_stay_clear_of_scrollable_fields(
    browser, browser_app, width
):
    page = await signed_in_page(browser, browser_app, width, height=568)
    for section in ("programs", "workouts", "exercises"):
        await page.goto(f"{browser_app['base_url']}/{section}/new")
        editor = page.get_by_role("main")
        actions = page.locator(".draft-actions")
        if section != "exercises":
            alert = actions.get_by_role("alert", include_hidden=True)
            await expect(alert).to_have_count(1)
            await expect(alert).to_have_css("display", "none", timeout=1000)
        await expect(actions).to_be_in_viewport(ratio=1)
        await page.evaluate("document.fonts.ready")
        bar = await actions.bounding_box()
        fields = await editor.bounding_box()
        assert fields["y"] + fields["height"] <= bar["y"]
        scrolled = await editor.evaluate(
            "(main) => { main.scrollTop = main.scrollHeight; return main.scrollTop }"
        )
        assert scrolled > 0
        assert (await actions.bounding_box())["y"] == bar["y"]
        await expect(
            actions.get_by_role("button", name=re.compile("Create"))
        ).to_be_in_viewport(ratio=1)
    await page.close()


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [390, 1280])
@pytest.mark.parametrize("kind", ["Program", "Workout"])
async def test_empty_draft_transitions(browser, browser_app, kind, width, theme):
    page = await signed_in_page(browser, browser_app, width, height=844)
    await page.add_init_script(f"localStorage.setItem('theme', '{theme}')")
    await page.goto(f"{browser_app['base_url']}/{kind.lower()}s/new")
    program = kind == "Program"
    title = "Build your rotation" if program else "Choose your first exercise"
    prompt = page.get_by_text(title, exact=True)
    count = page.locator("#count" if program else "#exercise-count")
    rows = page.locator("#placements" if program else "#positions")
    name = page.get_by_label(f"{kind} Name")
    undo = page.get_by_role("button", name="Undo removal")
    token = page.locator('[name="draft_id"]')
    initial = await token.input_value()
    await name.fill("Restore this")
    await page.get_by_label("Cover 6").check()

    async def check(total, focus):
        await expect(count).to_have_text(str(total))
        await expect(rows.locator(".draft-row")).to_have_count(total)
        await expect(prompt).to_be_visible(visible=not total)
        await expect(focus).to_be_focused()
        await expect(token).to_have_value(initial)
        await expect(page.get_by_label("Cover 6")).to_be_checked()

    await check(0, page.get_by_label("Cover 6"))
    if program:
        await page.get_by_role("button", name="New workout").press("Enter")
        child = page.frame_locator("#child-editor iframe")
        await child.get_by_label("Workout Name").fill("First lift")
        await expect(child.get_by_role("button", name="Add exercises")).to_be_enabled()
        await child.get_by_role("button", name="Add to program").press("Enter")
        await expect(page.locator("#child-editor")).to_be_hidden()
        await check(1, rows.locator("summary"))
    else:
        await page.get_by_role("button", name="Add exercises").press("Enter")
        await page.get_by_label("Search Exercises").fill("Playwright Bench")
        await page.get_by_role("button", name="Playwright Bench Press").first.press(
            "Enter"
        )
        await page.get_by_role("button", name="Add 1 exercise").press("Enter")
        await check(1, rows.locator(".draft-choice .draft-tools"))
        await page.get_by_label("Reps").fill("8")

    remove = "Remove" if program else "Remove position"
    await rows.get_by_role("button", name=remove, exact=True).press("Enter")
    await check(0, undo)
    await expect(undo).to_be_in_viewport(ratio=1)
    # The footer can grow a second row on phones when Undo appears.
    last = page.get_by_text("Schedule & recovery", exact=True) if program else prompt
    await last.evaluate("el => el.scrollIntoView({block: 'center'})")
    await expect(last).to_be_in_viewport(ratio=1)
    bottom = await last.evaluate("el => el.getBoundingClientRect().bottom")
    assert bottom <= (await page.locator(".draft-actions").bounding_box())["y"]
    await undo.press("Enter")
    await check(1, rows.locator("summary"))
    await page.get_by_role("button", name="Use template").press("Enter")
    dialog = page.get_by_role("dialog")
    await dialog.get_by_role("button", name="Preview").first.press("Enter")
    await dialog.get_by_role("button", name="Replace draft").press("Enter")
    await page.get_by_role("button", name="Undo replacement").press("Enter")
    await check(1, name)
    await expect(name).to_have_value("Restore this")
    await expect(rows).to_contain_text(
        "First lift" if program else "Playwright Bench Press"
    )
    await page.close()
