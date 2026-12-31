import asyncio
import re
from contextlib import asynccontextmanager

import pytest
from browser_helpers import confirm_finish, jump_to, signed_in_page, start_workout
from playwright.async_api import expect
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from ui_probe import check_created_control, outlined_class
from workout_helpers import expect_prescription, prepare_workout

from app.db.models import Exercise, User
from app.db.models.exercise import Equipment

pytestmark = pytest.mark.asyncio(loop_scope="session")


async def add_alternative(page):
    position = page.locator("[data-workout-position]").last
    await position.locator("summary").first.click()
    await position.get_by_role("link", name="Add alternative").click()


async def prescribe(page, name, *, alternative=False, sets=1, reps=5, duration=None):
    if alternative:
        await add_alternative(page)
    await page.locator("#exercise-search").fill(name)
    await page.locator("#exercise-results").get_by_text(name, exact=True).click()
    if duration:
        await page.locator("#target-duration").fill(duration)
    else:
        await page.locator("#target-sets").fill(str(sets))
        await page.locator("#target-reps").fill(str(reps))
    await page.get_by_role("button", name="Add to Workout").click()
    await expect_prescription(page, name)


@pytest.mark.parametrize("width", [390, 1280])
async def test_follow_choose_resume_and_switch_options(browser, browser_app, width):
    base = browser_app["base_url"]
    name = f"Flexible Training {width}"
    program_id, workout_id, cookie = prepare_workout(browser_app["database_url"], name)
    page = await browser.new_page(
        viewport={"width": width, "height": 844},
        is_mobile=width == 390,
        has_touch=width == 390,
    )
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

    async def accept(dialog):
        await dialog.accept()

    async def cancel_switch(button):
        page.remove_listener("dialog", accept)
        page.once("dialog", lambda dialog: dialog.dismiss())
        async with page.expect_event("dialog") as warning:
            await button.click()
        page.on("dialog", accept)
        assert "Discard" in (await warning.value).message

    page.on("dialog", accept)
    await page.goto(f"{base}/programs/{program_id}/workouts/{workout_id}")
    await prescribe(page, "Barbell Bench Press")
    await prescribe(page, "Dumbbell Bench Press", alternative=True, sets=2, reps=8)
    await prescribe(page, "Goblet Squat", reps=6)
    rows = page.locator("[data-workout-exercise-id]")
    await rows.first.locator("summary").click()
    await page.get_by_role("button", name="Move down").click()
    await expect(rows.first).to_contain_text("Goblet Squat")
    await expect(rows.nth(1)).to_contain_text("Barbell Bench Press")
    await expect(rows.last).to_contain_text("Dumbbell Bench Press")
    up = page.get_by_role("button", name="Move up")
    await expect(up).to_be_focused()
    search = page.locator("#exercise-search")
    moved = asyncio.Event()
    await page.expose_function("focusMoved", moved.set)
    await search.evaluate(
        """input => document.addEventListener("submit", () => {
                    setTimeout(() => {
                        input.focus();
                        window.focusMoved();
                    }, 100);
                }, {once: true})"""
    )

    async def delay_move(route):
        await moved.wait()
        await route.continue_()

    await page.route("**/move/up", delay_move, times=1)
    await up.click()
    await expect(rows.first).to_contain_text("Barbell Bench Press")
    await expect(rows.nth(1)).to_contain_text("Dumbbell Bench Press")
    await expect(rows.last).to_contain_text("Goblet Squat")
    await expect(search).to_be_focused()
    await prescribe(page, "Outdoor Walking", duration="00:10:00")
    await prescribe(page, "Treadmill Walking", alternative=True, duration="00:10:00")
    await prescribe(page, "Cycling", alternative=True, duration="00:20:00")
    await page.goto(f"{base}/programs/{program_id}/publish")
    await expect(page.get_by_text("or", exact=True)).to_have_count(3)
    await expect(
        page.get_by_text("Unrack and lower the bar", exact=False)
    ).to_be_visible()
    await page.get_by_label("Public author name").fill("Coach")
    await page.get_by_label("Strength", exact=True).check()
    await page.get_by_label("Sessions per week").fill("3")
    await page.get_by_role("button", name="Confirm publication").click()
    await expect(page).to_have_url(f"{base}/programs/published")
    await page.context.clear_cookies()
    await page.context.add_cookies([{"name": "session", "value": cookie, "url": base}])
    await page.goto(f"{base}/discover/programs?equipment=dumbbell&equipment=other")
    await page.get_by_role("link", name=re.compile(name)).click()
    await expect(page.get_by_text("or", exact=True)).to_have_count(3)
    await page.get_by_text("Workout 01", exact=True).click()
    press = page.get_by_role("article").filter(
        has=page.get_by_role("heading", name="Barbell Bench Press")
    )
    await press.get_by_title("Equipment and instructions").click()
    await expect(
        page.get_by_text("Unrack and lower the bar", exact=False)
    ).to_be_visible()
    await page.get_by_role("button", name="Follow Program").click()
    await expect(
        page.get_by_role("button", name="Start Press squat and move")
    ).to_be_visible()
    await page.get_by_role("link", name=re.compile("Press squat and move")).click()
    positions = page.locator("[data-workout-position]")
    await expect(positions).to_have_count(3)
    await expect(positions.first).to_contain_text("Unrack and lower the bar")
    await expect(positions.first.locator("[data-workout-exercise-id]")).to_have_count(2)
    await expect(positions.first.get_by_text("or", exact=True)).to_have_count(1)
    await expect(positions.first.locator(".workout-anatomy-map")).to_have_count(2)
    for thumbnail in await positions.first.locator(".workout-anatomy-map").all():
        await expect(thumbnail).to_have_css("height", "68px")
    await expect(positions.first.locator(".plan-flag")).to_have_text("Preferred")
    await expect(
        positions.first.locator('[data-strength-target="reps"]').first
    ).to_be_visible()
    await expect(
        positions.first.get_by_role("link", name="Add alternative")
    ).to_be_hidden()
    await expect(positions.last.get_by_text("or", exact=True)).to_have_count(2)
    anatomy = await page.locator(".workout-muscle-map").bounding_box()
    start = await page.get_by_role("button", name="Start").bounding_box()
    first = await positions.first.bounding_box()
    assert start["y"] + start["height"] <= anatomy["y"]
    if width == 390:
        last = await positions.last.bounding_box()
        assert last["y"] + last["height"] <= anatomy["y"]
    else:
        assert first["x"] + first["width"] < anatomy["x"]
        assert anatomy["y"] <= first["y"]
    assert start["y"] + start["height"] <= first["y"]
    assert await page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    workout = page.url
    await expect(page.get_by_role("link", name="View Workout Progress")).to_be_visible()
    await start_workout(page.get_by_role("button", name="Start"))
    pending = page.locator("[data-pending-choice]")
    await expect(pending).to_have_count(2)
    await expect(
        page.get_by_role("heading", name="Choose your exercise")
    ).to_be_visible()
    await expect(
        pending.get_by_role("button", name="Dumbbell Bench Press")
    ).to_have_accessible_description(re.compile("2 × 8 reps"))
    assert await page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    cards = page.locator("[data-exercise-card]")
    squat = cards.filter(has_text="Goblet Squat")
    notes = squat.get_by_label("Notes / RPE for set 1")
    await jump_to(squat)
    await squat.get_by_text("Notes & discomfort").click()
    await notes.fill("Warm up")
    await squat.get_by_label("kg").fill("15")
    await jump_to(cards.first)
    await pending.get_by_role("button", name="Dumbbell Bench Press").press("Enter")
    await expect(cards.first.locator("[data-set-url]")).to_have_count(2)
    await expect(cards.first.get_by_label("kg").first).to_be_focused()
    await expect(notes).to_have_value("Warm up")
    await expect(squat.get_by_label("kg")).to_have_value("15")
    session = page.url
    await page.goto(workout)
    await page.get_by_label("Details for Cycling").click()
    await page.get_by_role("button", name="Remove Cycling").click()
    await expect(page.get_by_role("button", name="Remove Cycling")).to_have_count(0)
    await prescribe(page, "Cycling", alternative=True, duration="00:15:00")
    await start_workout(page.get_by_role("button", name="Start"))
    await expect(page).to_have_url(session)
    await expect(cards.first).to_contain_text("Dumbbell Bench Press")
    await expect(pending).to_have_count(1)

    async def focus_squat_during_choice(route):
        await jump_to(squat)
        await squat.get_by_text("Notes & discomfort").click()
        await notes.focus()
        await route.continue_()

    await page.route("**/choose", focus_squat_during_choice, times=1)
    await jump_to(cards.last)
    await expect(pending.get_by_role("button", name="Cycling")).to_contain_text("20:00")
    await pending.get_by_role("button", name="Cycling").click()
    await expect(pending).to_have_count(0)
    await expect(notes).to_be_focused()
    await expect(cards.last).to_contain_text("Cycling")
    await jump_to(cards.last)
    await expect(cards.last.get_by_role("group", name="Targets")).to_contain_text(
        "20 min"
    )
    await expect(cards.last.get_by_role("button", name="Start timer")).to_be_visible()
    await cards.last.get_by_role("button", name="Start timer").click()
    pause = cards.last.get_by_role("button", name="Pause timer")
    await expect(pause).to_be_visible()
    await cards.last.get_by_role("button", name="How to").click()
    guide = page.get_by_role("dialog", name="Cycling")
    await expect(guide).to_contain_text("Pedal smoothly")
    await guide.get_by_role("button", name="Close").click()
    await expect(pause).to_be_visible()
    await cards.last.get_by_role("button", name="Switch", exact=True).click()
    picker = page.get_by_role("dialog", name="Switch exercise")
    await expect(picker.get_by_role("button", name="Cycling")).to_have_attribute(
        "aria-current", "true"
    )
    walk = picker.get_by_role("button", name="Outdoor Walking")
    await cancel_switch(walk)
    await expect(pause).to_be_visible()
    held = asyncio.Event()
    release = asyncio.Event()

    async def delay_switch(route):
        held.set()
        await release.wait()
        await route.abort()

    await page.route("**/choose", delay_switch, times=1)
    await walk.click()
    await asyncio.wait_for(held.wait(), timeout=5)
    try:
        await expect(page.get_by_label("Minutes", exact=True)).not_to_be_editable()
        await expect(pause).to_be_disabled(timeout=1000)
    finally:
        release.set()
    await expect(picker.get_by_role("status")).to_contain_text("Could not load")
    await expect(page.get_by_label("Minutes", exact=True)).to_be_editable()
    await expect(pause).to_be_enabled()
    await walk.click()
    await expect(picker).to_be_hidden()
    await expect(
        cards.last.get_by_role("link", name="Outdoor Walking", exact=True)
    ).to_be_visible()
    await cards.last.get_by_role("button", name="Switch", exact=True).click()
    await cards.last.get_by_role("button", name="Cycling").click()
    await expect(
        cards.last.get_by_role("link", name="Cycling", exact=True)
    ).to_be_visible()
    await expect(cards.last.get_by_role("button", name="Start timer")).to_be_visible()
    await jump_to(cards.first)
    first_set = cards.first.locator("[data-set-url]").first
    weight = "25" if width == 390 else "30"
    await first_set.get_by_label("kg").fill(weight)
    await first_set.get_by_label("Reps", exact=True).fill("8")
    await page.get_by_role("button", name="Log set 1").click()
    await expect(first_set).to_have_attribute("data-completed", "")
    await expect(cards.first.locator("[data-switch-choice]")).to_have_count(0)
    await jump_to(cards.last)
    await page.get_by_label("Minutes", exact=True).fill("20")
    await page.get_by_role("button", name="Save effort").click()
    await expect(cards.last).to_have_attribute("data-completed", "")
    await jump_to(cards.last)
    await expect(page.get_by_role("button", name="Edit result")).to_be_visible()
    await confirm_finish(page)
    totals = page.get_by_role("group", name="Cardio totals")
    await expect(totals).to_contain_text("20:00")
    await expect(page.get_by_text(f"{weight} kg", exact=True)).to_be_visible()
    await expect(page.get_by_text("Outdoor Walking", exact=True)).to_have_count(0)
    await page.goto(workout)
    await start_workout(page.get_by_role("button", name="Start"))
    await expect(pending).to_have_count(1)
    await expect(cards.first.locator("[data-set-url]")).to_have_count(2)
    weight_input = cards.first.get_by_label("kg").first
    await expect(weight_input).to_have_attribute("data-suggestion", re.compile(weight))
    await cards.first.get_by_text("Notes & discomfort").filter(visible=True).click()
    rating = cards.first.get_by_label("Private discomfort")
    await rating.select_option("0")
    await cards.first.get_by_role("button", name="Switch", exact=True).click()
    switch = picker.get_by_role("button", name="Barbell Bench Press")
    await cancel_switch(switch)
    await picker.get_by_role("button", name="Close").click()
    await expect(rating).to_have_value("0")
    await rating.select_option("")
    await weight_input.fill("37")
    await cards.first.get_by_role("button", name="Switch", exact=True).click()
    await cancel_switch(switch)
    await expect(weight_input).to_have_value("37")
    await switch.click()
    await expect(cards.first.locator("[data-set-url]")).to_have_count(1)
    await expect(weight_input).not_to_have_attribute(
        "data-suggestion", re.compile(weight)
    )
    await jump_to(cards.last)
    await pending.get_by_role("button", name="Outdoor Walking").click()
    await expect(pending).to_have_count(0)
    await expect(cards.first).to_contain_text("Barbell Bench Press")
    await expect(cards.last).to_contain_text("Outdoor Walking")
    await page.get_by_label("Minutes", exact=True).fill("10")
    await page.get_by_role("button", name="Save effort").click()
    await expect(cards.last).to_have_attribute("data-completed", "")
    await jump_to(cards.last)
    await expect(page.get_by_role("button", name="Edit result")).to_be_visible()
    await confirm_finish(page)
    await expect(totals).to_contain_text("10:00")
    await page.goto(session)
    await expect(totals).to_contain_text("20:00")
    await expect(page.get_by_text("Cycling", exact=True).first).to_be_visible()
    await page.get_by_role(
        "link", name="Open personal Progress for this Exercise"
    ).first.click()
    await expect(page.locator("body")).to_contain_text("Dumbbell Bench Press")
    await expect(
        page.get_by_role("button", name=f"Best weight · {weight} kg")
    ).to_be_visible()


