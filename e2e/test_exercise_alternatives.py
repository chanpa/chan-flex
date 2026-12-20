import asyncio
import base64
import json
import re
from contextlib import asynccontextmanager

import pytest
from itsdangerous import TimestampSigner
from playwright.async_api import expect
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db.models import Exercise, Program, User, Workout
from app.db.models.exercise import ExerciseMuscle
from app.exercise_catalog import DEFAULT_EXERCISES

pytestmark = pytest.mark.asyncio(loop_scope="session")


def prepare_workout(database_url, name, *, personal=False):
    engine = create_engine(database_url)
    with Session(engine) as db:
        author = db.query(User).filter_by(email="playwright@example.test").one()
        follower = User(
            google_id=name,
            email=f"follower-{name.replace(' ', '-')}@example.test",
            email_verified=True,
            name="Follower",
        )
        db.add(follower)
        db.flush()
        program = Program(user_id=follower.id if personal else author.id, name=name)
        workout = Workout(program=program, name="Press squat and move", day_number=1)
        db.add(workout)
        existing = {row.name for row in db.query(Exercise)}
        for definition in DEFAULT_EXERCISES:
            if definition["name"] not in existing:
                db.add(
                    Exercise(
                        muscles=[
                            ExerciseMuscle(**muscle) for muscle in definition["muscles"]
                        ],
                        **{
                            key: definition.get(key)
                            for key in (
                                "name",
                                "equipment",
                                "instructions",
                                "activity_type",
                                "exercise_type",
                                "strength_unit",
                                "category",
                            )
                            if key in definition
                        },
                    )
                )
        db.commit()
        cookie = (
            TimestampSigner("playwright-test-secret")
            .sign(base64.b64encode(json.dumps({"user_id": follower.id}).encode()))
            .decode()
        )
        ids = program.id, workout.id
    engine.dispose()
    return *ids, cookie


async def prescribe(page, name, *, alternative=False, sets=1, reps=5, duration=None):
    if alternative:
        await page.get_by_role("link", name="Add alternative").last.click()
    await page.locator("#exercise-search").fill(name)
    await page.locator("#exercise-results").get_by_text(name, exact=True).click()
    if duration:
        await page.locator("#target-duration").fill(duration)
    else:
        await page.locator("#target-sets").fill(str(sets))
        await page.locator("#target-reps").fill(str(reps))
    await page.get_by_role("button", name="Add to Workout").click()
    await expect(
        page.get_by_role("button", name=f"Remove {name}", exact=True)
    ).to_be_visible()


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
    await press.get_by_text("Instructions", exact=True).click()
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
    await expect(positions.last.get_by_text("or", exact=True)).to_have_count(2)
    anatomy = await page.locator(".workout-muscle-map").bounding_box()
    start = await page.get_by_role("button", name="Start").bounding_box()
    first = await positions.first.bounding_box()
    assert anatomy["y"] + anatomy["height"] <= start["y"]
    assert start["y"] + start["height"] <= first["y"]
    assert await page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    workout = page.url
    await expect(page.get_by_role("link", name="View Workout Progress")).to_be_visible()
    await page.get_by_role("button", name="Start").click()
    pending = page.locator("[data-pending-choice]")
    await expect(pending).to_have_count(2)
    assert await page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    cards = page.locator("[data-exercise-card]")
    squat = cards.filter(has_text="Goblet Squat")
    notes = squat.get_by_label("Notes / RPE for set 1")
    await notes.fill("Warm up")
    await squat.get_by_label("kg").fill("15")
    await pending.get_by_role("button", name="Dumbbell Bench Press").press("Enter")
    await expect(cards.first.locator("[data-set-url]")).to_have_count(2)
    await expect(cards.first.get_by_label("kg").first).to_be_focused()
    await expect(notes).to_have_value("Warm up")
    await expect(squat.get_by_label("kg")).to_have_value("15")
    session = page.url
    await page.goto(workout)
    await page.get_by_role("button", name="Remove Cycling").click()
    await expect(page.get_by_role("button", name="Remove Cycling")).to_have_count(0)
    await prescribe(page, "Cycling", alternative=True, duration="00:15:00")
    await page.get_by_role("button", name="Start").click()
    await expect(page).to_have_url(session)
    await expect(cards.first).to_contain_text("Dumbbell Bench Press")
    await expect(pending).to_have_count(1)

    async def focus_squat_during_choice(route):
        await notes.focus()
        await route.continue_()

    await page.route("**/choose", focus_squat_during_choice, times=1)
    await pending.get_by_role("button", name="Cycling").click()
    await expect(pending).to_have_count(0)
    await expect(notes).to_be_focused()
    await expect(cards.last).to_contain_text("20:00")
    await expect(cards.last).to_contain_text("Cycling")
    await expect(cards.last.get_by_role("button", name="Start timer")).to_be_visible()
    await cards.last.get_by_role("button", name="Start timer").click()
    pause = cards.last.get_by_role("button", name="Pause timer")
    await expect(pause).to_be_visible()
    walk = cards.last.get_by_role("button", name="Outdoor Walking")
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
        await expect(page.get_by_label("Duration")).not_to_be_editable()
        await expect(pause).to_be_disabled(timeout=1000)
    finally:
        release.set()
    await expect(page.get_by_label("Duration")).to_be_editable()
    await expect(pause).to_be_enabled()
    await walk.click()
    await cards.last.get_by_role("button", name="Cycling").click()
    await expect(cards.last.get_by_role("button", name="Start timer")).to_be_visible()
    first_set = cards.first.locator("[data-set-url]").first
    weight = "25" if width == 390 else "30"
    await first_set.get_by_label("kg").fill(weight)
    await first_set.get_by_label("reps", exact=True).fill("8")
    await first_set.get_by_role("button", name="Complete set 1").click()
    await expect(first_set).to_have_attribute("data-completed", "")
    await expect(cards.first.locator("[data-switch-choice]")).to_have_count(0)
    await page.get_by_label("Duration").fill("00:20:00")
    await page.get_by_role("button", name="Complete cardio").click()
    await expect(page.get_by_role("button", name="Edit result")).to_be_visible()
    await page.get_by_role("button", name="Finish Workout").last.click()
    totals = page.get_by_role("group", name="Cardio totals")
    await expect(totals).to_contain_text("20:00")
    await expect(page.get_by_text(f"{weight}.0 kg", exact=True)).to_be_visible()
    await expect(page.get_by_text("Outdoor Walking", exact=True)).to_have_count(0)
    await page.goto(workout)
    await page.get_by_role("button", name="Start").click()
    await expect(pending).to_have_count(1)
    await expect(cards.first.locator("[data-set-url]")).to_have_count(2)
    weight_input = cards.first.get_by_label("kg").first
    await expect(weight_input).to_have_attribute("data-suggestion", re.compile(weight))
    await weight_input.fill("37")
    switch = cards.first.get_by_role("button", name="Barbell Bench Press")
    await cancel_switch(switch)
    await expect(weight_input).to_have_value("37")
    await switch.click()
    await expect(cards.first.locator("[data-set-url]")).to_have_count(1)
    await expect(weight_input).not_to_have_attribute(
        "data-suggestion", re.compile(weight)
    )
    await pending.get_by_role("button", name="Outdoor Walking").click()
    await expect(pending).to_have_count(0)
    await expect(cards.first).to_contain_text("Barbell Bench Press")
    await expect(cards.last).to_contain_text("Outdoor Walking")
    await page.get_by_label("Duration").fill("00:10:00")
    await page.get_by_role("button", name="Complete cardio").click()
    await expect(page.get_by_role("button", name="Edit result")).to_be_visible()
    await page.get_by_role("button", name="Finish Workout").last.click()
    await expect(totals).to_contain_text("10:00")
    await page.goto(session)
    await expect(totals).to_contain_text("20:00")
    await expect(page.get_by_text("Cycling", exact=True).first).to_be_visible()
    await page.get_by_role(
        "link", name="Open personal Progress for this Exercise"
    ).first.click()
    await expect(page.locator("body")).to_contain_text("Dumbbell Bench Press")
    await expect(page.locator("body")).to_contain_text(f"Best weight{weight}.0 kg")


PRESS, CHOICE = "Barbell Bench Press", "Dumbbell Bench Press"
SQUAT, ROW, DONE = "Goblet Squat", "Barbell Row", "Deadlift"