async def test_retry_swimming_alternative_after_invalid_distance(browser, browser_app):
    base = browser_app["base_url"]
    program, workout, _ = prepare_workout(browser_app["database_url"], "Pool training")
    page = await browser.new_page(viewport={"width": 390, "height": 844})
    await page.context.add_cookies(
        [
            {
                "name": "session",
                "value": browser_app["session_cookie"],
                "url": base,
            }
        ]
    )
    await page.goto(f"{base}/programs/{program}/workouts/{workout}")
    await prescribe(page, "Goblet Squat")
    await prescribe(page, "Barbell Bench Press", alternative=True, sets=4)
    rows = page.locator("[data-workout-exercise-id]")
    edit = rows.last.get_by_role("link", name="Edit", exact=True)
    await rows.last.locator("summary").click()
    await edit.click()
    sets = page.get_by_label("Sets", exact=True)
    await expect(sets).to_have_value("4")
    await page.locator("#exercise-search").fill("Swimming")
    await page.locator("#exercise-results").get_by_text("Swimming", exact=True).click()

    async def expect_swimming():
        await expect(page.locator("#selected-exercise-name")).to_have_text("Swimming")
        await expect(page.locator("#cardio-targets label:visible")).to_have_text(
            [
                "Duration (hh:mm:ss)",
                "Distance (m)",
                "Average heart rate (bpm)",
                "Calories (kcal)",
            ]
        )
        await expect(sets).to_be_disabled()
        await expect(sets).to_be_hidden()

    await expect_swimming()
    distance = page.get_by_label("Distance (m)")
    notes = page.get_by_label("Notes (optional)", exact=True)
    await distance.fill("0")
    await notes.fill("Easy laps")
    save = page.get_by_role("button", name="Save changes")
    await save.click()
    await expect(page.get_by_role("alert")).to_contain_text(
        "Distance must be greater than zero"
    )
    await expect_swimming()
    await expect(distance).to_have_value("0")
    await expect(notes).to_have_value("Easy laps")
    await distance.fill("500.5")
    await save.click()
    await expect(rows.last).to_contain_text("500.5 m")
    await page.reload()
    await expect(rows).to_have_count(2)
    await expect(rows.first).to_contain_text("Goblet Squat")
    await rows.last.locator("summary").click()
    await edit.click()
    await expect_swimming()
    await expect(distance).to_have_value("500.5")
    await expect(notes).to_have_value("Easy laps")
    await expect(sets).to_have_value("")