@asynccontextmanager
async def session_to_reorder(browser, browser_app, name, *, row_sets=1):
    base = browser_app["base_url"]
    program, workout, cookie = prepare_workout(
        browser_app["database_url"], name, personal=True
    )
    plan = f"{base}/programs/{program}/workouts/{workout}"
    context = await browser.new_context(viewport={"width": 1280, "height": 1800})
    page = await context.new_page()
    page.set_default_timeout(5000)
    await page.context.add_cookies([{"name": "session", "value": cookie, "url": base}])
    await page.goto(plan)
    await prescribe(page, PRESS)
    await prescribe(page, CHOICE, alternative=True, reps=8)
    for exercise in (SQUAT, ROW, DONE):
        await prescribe(page, exercise, sets=row_sets if exercise == ROW else 1)
    await page.get_by_role("button", name="Start").click()
    cards = page.locator("[data-exercise-card]")
    await cards.last.get_by_role("button", name="Complete set 1").click()
    await expect(cards.last).to_have_attribute("data-completed", "")
    orders = asyncio.Queue()
    await page.route("**/order", orders.put_nowait)
    yield page, cards, orders, plan


async def drag_first_past_third(cards, *, drop=True):
    await expect(cards.first).to_have_css("transform", "none")
    target = await cards.nth(2).bounding_box()
    await cards.first.get_by_title("Drag to reorder").hover()
    mouse = cards.page.mouse
    await mouse.down()
    await mouse.move(
        target["x"] + target["width"] / 2, target["y"] + target["height"] - 4
    )
    if drop:
        await mouse.up()


async def resolve_order(page, route, status):
    async with page.expect_response("**/order") as response:
        if status in (200, 422):
            await route.continue_()
        else:
            await route.fulfill(status=status)
    assert (await response.value).status == status


@pytest.mark.parametrize(
    "choice_timing,second_status",
    [("after second drag", 200), (None, 409), ("before second drag", 409)],
)
async def test_active_session_saves_rapid_moves_in_order(
    browser, browser_app, choice_timing, second_status
):
    name = f"Rapid moves {choice_timing} {second_status}"
    async with session_to_reorder(browser, browser_app, name) as (
        page,
        cards,
        orders,
        plan,
    ):
        notes = cards.filter(has_text=SQUAT).get_by_label("Notes / RPE for set 1")
        await notes.fill("Warm up")
        await drag_first_past_third(cards)
        first = await asyncio.wait_for(orders.get(), 5)
        response = await first.fetch()
        assert response.status == 200
        await expect(cards).to_contain_text([SQUAT, ROW, PRESS, DONE])

        async def accept_first():
            async with page.expect_response("**/order"):
                await first.fulfill(response=response)

        async def choose_press():
            await page.get_by_role("button", name=CHOICE).click()
            await expect(cards.get_by_role("link", name=CHOICE)).to_have_count(1)

        if choice_timing == "before second drag":
            await choose_press()
            await accept_first()
        await drag_first_past_third(cards)
        await expect(cards).to_contain_text([ROW, CHOICE, SQUAT, DONE])
        if choice_timing != "before second drag":
            if choice_timing == "after second drag":
                await choose_press()
            assert orders.empty()
            await accept_first()

        second = await asyncio.wait_for(orders.get(), 5)
        await notes.focus()
        await resolve_order(page, second, second_status)
        if second_status == 200:
            final = [ROW, CHOICE, SQUAT, DONE]
        else:
            await expect(page.locator("#exercise-order-status")).to_contain_text(
                "restored"
            )
            final = [SQUAT, ROW, CHOICE, DONE]

        await expect(notes).to_have_value("Warm up")
        await expect(notes).to_be_focused()
        fresh = await page.context.new_page()
        await fresh.goto(page.url)
        for view in (page, fresh):
            saved = view.locator("[data-exercise-card]")
            await expect(saved).to_have_count(4)
            await expect(saved).to_contain_text(final)
            await expect(saved.last).to_have_attribute("data-completed", "")
            await expect(saved.last.get_by_title("Drag to reorder")).to_have_count(0)
            if choice_timing is not None:
                await expect(saved.get_by_role("link", name=CHOICE)).to_have_count(1)
                await expect(saved.locator("[data-pending-choice]")).to_have_count(0)
            else:
                await expect(saved.get_by_role("button", name=PRESS)).to_have_count(1)
                await expect(saved.get_by_role("button", name=CHOICE)).to_have_count(1)
        await page.reload()
        await expect(cards).to_contain_text(final)
        await fresh.goto(plan)
        await expect(fresh.locator("[data-workout-exercise-id]")).to_contain_text(
            [PRESS, CHOICE, SQUAT, ROW, DONE]
        )


@pytest.mark.parametrize("final_status", [200, 409])
async def test_rejection_during_drag_keeps_preview_until_drop(
    browser, browser_app, final_status
):
    name = f"Rejection during drag {final_status}"
    async with session_to_reorder(browser, browser_app, name) as (
        page,
        cards,
        orders,
        _,
    ):
        await drag_first_past_third(cards)
        first = await asyncio.wait_for(orders.get(), 5)
        await resolve_order(page, first, 200)
        confirmed = [SQUAT, ROW, PRESS, DONE]
        await expect(cards).to_contain_text(confirmed)

        await drag_first_past_third(cards)
        second = await asyncio.wait_for(orders.get(), 5)
        await expect(cards).to_contain_text([ROW, PRESS, SQUAT, DONE])

        await drag_first_past_third(cards, drop=False)
        preview = [PRESS, SQUAT, ROW, DONE]
        await expect(cards).to_contain_text(preview)
        await resolve_order(page, second, 409)
        await expect(cards.first).to_have_css("transform", "none")
        await expect(cards).to_contain_text(preview)
        await page.mouse.up()

        latest = await asyncio.wait_for(orders.get(), 5)
        await expect(cards).to_contain_text(preview)
        await resolve_order(page, latest, final_status)
        if final_status == 200:
            final = preview
        else:
            await expect(page.locator("#exercise-order-status")).to_contain_text(
                "restored"
            )
            final = confirmed
        await expect(cards).to_contain_text(final)
        await page.reload()
        await expect(cards).to_contain_text(final)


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
    await edit.click()
    await expect_swimming()
    await expect(distance).to_have_value("500.5")
    await expect(notes).to_have_value("Easy laps")
    await expect(sets).to_have_value("")


@pytest.mark.parametrize("stale", [False, True])
async def test_choice_and_completion_while_drag_and_first_set_replies_wait(
    browser, browser_app, stale
):
    async with session_to_reorder(
        browser, browser_app, f"Late replies {stale}", row_sets=2
    ) as (
        page,
        cards,
        orders,
        plan,
    ):
        notes = cards.filter(has_text=SQUAT).get_by_label("Notes / RPE for set 1")
        await notes.fill("Warm up")
        await drag_first_past_third(cards)
        drag = await asyncio.wait_for(orders.get(), 5)
        if not stale:
            accepted = await drag.fetch()
            assert accepted.status == 200
        await page.get_by_role("button", name=CHOICE).click()
        await expect(cards.get_by_role("link", name=CHOICE)).to_have_count(1)
        row = cards.filter(has_text=ROW)
        logs = asyncio.Queue()
        await page.route("**/sets/*/log", logs.put_nowait, times=1)
        await row.get_by_role("button", name="Complete set 1").click()
        first = await asyncio.wait_for(logs.get(), 5)
        saved = await first.fetch()
        assert saved.status == 200
        await row.get_by_role("button", name="Complete set 2").click()
        await expect(row.get_by_role("button", name="Edit set 2")).to_be_visible()
        await expect(cards).to_contain_text([SQUAT, CHOICE, DONE, ROW])
        await expect(row.get_by_title("Drag to reorder")).to_have_count(0)
        await notes.focus()
        if stale:
            await resolve_order(page, drag, 422)
        else:
            async with page.expect_response("**/order"):
                await drag.fulfill(response=accepted)
        await first.fulfill(response=saved)
        await expect(row.get_by_role("button", name="Edit set 1")).to_be_visible()
        final = [CHOICE, SQUAT, DONE, ROW] if stale else [SQUAT, CHOICE, DONE, ROW]
        await expect(cards).to_have_count(4)
        await expect(cards).to_contain_text(final)
        await expect(notes).to_be_focused()
        await expect(notes).to_have_value("Warm up")
        await expect(cards.locator("[data-pending-choice]")).to_have_count(0)
        await page.reload()
        await expect(cards).to_have_count(4)
        await expect(cards).to_contain_text(final)
        await page.goto(plan)
        await expect(page.locator("[data-workout-exercise-id]")).to_contain_text(
            [PRESS, CHOICE, SQUAT, ROW, DONE]
        )