@asynccontextmanager
async def cardio_session(browser, browser_app, name):
    base = browser_app["base_url"]
    walk = dict(sets=None, reps=None, targets={"duration": 600})
    ride = dict(sets=None, reps=None, targets={"duration": 1200})
    program, workout, cookie = prepare_workout(
        browser_app["database_url"],
        name,
        personal=True,
        positions=(
            {"Outdoor Walking": walk, "Cycling": ride},
            {"Treadmill Walking": walk},
        ),
    )
    context = await browser.new_context()
    page = await context.new_page()
    page.set_default_timeout(5000)
    page.on("dialog", lambda dialog: dialog.accept())
    await page.context.add_cookies([{"name": "session", "value": cookie, "url": base}])
    await page.goto(f"{base}/programs/{program}/workouts/{workout}")
    for exercise in ("Outdoor Walking", "Cycling", "Treadmill Walking"):
        await expect_prescription(page, exercise)
    await start_workout(page.get_by_role("button", name="Start"))
    cards = page.locator("[data-exercise-card]")
    await cards.first.get_by_role("button", name="Cycling").click()
    await cards.first.get_by_role("button", name="Start timer").click()
    await expect(cards.first.get_by_role("button", name="Pause timer")).to_be_visible()
    yield page, cards.first, cards.last


async def test_late_timer_snapshot_preserves_new_selection_duration(
    browser, browser_app
):
    async with cardio_session(browser, browser_app, "Late timer") as (
        page,
        first,
        second,
    ):
        await first.get_by_role("button", name="Stop timer").click()
        await expect(first.get_by_role("button", name="Start timer")).to_be_visible()
        requests = asyncio.Queue()
        await page.route("**/timer", requests.put_nowait)
        await jump_to(second)
        await second.get_by_role("button", name="Start timer").click()
        route = await asyncio.wait_for(requests.get(), 5)
        response = await route.fetch()
        assert response.status == 200
        await jump_to(first)
        await first.get_by_role("button", name="Switch", exact=True).click()
        await first.get_by_role("button", name="Outdoor Walking").click()
        await expect(
            first.get_by_role("link", name="Outdoor Walking", exact=True)
        ).to_be_visible()
        await first.get_by_role("button", name="Switch", exact=True).click()
        await first.get_by_role("button", name="Cycling").click()
        await expect(
            first.get_by_role("link", name="Cycling", exact=True)
        ).to_be_visible()
        await first.get_by_label("Minutes", exact=True).fill("05")
        await first.get_by_label("Seconds", exact=True).fill("15")
        await route.fulfill(response=response)
        await expect(second.get_by_role("button", name="Pause timer")).to_be_visible()
        await expect(first.get_by_label("Minutes", exact=True)).to_have_value("05")
        await expect(first.get_by_label("Seconds", exact=True)).to_have_value("15")