@asynccontextmanager
async def cardio_session(browser, browser_app, name):
    base = browser_app["base_url"]
    program, workout, cookie = prepare_workout(
        browser_app["database_url"], name, personal=True
    )
    context = await browser.new_context()
    page = await context.new_page()
    page.set_default_timeout(5000)
    page.on("dialog", lambda dialog: dialog.accept())
    await page.context.add_cookies([{"name": "session", "value": cookie, "url": base}])
    await page.goto(f"{base}/programs/{program}/workouts/{workout}")
    await prescribe(page, "Outdoor Walking", duration="00:10:00")
    await prescribe(page, "Cycling", alternative=True, duration="00:20:00")
    await prescribe(page, "Treadmill Walking", duration="00:10:00")
    await page.get_by_role("button", name="Start").click()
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
        await second.get_by_role("button", name="Start timer").click()
        route = await asyncio.wait_for(requests.get(), 5)
        response = await route.fetch()
        assert response.status == 200
        await first.get_by_role("button", name="Outdoor Walking").click()
        await first.get_by_role("button", name="Cycling").click()
        duration = first.get_by_label("Duration")
        await duration.fill("00:05:15")
        await route.fulfill(response=response)
        await expect(second.get_by_role("button", name="Pause timer")).to_be_visible()
        await expect(duration).to_have_value("00:05:15")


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
        await other.get_by_role("button", name="Outdoor Walking").click()
        await other.get_by_role("button", name="Cycling").click()
        await expect(other.get_by_role("button", name="Start timer")).to_have_count(2)
        unrelated = other.locator("[data-exercise-card]").last
        await unrelated.get_by_role("button", name="Start timer").click()
        await unrelated.get_by_role("button", name="Stop timer").click()
        await expect(
            unrelated.get_by_role("button", name="Start timer")
        ).to_be_visible()
        duration = second.get_by_label("Duration")
        await duration.fill("00:05:15")
        await first.get_by_role("button", name="Pause timer").click()
        await expect(first.get_by_role("button", name="Start timer")).to_be_visible()
        await expect(first).to_contain_text("The selection changed")
        await expect(first).to_contain_text("Ready · 0:00")
        await expect(second).to_contain_text("Stopped ·")
        await expect(duration).to_have_value("00:05:15")

        await (
            other.locator("[data-exercise-card]")
            .first.get_by_role("button", name="Start timer")
            .click()
        )
        await expect(other.get_by_role("button", name="Pause timer")).to_be_visible()
        await page.get_by_role("button", name="Finish Workout").last.click()
        dialog = page.get_by_role("dialog", name="Finish with a running timer?")
        await expect(dialog).to_contain_text("Cycling")
        await dialog.get_by_role("button", name="Discard timer and finish").click()
        await expect(page.get_by_text("Skipped", exact=True).first).to_be_visible()


async def test_finish_refresh_after_another_tab_times_a_different_option(
    browser, browser_app
):
    async with cardio_session(browser, browser_app, "Changed timer") as (
        page,
        _,
        second,
    ):
        duration = second.get_by_label("Duration")
        await duration.fill("00:05:15")
        other = await page.context.new_page()
        other.on("dialog", lambda dialog: dialog.accept())
        await other.goto(page.url)
        await other.get_by_role("button", name="Outdoor Walking").click()
        await expect(other.get_by_role("button", name="Start timer")).to_have_count(2)
        await other.get_by_role("button", name="Start timer").first.click()
        await expect(other.get_by_role("button", name="Pause timer")).to_be_visible()

        finish = page.get_by_role("button", name="Finish Workout").last
        dialog = page.get_by_role("dialog", name="Finish with a running timer?")
        discard = dialog.get_by_role("button", name="Discard timer and finish")
        await finish.click()
        await expect(dialog).to_contain_text("Cycling")
        await discard.click()
        refresh = page.get_by_role("button", name="Refresh session")
        await expect(refresh).to_be_visible()
        await expect(
            page.get_by_text("Refreshing discards unsaved entries.", exact=False)
        ).to_be_visible()
        await expect(duration).to_have_value("00:05:15")

        await refresh.click()
        await expect(page.get_by_role("button", name="Pause timer")).to_be_visible()
        await finish.click()
        await expect(dialog).to_contain_text("Outdoor Walking")
        await discard.click()
        await expect(page.get_by_text("Skipped", exact=True).first).to_be_visible()


@asynccontextmanager
async def private_workout(browser, browser_app, name):
    base = browser_app["base_url"]
    program, workout, cookie = prepare_workout(
        browser_app["database_url"], name, personal=True
    )
    page = await browser.new_page(viewport={"width": 390, "height": 844})
    page.set_default_timeout(4000)
    await page.context.add_cookies(
        [
            {
                "name": "session",
                "value": cookie,
                "url": base,
            }
        ]
    )
    await page.goto(f"{base}/programs/{program}/workouts/{workout}")
    page.on("dialog", lambda dialog: dialog.accept())
    yield page, program


async def create_private_walk(page, name):
    await page.get_by_role("button", name="New private Exercise").click()
    await page.get_by_label("Exercise Type").select_option("cardio")
    await page.get_by_label("Activity Type").select_option("walking")
    await page.get_by_label("Exercise Name").fill(name)
    await page.get_by_role("button", name="Create Exercise").click()


async def test_inline_private_alternative(browser, browser_app):
    base = browser_app["base_url"]
    async with private_workout(browser, browser_app, "Private option") as (
        page,
        program,
    ):
        await prescribe(page, "Barbell Bench Press")
        await page.get_by_role("link", name="Add alternative").last.click()
        await create_private_walk(page, "Quiet walking")
        await expect(page.get_by_text("Private", exact=True)).to_be_visible()
        await expect(page.locator("#selected-exercise-name")).to_have_text(
            "Quiet walking"
        )
        await page.locator("#target-duration").fill("10:00")
        await page.get_by_role("button", name="Add to Workout").click()
        await expect(
            page.get_by_role("button", name="Remove Quiet walking")
        ).to_be_visible()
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
        await expect(
            page.get_by_role("button", name="Remove Outdoor Walking", exact=True)
        ).to_be_visible()
        assert (await page.goto(f"{base}/programs/{program}/publish")).status == 200
        await expect(page.get_by_text("Quiet walking")).to_have_count(0)


async def test_switch_between_same_name_walks(browser, browser_app):
    name = "Outdoor Walking"
    async with private_workout(browser, browser_app, "Walk options") as (page, _):
        await prescribe(page, name, duration="10:00")
        await page.get_by_role("link", name="Add alternative").last.click()
        await create_private_walk(page, name)
        await page.locator("#target-duration").fill("10:00")
        await page.get_by_role("button", name="Add to Workout").click()
        walks = page.get_by_role("link", name=name, exact=True)
        await expect(walks).to_have_count(2)
        shared_url = await walks.first.get_attribute("href")
        private_url = await walks.last.get_attribute("href")
        assert shared_url != private_url

        await page.get_by_role("button", name="Start").click()
        shared = page.get_by_role("button", name=name, exact=True)
        private = page.get_by_role("button", name="Outdoor Walking Private", exact=True)
        await expect(shared).to_be_visible()
        await expect(private).to_be_visible()
        await shared.click()
        await expect(walks).to_have_attribute("href", shared_url)
        await private.click()
        await expect(walks).to_have_attribute("href", private_url)
        await page.reload()
        await expect(walks).to_have_attribute("href", private_url)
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
        await page.get_by_role("button", name="Start").click()
        cards = page.locator("[data-exercise-card]")
        await expect(cards.last.get_by_text("Private", exact=True)).to_be_visible()
        for count, duration in enumerate(["00:10:00", "00:20:00"], 1):
            card = cards.first
            await card.get_by_label("Duration").fill(duration)
            await card.get_by_role("button", name="Complete cardio").click()
            await expect(page.get_by_role("button", name="Edit result")).to_have_count(
                count
            )
        await page.get_by_role("button", name="Finish Workout").last.click()
        await expect(page.get_by_role("group", name="Cardio totals")).to_be_visible()

        await expect(marker).to_be_visible()
        await page.goto(f"{browser_app['base_url']}/progress/exercises?range=all")
        await page.get_by_role("searchbox", name="Search Exercises by name").fill(name)
        await page.get_by_role("button", name="Search Progress").click()
        await expect(page.get_by_role("link", name=name, exact=True)).to_be_visible()
        await page.get_by_role("link", name="Outdoor Walking Private").click()
        await expect(page.get_by_role("heading", name=name)).to_be_visible()
        await expect(page.get_by_text("Private", exact=True)).to_be_visible()