async def test_stale_timer_controls_and_finish_review_after_reselection(
    browser, browser_app
):
    async with cardio_session(browser, browser_app, "Two tabs") as (
        page,
        first,
        second,
    ):
        other = await page.context.new_page()
        other.on("dialog", lambda dialog: dialog.accept())
        await other.goto(page.url)
        await other.get_by_role("button", name="Switch", exact=True).click()
        await other.get_by_role("button", name="Outdoor Walking").click()
        await expect(
            other.get_by_role("link", name="Outdoor Walking", exact=True)
        ).to_be_visible()
        await other.get_by_role("button", name="Switch", exact=True).click()
        await other.get_by_role("button", name="Cycling").click()
        await expect(
            other.get_by_role("link", name="Cycling", exact=True)
        ).to_be_visible()
        await expect(
            other.get_by_role("button", name="Start timer", include_hidden=True)
        ).to_have_count(2)
        unrelated = other.locator("[data-exercise-card]").last
        await jump_to(unrelated)
        await unrelated.get_by_role("button", name="Start timer").click()
        await unrelated.get_by_role("button", name="Stop timer").click()
        await expect(
            unrelated.get_by_role("button", name="Start timer")
        ).to_be_visible()
        await jump_to(second)
        await second.get_by_label("Minutes", exact=True).fill("05")
        await second.get_by_label("Seconds", exact=True).fill("15")
        await jump_to(first)
        await first.get_by_role("button", name="Pause timer").click()
        await expect(first.get_by_role("button", name="Start timer")).to_be_visible()
        await expect(first).to_contain_text("The selection changed")
        await expect(first).to_contain_text("Ready · 00:00")
        await expect(second).to_contain_text("Stopped ·")
        await expect(second.get_by_label("Minutes", exact=True)).to_have_value("05")
        await expect(second.get_by_label("Seconds", exact=True)).to_have_value("15")

        await jump_to(other.locator("[data-exercise-card]").first)
        await (
            other.locator("[data-exercise-card]")
            .first.get_by_role("button", name="Start timer")
            .click()
        )
        await expect(other.get_by_role("button", name="Pause timer")).to_be_visible()
        await confirm_finish(page)
        dialog = page.get_by_role("dialog", name="Finish with a running timer?")
        await expect(dialog).to_contain_text("Cycling")
        await dialog.get_by_role("button", name="Discard timer and finish").click()
        await expect(page.get_by_text("Skipped", exact=True).first).to_be_visible()


@pytest.fixture(scope="module")
def recovery_styles(tmp_path_factory):
    return outlined_class(tmp_path_factory, "btn-ghost")


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [390, 1280])
async def test_finish_refresh_after_another_tab_times_a_different_option(
    browser, browser_app, recovery_styles, width, theme
):
    async with cardio_session(browser, browser_app, "Changed timer") as (
        page,
        _,
        second,
    ):
        await page.set_viewport_size({"width": width, "height": 844})
        await page.evaluate("theme => localStorage.setItem('theme', theme)", theme)
        await page.reload()
        await expect(page.locator("html")).to_have_class(
            "light" if theme == "light" else ""
        )
        await jump_to(second)
        await second.get_by_label("Minutes", exact=True).fill("05")
        await second.get_by_label("Seconds", exact=True).fill("15")
        other = await page.context.new_page()
        other.on("dialog", lambda dialog: dialog.accept())
        await other.goto(page.url)
        await other.get_by_role("button", name="Switch", exact=True).click()
        await other.get_by_role("button", name="Outdoor Walking").click()
        await expect(
            other.get_by_role("link", name="Outdoor Walking", exact=True)
        ).to_be_visible()
        await expect(
            other.get_by_role("button", name="Start timer", include_hidden=True)
        ).to_have_count(2)
        await other.get_by_role("button", name="Start timer").first.click()
        await expect(other.get_by_role("button", name="Pause timer")).to_be_visible()

        dialog = page.get_by_role("dialog", name="Finish with a running timer?")
        discard = dialog.get_by_role("button", name="Discard timer and finish")
        await confirm_finish(page)
        await expect(dialog).to_contain_text("Cycling")
        await discard.click()
        refresh = page.get_by_role("button", name="Refresh session")
        await expect(refresh).to_be_focused()
        await refresh.click(trial=True)
        await check_created_control(
            page, refresh, second.get_by_label("Minutes", exact=True), recovery_styles
        )
        await expect(
            page.get_by_text("Refreshing discards unsaved entries.", exact=False)
        ).to_be_visible()
        await expect(second.get_by_label("Minutes", exact=True)).to_have_value("05")
        await expect(second.get_by_label("Seconds", exact=True)).to_have_value("15")

        await refresh.press("Enter")
        await expect(page.get_by_role("button", name="Pause timer")).to_be_visible()
        await confirm_finish(page)
        await expect(dialog).to_contain_text("Outdoor Walking")
        await discard.click()
        await expect(page.get_by_text("Skipped", exact=True).first).to_be_visible()


BENCH_PRESS = ({"Barbell Bench Press": dict(sets=1, reps=5, rest_seconds=90)},)


@asynccontextmanager
async def private_workout(browser, browser_app, name, *, width=390, positions=()):
    base = browser_app["base_url"]
    program, workout, cookie = prepare_workout(
        browser_app["database_url"], name, personal=True, positions=positions
    )
    account = {**browser_app, "session_cookie": cookie}
    page = await signed_in_page(browser, account, width)
    page.set_default_timeout(4000)
    await page.goto(f"{base}/programs/{program}/workouts/{workout}")
    page.on("dialog", lambda dialog: dialog.accept())
    for options in positions:
        for label in options:
            await expect_prescription(page, label)
    yield page, program