async def test_reuse_workout_and_review_library_changes(browser, browser_app):
    base = browser_app["base_url"]
    async with private_workout(browser, browser_app, "Reusable presses") as (
        page,
        program,
    ):
        await prescribe(page, "Barbell Bench Press")
        await page.get_by_role("button", name="Save to Library").click()
        await expect(page).to_have_url(re.compile(r"/workouts/[a-f0-9-]+$"))
        source = page.url
        await page.goto(f"{base}/workouts")
        card = page.get_by_role("link", name=re.compile("Press squat and move", re.I))
        await expect(card).to_contain_text(re.compile(r"1\s*Exercise\s*1\s*Set", re.I))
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
        await page.get_by_text("Edit Workout", exact=True).click()
        await page.get_by_label("Program role").select_option("supplementary")
        await page.get_by_role("button", name="Save Workout", exact=True).click()
        await expect(
            page.get_by_text("Supplementary Workout", exact=True)
        ).to_be_visible()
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
        await expect(page.get_by_text("or Dumbbell Bench Press")).to_be_visible()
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
    async with private_workout(browser, browser_app, f"Plank {width}") as (page, _):
        await page.set_viewport_size({"width": width, "height": 844})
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
        await page.get_by_role("button", name="Start").click()
        left = page.locator("[data-set-url]").filter(has_text="Left")
        duration = left.get_by_label("seconds", exact=True)
        await duration.fill("28")
        await left.get_by_role("button", name="Complete set 1").click()
        await expect(left).to_contain_text("Partial")
        await left.get_by_role("button", name="Edit set 1").click()
        await duration.fill("32")
        await left.get_by_role("button", name="Save set 1").click()
        await expect(left.get_by_role("button", name="Edit set 1")).to_be_visible()
        await page.reload()
        await expect(duration).to_have_value("32")
        await page.get_by_role("button", name="Finish Workout").last.click()
        totals = page.get_by_role("group", name="Strength totals")
        await expect(totals.get_by_text("32 seconds", exact=True)).to_be_visible()
        await expect(page.get_by_text("Right · Partial · Missing")).to_be_visible()
        assert await page.evaluate(
            "document.documentElement.scrollWidth <= window.innerWidth"
        )


@pytest.mark.parametrize("width", [390, 1280])
async def test_supplementary_workout_settings(browser, browser_app, width):
    name = f"Schedule {width}"
    async with private_workout(browser, browser_app, name) as (page, _):
        await page.set_viewport_size({"width": width, "height": 844})
        await prescribe(page, "Barbell Bench Press")
        await page.get_by_text("Edit Workout", exact=True).click()
        await page.get_by_label("Program role").select_option("supplementary")
        await page.get_by_role("button", name="Save Workout", exact=True).click()
        settings = page.get_by_role("region", name="Workout settings")
        start = page.get_by_role("button", name="▶ Start")
        await expect(start).to_be_in_viewport(ratio=1)
        assert (await start.bounding_box())["y"] < (await settings.bounding_box())["y"]
        editor = await page.locator("#exercise-editor").bounding_box()
        for action in ("Remove from Program", "Archive Workout"):
            box = await page.get_by_role("button", name=action).bounding_box()
            assert box["y"] >= editor["y"] + editor["height"]

        private = settings.locator("summary").filter(has_text="Private schedule")
        public = settings.locator("summary").filter(
            has_text="Publication recommendation"
        )
        await expect(private).to_contain_text("Manual only")
        await private.click()
        mode = settings.get_by_label("Reminder cadence")
        interval = settings.get_by_label("Interval size")
        scope = settings.get_by_label("Count Regular finishes from")
        first = settings.get_by_label("First due date")
        await expect(interval).to_be_hidden()
        await expect(first).to_be_hidden()
        await expect(scope).to_be_hidden()
        await settings.get_by_label("Preferred placement").select_option("before")
        await mode.select_option("count")
        await interval.fill("4")
        await first.fill("2033-01-15")
        await scope.select_option("same")
        await expect(settings.get_by_role("checkbox")).to_have_count(0)
        await scope.select_option("selected")
        await settings.get_by_role("checkbox", name=name).check()
        await settings.get_by_role("button", name="Save schedule").click()
        await expect(private).to_contain_text(
            "Every 4 Regular finishes across selected Programs"
        )
        await expect(public).to_contain_text("Manual only")

        await public.click()
        await settings.get_by_label("Recommended cadence").select_option("weekdays")
        await expect(settings.get_by_label("Recommended interval")).to_be_hidden()
        await settings.get_by_role("button", name="Save recommendation").click()
        monday = settings.get_by_role("checkbox", name="Monday")
        await expect(monday).to_be_focused()
        await monday.press("Space")
        await settings.get_by_role("checkbox", name="Friday").check()
        assert await page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        await settings.get_by_role("button", name="Save recommendation").click()
        await expect(public).to_contain_text("Monday, Friday")
        await private.click()
        await expect(first).to_have_value("2033-01-15")
        await expect(scope).to_have_value("selected")
        await expect(settings.get_by_role("checkbox", name=name)).to_be_checked()
        await expect(settings.get_by_label("Preferred placement")).to_have_value(
            "before"
        )
        await interval.fill("0")
        await mode.select_option("weekdays")
        await expect(interval).to_be_disabled()
        await expect(scope).to_be_hidden()
        await settings.get_by_role("checkbox", name="Wednesday").check()
        await settings.get_by_role("button", name="Save schedule").click()
        await expect(private).to_contain_text("Wednesday")
        await expect(public).to_contain_text("Monday, Friday")
        await private.click()
        async with page.expect_event("dialog") as confirmation:
            await settings.get_by_role("button", name="Reset schedule").click()
        assert "Your saved cadence stays the same" in (await confirmation.value).message
        await expect(private).to_have_text("Private schedule Wednesday")
        await private.click()
        await expect(first).to_have_value("")
        await expect(settings.get_by_label("Preferred placement")).to_have_value(
            "either"
        )
        await page.get_by_role("link", name="+ Add Exercise").click()
        await expect(page.get_by_placeholder("Search exercises...")).to_be_in_viewport()


async def test_manage_supplementary_reminder(browser, browser_app):
    base = browser_app["base_url"]
    async with private_workout(browser, browser_app, "Optional presses") as (page, _):
        await prescribe(page, "Barbell Bench Press")
        await page.get_by_text("Edit Workout", exact=True).click()
        await page.get_by_label("Program role").select_option("supplementary")
        await page.get_by_role("button", name="Save Workout", exact=True).click()
        await page.get_by_text("Private schedule", exact=True).click(timeout=3000)
        await page.get_by_label("Reminder cadence").select_option("days")
        await page.get_by_label("Interval size").fill("3")
        await page.get_by_role("button", name="Save schedule").click()
        await page.goto(base)
        reminders = page.get_by_role("region", name="Supplementary reminders")
        await reminders.get_by_role("button", name="Tomorrow").click()
        await expect(reminders.get_by_text("Upcoming (1)")).to_be_visible()
        await expect(reminders.get_by_text("Disable")).to_be_hidden()
        await reminders.get_by_text("Upcoming (1)").click()
        await reminders.get_by_role("button", name="Disable").click()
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
                equipment=official.equipment,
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
        cards = page.locator(".library-grid a")
        await expect(cards).to_have_count(2)
        for label, identity in ids.items():
            card = cards.filter(has_text=label)
            await expect(card).to_have_attribute(
                "href", re.compile(f"/discover/exercises/{identity}")
            )
            await expect(card.get_by_role("heading")).to_have_text(name)
        await expect(page.locator("body")).not_to_contain_text("Unreleased draft")
        assert (
            await page.goto(browser_app["base_url"] + "/exercises/" + private_id)
        ).status == 404

        await page.goto(workout)
        for label, identity in ids.items():
            await page.locator("#exercise-search").fill(name)
            await (
                page.locator("#exercise-results button").filter(has_text=label).click()
            )
            await page.locator("#target-sets").fill("1")
            await page.locator(
                "#target-seconds" if label == "Official" else "#target-reps"
            ).fill("10")
            await page.get_by_role("button", name="Add to Workout").click()
            await expect(
                page.locator(f'a[href="/discover/exercises/{identity}"]')
            ).to_be_visible()