@pytest.mark.parametrize("width", [390, 1280])
@pytest.mark.parametrize("theme", ["light", "dark"])
async def test_exercise_guide_and_picker(browser, browser_app, width, theme):
    bench = "Barbell Bench Press"
    alternative = "Dumbbell Bench Press"
    async with private_workout(
        browser,
        browser_app,
        f"Exercise guide {width} {theme}",
        width=width,
        positions=({bench: dict(sets=3, reps=8), alternative: dict(sets=2, reps=10)},),
    ) as (page, _):
        await page.add_init_script(f"localStorage.setItem('theme', '{theme}')")
        await start_workout(page.get_by_role("button", name="Start"))
        await page.get_by_role("button", name=bench, exact=True).press("Enter")
        weight = page.get_by_role("spinbutton", name="Weight")
        await weight.fill("45")
        how_to = page.get_by_role("button", name="How to")
        await how_to.press("Enter")
        guide = page.get_by_role("dialog", name=bench)
        await expect(guide.get_by_role("button", name="Close")).to_be_focused()
        muscles = guide.get_by_role("region", name="Muscles worked")
        await expect(muscles.locator("svg")).to_be_in_viewport()
        await expect(muscles).to_contain_text("Chest")
        await expect(muscles).to_contain_text("Front Delts, Triceps")
        await expect(guide).to_contain_text("Unrack and lower the bar")
        await expect(
            guide.get_by_role("link", name="View in Discover")
        ).to_have_attribute("target", "_blank")
        save = guide.get_by_role("button", name="Save Exercise")
        remove = guide.get_by_role("button", name="Remove from Saved")
        await page.route(
            "**/discover/exercises/*/save", lambda route: route.abort(), times=1
        )
        await save.press("Enter")
        await expect(guide.get_by_role("status")).to_contain_text("Try again")
        await expect(save).to_be_focused()
        await save.press("Enter")
        await expect(remove).to_be_focused()
        await expect(guide.get_by_role("status")).to_be_empty()
        await expect(remove).to_have_attribute("aria-pressed", "true")
        saved = await page.request.get(f"{browser_app['base_url']}/exercises/saved")
        assert bench in await saved.text()
        await page.keyboard.press("Escape")
        await expect(how_to).to_be_focused()
        await expect(weight).to_have_value("45")

        image = page.get_by_role("button", name=f"View instructions for {bench}")
        await image.click()
        await remove.press("Space")
        await expect(save).to_be_focused()
        await expect(save).to_have_attribute("aria-pressed", "false")
        saved = await page.request.get(f"{browser_app['base_url']}/exercises/saved")
        assert bench not in await saved.text()
        await guide.get_by_role("button", name="Back").click()
        await expect(image).to_be_focused()
        switch = page.get_by_role("button", name="Switch", exact=True)
        await switch.press("Enter")
        picker = page.get_by_role("dialog", name="Switch exercise")
        await expect(picker.get_by_role("button", name="Close")).to_be_focused()
        await expect(picker.locator("svg.workout-anatomy-map")).to_have_count(2)
        await expect(picker.get_by_role("button", name=alternative)).to_contain_text(
            "2 × 10 reps"
        )
        await picker.get_by_role("button", name=bench, exact=True).press("Enter")
        await expect(switch).to_be_focused()
        await expect(weight).to_have_value("45")

        await switch.click()
        await picker.get_by_role("button", name=alternative).press("Enter")
        await expect(weight).to_be_focused()
        await expect(weight).to_have_value("")
        await how_to.click()
        updated = page.get_by_role("dialog", name=alternative)
        await expect(updated).to_contain_text("Keep shoulders retracted")
        await expect(updated).not_to_contain_text("Unrack and lower the bar")
        await page.route(
            "**/discover/exercises/*/save",
            lambda route: route.fulfill(status=404),
            times=1,
        )
        await updated.get_by_role("button", name="Save Exercise").click()
        await expect(updated.get_by_role("status")).to_contain_text(
            "no longer available"
        )


async def make_supplementary(page):
    await page.get_by_text("Edit Workout", exact=True).click()
    await page.get_by_label("Program role").select_option("supplementary")
    await page.get_by_role("button", name="Save Workout", exact=True).click()
    await expect(page.get_by_text("Supplementary Workout", exact=True)).to_be_visible()


async def create_private_walk(page, name):
    await page.get_by_role("button", name="New private Exercise").click()
    editor = page.frame_locator('iframe[title="New private Exercise"]')
    await expect(editor.get_by_label("Exercise Name")).to_be_focused()
    await editor.get_by_role("radio", name="Cardio").check()
    await editor.get_by_label("Activity").select_option("walking")
    await editor.get_by_label("Exercise Name").fill(name)
    await editor.get_by_role("button", name="Create Exercise").click()
    await expect(page.locator("#selected-exercise-name")).to_have_text(name)


async def test_inline_private_alternative(browser, browser_app):
    base = browser_app["base_url"]
    async with private_workout(browser, browser_app, "Private option") as (
        page,
        program,
    ):
        await prescribe(page, "Barbell Bench Press")
        await add_alternative(page)
        await create_private_walk(page, "Quiet walking")
        await expect(page.get_by_text("Private", exact=True)).to_be_visible()
        await expect(page.locator("#selected-exercise-name")).to_have_text(
            "Quiet walking"
        )
        await page.locator("#target-duration").fill("10:00")
        await page.get_by_role("button", name="Add to Workout").click()
        await expect_prescription(page, "Quiet walking")
        await page.goto(f"{base}/programs/{program}/publish")
        await page.get_by_role("link", name="Replace Quiet walking").click()
        await page.locator("#exercise-search").fill("Walking")
        await (
            page.locator("#exercise-results")
            .get_by_text("Outdoor Walking", exact=True)
            .click()
        )
        await page.locator("#target-duration").fill("10:00")
        await page.get_by_role("button", name="Save changes").click()
        await expect_prescription(page, "Outdoor Walking")
        assert (await page.goto(f"{base}/programs/{program}/publish")).status == 200
        await expect(page.get_by_text("Quiet walking")).to_have_count(0)


async def test_switch_between_same_name_walks(browser, browser_app):
    name = "Outdoor Walking"
    async with private_workout(browser, browser_app, "Walk options") as (page, _):
        await prescribe(page, name, duration="10:00")
        await add_alternative(page)
        await create_private_walk(page, name)
        await page.locator("#target-duration").fill("10:00")
        await page.get_by_role("button", name="Add to Workout").click()
        walks = page.get_by_role("link", name=name, exact=True)
        await expect(walks).to_have_count(2)
        shared_url = await walks.first.get_attribute("href")
        private_url = await walks.last.get_attribute("href")
        assert shared_url != private_url

        await start_workout(page.get_by_role("button", name="Start"))
        shared = page.get_by_role("button", name=name, exact=True)
        private = page.get_by_role("button", name="Outdoor Walking Private", exact=True)
        await expect(shared).to_be_visible()
        await expect(private).to_be_visible()
        await shared.click()
        await expect(walks).to_have_attribute("href", shared_url)
        await page.get_by_role("button", name="Switch", exact=True).click()
        await private.click()
        await expect(walks).to_have_attribute("href", private_url)
        await page.reload()
        await expect(walks).to_have_attribute("href", private_url)
        await page.get_by_role("button", name="Switch", exact=True).click()
        await shared.click()
        await expect(walks).to_have_attribute("href", shared_url)


async def test_matching_private_and_shared_walks(browser, browser_app):
    name = "Outdoor Walking"
    async with private_workout(browser, browser_app, "Matching walks") as (page, _):
        await prescribe(page, name, duration="10:00")
        await create_private_walk(page, name)
        await page.locator("#exercise-search").fill(name)
        matches = page.locator("#exercise-results").get_by_role("button", name=name)
        await expect(matches).to_have_count(2)
        private = matches.filter(has_text="Private")
        await expect(private.get_by_text("Private", exact=True)).to_be_in_viewport(
            ratio=1
        )
        selected_private = page.locator("#add-exercise-form").get_by_text(
            "Private", exact=True
        )
        await matches.filter(has_not_text="Private").click()
        await expect(selected_private).to_be_hidden()
        await page.locator("#exercise-search").fill(name)
        await private.click()
        await expect(selected_private).to_be_visible()
        await page.locator("#target-duration").fill("20:00")
        await page.get_by_role("button", name="Add to Workout").click()
        await expect(page.locator("[data-workout-exercise-id]")).to_have_count(2)

        marker = page.get_by_text("Private", exact=True).filter(visible=True)
        await expect(marker).to_be_visible()
        await start_workout(page.get_by_role("button", name="Start"))
        cards = page.locator("[data-exercise-card]")
        await jump_to(cards.last)
        await expect(cards.last.get_by_text("Private", exact=True)).to_be_visible()
        for count, minutes in enumerate(["10", "20"], 1):
            card = cards.first
            await jump_to(card)
            await card.get_by_label("Minutes", exact=True).fill(minutes)
            await page.get_by_role("button", name="Save effort").click()
            await expect(
                page.locator("[data-cardio-url][data-completed]")
            ).to_have_count(count)
        await confirm_finish(page)
        await expect(page.get_by_role("group", name="Cardio totals")).to_be_visible()

        await expect(marker).to_be_visible()
        await page.goto(f"{browser_app['base_url']}/progress/exercises?range=all&q=")
        await page.get_by_role("searchbox", name="Search Exercises by name").fill(name)
        await page.get_by_role("button", name="Search Progress").click()
        await expect(page.get_by_role("link", name=name, exact=True)).to_be_visible()
        await page.get_by_role("link", name="Outdoor Walking Private").click()
        await expect(page.get_by_role("heading", name=name)).to_be_visible()
        await expect(marker).to_be_visible()


async def test_reuse_workout_and_review_library_changes(browser, browser_app):
    base = browser_app["base_url"]
    async with private_workout(
        browser, browser_app, "Reusable presses", positions=BENCH_PRESS
    ) as (page, program):
        await page.get_by_role("button", name="Save to Library").click()
        await expect(page).to_have_url(re.compile(r"/workouts/[a-f0-9-]+$"))
        source = page.url
        await page.goto(f"{base}/workouts")
        card = page.get_by_role("link", name=re.compile("Press squat and move", re.I))
        await expect(card).to_contain_text("1 exercise · 1 set")
        for width, columns in ((1280, 3), (768, 2), (390, 1)):
            await page.set_viewport_size({"width": width, "height": 844})
            assert (
                await card.evaluate(
                    "a => getComputedStyle(a.parentElement).gridTemplateColumns.split(' ').length"
                )
                == columns
            )
        await card.click()
        await expect(page).to_have_url(source)
        await page.goto(f"{base}/programs/{program}")
        await page.locator(f'a[href="/programs/{program}/workouts/new"]').first.click()
        await page.get_by_label("Library Workout").select_option(
            label="Press squat and move"
        )
        await page.get_by_role("button", name="Add editable copy").click()
        await expect(page.get_by_text("Review source changes")).to_be_visible()
        await expect(page.get_by_role("link", name="Library source")).to_have_text(
            "Library source"
        )
        for width in (1280, 390):
            await page.set_viewport_size({"width": width, "height": 844})
            actions = [
                page.get_by_role("button", name="Save to Library"),
                page.get_by_role("link", name="Library source"),
                page.get_by_role("link", name="Review source changes"),
                page.get_by_text("Edit Workout", exact=True),
            ]
            # The header changes height during resize. Read every gap in one frame.
            boxes = await page.evaluate(
                "actions => actions.map(action => action.getBoundingClientRect().toJSON())",
                [await action.element_handle() for action in actions],
            )
            assert all(box["width"] and box["height"] for box in boxes), boxes
            for first, second in zip(boxes, boxes[1:]):
                assert (
                    first["x"] + first["width"] + 10 <= second["x"]
                    or first["y"] + first["height"] + 10 <= second["y"]
                ), boxes
        placement = page.url
        await make_supplementary(page)
        await page.goto(source)
        await expect(page.get_by_label("Program role")).to_have_count(0)
        await prescribe(page, "Dumbbell Bench Press", alternative=True)
        await page.goto(placement)
        await expect(
            page.get_by_text("Dumbbell Bench Press", exact=True)
        ).to_have_count(0)
        await page.get_by_text("Review source changes").click()
        await expect(
            page.get_by_text(re.compile(r"Copied revision [0-9a-f]{8}"))
        ).to_be_visible()
        placement_review = page.get_by_role("region", name="Your placement")
        library_review = page.get_by_role("region", name="Library source")
        await expect(placement_review).not_to_contain_text("Dumbbell Bench Press")
        await expect(
            library_review.get_by_text("or Dumbbell Bench Press")
        ).to_be_visible()
        await page.get_by_role("link", name="Keep my copy").click()
        await expect(page).to_have_url(placement)
        await expect(
            page.get_by_text("Dumbbell Bench Press", exact=True)
        ).to_have_count(0)
        await page.get_by_role("link", name="Review source changes").click()
        await page.get_by_role("button", name="Adopt source changes").click()
        await expect(page).to_have_url(placement)
        await expect(
            page.get_by_text("Supplementary Workout", exact=True)
        ).to_be_visible()
        await expect(
            page.get_by_text("Dumbbell Bench Press", exact=True)
        ).to_be_visible()


@pytest.mark.parametrize("width", [390, 1280])
async def test_separate_plank_correction(browser, browser_app, width):
    async with private_workout(browser, browser_app, f"Plank {width}", width=width) as (
        page,
        _,
    ):
        await page.locator("#exercise-search").fill("Side Plank")
        await (
            page.locator("#exercise-results")
            .get_by_text("Side Plank", exact=True)
            .click()
        )
        await expect(page.locator("#target-reps")).to_be_hidden()
        await page.locator("#target-seconds").fill("30")
        await page.locator("#target-sets").fill("1")
        await page.locator("#target-side").select_option("separate")
        await page.locator("#target-load").fill("5")
        await page.get_by_role("button", name="Add to Workout").click()
        await start_workout(page.get_by_role("button", name="Start"))
        left = page.locator("[data-set-url]").filter(has_text="Left")
        duration = left.get_by_label("Seconds", exact=True)
        await duration.fill("28")
        await page.get_by_role("button", name="Log set 1").click()
        await expect(page.locator("#last-result")).to_contain_text("Left saved")
        await page.reload()
        await expect(page.locator("#last-result")).to_contain_text("Left saved")
        await page.get_by_role("button", name="Go to set 1 Left, completed").click()
        await expect(left.get_by_text("Partial")).to_be_visible()
        await page.get_by_role("button", name="Edit set 1").click()
        await duration.fill("32")
        await page.get_by_role("button", name="Save set 1").click()
        await expect(page.get_by_role("button", name="Edit set 1")).to_be_visible()
        await page.reload()
        await expect(duration).to_have_value("32")
        await expect(page.locator("#saved-bar")).to_be_hidden()
        await confirm_finish(page)
        totals = page.get_by_role("group", name="Strength totals")
        await expect(totals.get_by_text("32 seconds", exact=True)).to_be_visible()
        await expect(page.get_by_text("Right · Partial · Missing")).to_be_visible()
        assert await page.evaluate(
            "document.documentElement.scrollWidth <= window.innerWidth"
        )


@pytest.mark.parametrize("width", [390, 1280])
async def test_supplementary_workout_settings(browser, browser_app, width):
    name = f"Schedule {width}"
    async with private_workout(
        browser, browser_app, name, width=width, positions=BENCH_PRESS
    ) as (page, _):
        await make_supplementary(page)
        settings = page.get_by_role("region", name="Workout settings")
        start = page.get_by_role("button", name="Start workout")
        await page.evaluate("document.fonts.ready")
        await expect(start).to_be_in_viewport(ratio=1)
        assert (await start.bounding_box())["y"] < (await settings.bounding_box())["y"]
        editor = await page.locator("#exercise-editor").bounding_box()
        for action in ("Remove from Program", "Archive Workout"):
            box = await page.get_by_role("button", name=action).bounding_box()
            assert box["y"] >= editor["y"] + editor["height"]

        private = settings.locator("summary").filter(has_text="My schedule")
        public = settings.locator("summary").filter(has_text="Suggested schedule")
        await expect(private).to_contain_text("Manual only")
        await private.click()
        reminder = page.get_by_role("dialog", name="Workout reminder")
        await expect(reminder).to_be_in_viewport(ratio=1)
        await expect(reminder.get_by_role("button", name="Close")).to_be_focused()
        mode = reminder.get_by_label("Reminder cadence")
        interval = reminder.get_by_label("Interval size")
        scope = reminder.get_by_label("Count Regular finishes from")
        first = reminder.get_by_label("First due date")
        await expect(interval).to_be_hidden()
        await expect(first).to_be_hidden()
        await expect(scope).to_be_hidden()
        await reminder.get_by_label("Preferred placement").select_option("before")
        await mode.select_option("count")
        await interval.fill("4")
        await first.fill("2033-01-15")
        await scope.select_option("same")
        await expect(reminder.get_by_role("checkbox")).to_have_count(0)
        await scope.select_option("selected")
        await reminder.get_by_role("checkbox", name=name).check()
        await reminder.get_by_role("button", name="Save schedule").click()
        await expect(private).to_contain_text(
            "Every 4 regular workouts across selected Programs"
        )
        await expect(public).to_contain_text("Manual only")

        await public.click()
        await settings.get_by_label("Frequency").select_option("weekdays")
        await expect(settings.get_by_label("Every")).to_be_hidden()
        await settings.get_by_role("button", name="Save suggested schedule").click()
        monday = settings.get_by_role("checkbox", name="Monday")
        await expect(monday).to_be_focused()
        await monday.press("Space")
        await settings.get_by_role("checkbox", name="Friday").check()
        assert await page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        await settings.get_by_role("button", name="Save suggested schedule").click()
        await expect(public).to_contain_text("Monday, Friday")
        await private.click()
        await expect(first).to_have_value("2033-01-15")
        await expect(scope).to_have_value("selected")
        await expect(reminder.get_by_role("checkbox", name=name)).to_be_checked()
        await expect(reminder.get_by_label("Preferred placement")).to_have_value(
            "before"
        )
        await interval.fill("0")
        await mode.select_option("weekdays")
        await expect(interval).to_be_disabled()
        await expect(scope).to_be_hidden()
        await reminder.get_by_role("checkbox", name="Wednesday").check()
        await reminder.get_by_role("button", name="Save schedule").click()
        await expect(private).to_contain_text("Wednesday")
        await expect(public).to_contain_text("Monday, Friday")
        await private.click()
        reset = reminder.get_by_role("button", name="Reset schedule")
        await reset.click()
        confirmation = page.get_by_role("dialog", name="Reset reminder?")
        await expect(confirmation).to_contain_text("Your saved cadence stays the same")
        await expect(confirmation).to_contain_text(
            "first due date, counts, snoozes and preferred placement"
        )
        await confirmation.get_by_role("button", name="Cancel").click()
        await expect(reset).to_be_focused()
        await expect(first).to_have_value("2033-01-15")
        await reset.click()
        await confirmation.get_by_role("button", name="Reset reminder").click()
        await expect(private).to_have_text("My schedule Wednesday")
        await private.click()
        await expect(first).to_have_value("")
        await expect(reminder.get_by_label("Preferred placement")).to_have_value(
            "either"
        )
        await page.keyboard.press("Escape")
        await expect(private).to_be_focused()
        await page.get_by_role("link", name="Add Exercise", exact=True).click()
        await expect(page.get_by_placeholder("Search exercises...")).to_be_in_viewport()


@pytest.mark.parametrize("width", [390, 1280])
async def test_manage_supplementary_reminder(browser, browser_app, width):
    base = browser_app["base_url"]
    async with private_workout(
        browser,
        browser_app,
        f"Optional presses {width}",
        width=width,
        positions=BENCH_PRESS,
    ) as (page, _):
        await make_supplementary(page)
        await page.get_by_text("My schedule", exact=True).click(timeout=3000)
        await page.get_by_label("Reminder cadence").select_option("days")
        await page.get_by_label("Interval size").fill("3")
        await page.get_by_role("button", name="Save schedule").click()
        workout_url = page.url
        await page.goto(base)
        reminders = page.get_by_role("region", name="Supplementary reminders")
        options = reminders.get_by_label("Reminder options")
        await options.press("Enter")
        dialog = page.get_by_role("dialog", name="Press squat and move")
        await expect(dialog).to_contain_text("Every 3 days")
        await expect(dialog.locator(".choice-entry > span > svg")).to_have_count(4)
        await expect(dialog.get_by_text("Keep the repeat rule")).to_be_visible()
        await expect(dialog.get_by_label("Defer to a date")).to_be_visible()
        await page.keyboard.press("Escape")
        await expect(options).to_be_focused()
        await options.click()
        await dialog.get_by_role("link", name="Edit reminder").click()
        await expect(page).to_have_url(workout_url + "#workout-reminder")
        sheet = page.get_by_role("dialog", name="Workout reminder")
        await expect(sheet.get_by_label("Interval size")).to_have_value("3")
        await sheet.get_by_role("button", name="Close").click()
        await page.goto(base)
        await options.click()
        await dialog.get_by_role("button", name="Remind me tomorrow").click()
        await expect(reminders.get_by_text("Upcoming (1)")).to_be_visible()
        await expect(reminders.get_by_text("Disable")).to_be_hidden()
        await reminders.get_by_text("Upcoming (1)").click()
        await options.click()
        await expect(dialog.get_by_role("button", name="Skip once")).to_have_count(0)
        await dialog.get_by_role("button", name="Disable").click()
        await expect(reminders).to_have_count(0)


async def test_choose_official_and_legacy_contribution_by_attribution(
    browser, browser_app
):
    async with private_workout(browser, browser_app, "Attribution") as (page, _):
        workout = page.url
        name = "Wall Press Hold"
        engine = create_engine(browser_app["database_url"])
        with Session(engine) as db:
            owner = db.query(User).filter_by(email="playwright@example.test").one()
            official = db.query(Exercise).filter_by(name=name).one()
            official.official_key = name
            shared = Exercise(
                name=name,
                created_by=owner.id,
                category=official.category,
                equipment=Equipment.DUMBBELL,
            )
            draft = Exercise(
                name=name,
                created_by=owner.id,
                is_shared=False,
                description="Unreleased draft",
            )
            db.add_all([shared, draft])
            db.commit()
            ids = {"Official": official.id, "Community": shared.id}
            private_id = draft.id
        engine.dispose()

        await page.goto(
            browser_app["base_url"] + "/discover/exercises?search=Wall+Press+Hold"
        )
        cards = page.get_by_role("link", name=re.compile(name))
        await expect(cards).to_have_count(2)
        for label, identity in ids.items():
            card = cards.filter(has_text=label)
            await expect(card).to_have_attribute(
                "href", re.compile(f"/discover/exercises/{identity}")
            )
            await expect(card.get_by_role("heading")).to_have_text(name)
            await card.click()
            preview = page.get_by_role("dialog", name=name)
            await expect(preview.get_by_text(label, exact=True)).to_be_visible()
            await expect(page).to_have_url(
                re.compile(f"/discover/exercises/{identity}")
            )
            await preview.get_by_role("button", name="Close").click()
            await expect(card).to_be_focused()
        await expect(page.locator("body")).not_to_contain_text("Unreleased draft")
        assert (
            await page.goto(browser_app["base_url"] + "/exercises/" + private_id)
        ).status == 404

        await page.goto(workout)
        for label, identity in ids.items():
            await page.locator("#exercise-search").fill(name)
            match = page.locator("#exercise-results button").filter(has_text=label)
            equipment = "bodyweight" if label == "Official" else "dumbbell"
            await expect(match.get_by_text(equipment, exact=True)).to_be_visible()
            await match.press("Enter")
            await page.locator("#target-sets").fill("1")
            await page.locator(
                "#target-seconds" if label == "Official" else "#target-reps"
            ).fill("10")
            await page.get_by_role("button", name="Add to Workout").click()
            await expect(
                page.locator(f'a[href="/discover/exercises/{identity}"]')
            ).to_be_visible()


@pytest.mark.parametrize("width", [390, 1280])
async def test_private_editor_keeps_parent_targets(browser, browser_app, width):
    async with private_workout(
        browser, browser_app, f"Parent {width}", width=width
    ) as (page, _):
        await page.locator("#exercise-search").fill("Walking")
        await (
            page.locator("#exercise-results")
            .get_by_text("Outdoor Walking", exact=True)
            .click()
        )
        await page.locator("#target-duration").fill("12:00")
        await page.locator("#target-notes").fill("Steady")
        opener = page.get_by_role("button", name="New private Exercise")
        await opener.click()
        editor = page.frame_locator('iframe[title="New private Exercise"]')
        await expect(editor.get_by_label("Exercise Name")).to_be_focused()
        await editor.get_by_label("Exercise Name").press("Escape")
        await expect(opener).to_be_focused()
        await opener.click()
        await expect(editor.get_by_label("Exercise Name")).to_be_focused()
        await editor.get_by_label("Exercise Name").fill("Discard this")
        await editor.get_by_role("button", name="Cancel", exact=True).click()
        await expect(opener).to_be_focused()
        await expect(page.locator("#selected-exercise-name")).to_have_text(
            "Outdoor Walking"
        )
        await expect(page.locator("#target-duration")).to_have_value("12:00")
        await create_private_walk(page, "Indoor walk")
        await expect(page.locator("#selected-exercise-name")).to_have_text(
            "Indoor walk"
        )
        await expect(page.locator("#target-duration")).to_have_value("12:00")
        await expect(page.locator("#target-notes")).to_have_value("Steady")
        await page.get_by_role("button", name="Add to Workout").click()
        await expect_prescription(page, "Indoor walk")
        workout = page.url
        await page.goto(browser_app["base_url"] + "/exercises")
        await expect(page.get_by_text("Discard this")).to_have_count(0)
        await page.get_by_role("link", name="Indoor walk").click()
        await page.reload()
        await expect(
            page.get_by_role("button", name="Archive Exercise")
        ).to_be_visible()
        await page.get_by_role("button", name="Archive Exercise").click()
        await (
            page.get_by_role("dialog", name="Archive exercise?")
            .get_by_role("button", name="Archive", exact=True)
            .click()
        )
        restore = page.get_by_role("button", name="Restore Exercise")
        await expect(restore).to_be_visible()
        archived = page.url
        await page.goto(workout)
        await expect_prescription(page, "Indoor walk")
        await page.goto(archived)
        await restore.click()
        await expect(
            page.get_by_role("button", name="Archive Exercise")
        ).to_be_visible()


async def test_decide_later_follows_current_order(browser, browser_app):
    base = browser_app["base_url"]
    program, workout, cookie = prepare_workout(
        browser_app["database_url"],
        "Deferred choices",
        personal=True,
        positions=(
            {"Barbell Bench Press": {}, "Dumbbell Bench Press": {}},
            {"Goblet Squat": {}, "Barbell Bench Press": {}},
            {"Dumbbell Bench Press": {}, "Goblet Squat": {}},
            {"Goblet Squat": {"sets": 1}},
        ),
    )
    page = await browser.new_page(viewport={"width": 390, "height": 844})
    page.set_default_timeout(4000)
    await page.context.add_cookies([{"name": "session", "value": cookie, "url": base}])
    await page.goto(f"{base}/programs/{program}/workouts/{workout}")
    await start_workout(page.get_by_role("button", name="Start"))
    cards = page.locator("[data-exercise-card]")
    a, b, c, squat = [
        page.locator("#" + await card.get_attribute("id")) for card in await cards.all()
    ]
    await jump_to(squat)
    await squat.get_by_label("kg").fill("15")
    later = page.get_by_role("button", name="Decide later")
    for second, third in ((b, c), (c, b)):
        await jump_to(a)
        for card in (second, third, squat):
            await later.click()
            await expect(card).to_be_visible()
        await expect(squat.get_by_label("kg")).to_have_value("15")
        up_next = page.get_by_role("button", name="Up next Choose an exercise")
        await expect(up_next.locator(":scope > svg")).to_have_count(2)
        await up_next.click()
        await expect(a).to_be_visible()
        if second == b:
            await page.get_by_role("button", name="Order", exact=True).click()
            await page.locator("#reorder").click()
            await (
                page.locator("#session-order li")
                .nth(1)
                .locator("[data-move=down]")
                .click()
            )
            await page.locator("#reorder").click()
    await jump_to(a)
    await expect(a.get_by_role("button", name="Barbell Bench Press")).to_be_visible()
