import asyncio
import base64
import json
import re
from itsdangerous import TimestampSigner

import pytest
from playwright.async_api import async_playwright, expect
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db.models import Exercise, Program, User, Workout
from app.db.models.exercise import ExerciseMuscle
from app.exercise_catalog import DEFAULT_EXERCISES


def prepare_workout(database_url, name, *, personal=False):
    engine = create_engine(database_url)
    with Session(engine) as db:
        author = db.query(User).filter_by(email="playwright@example.test").one()
        follower = User(
            google_id=name,
            email=f"follower-{name[-3:]}@example.test",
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
                                "activity_type",
                                "exercise_type",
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
async def test_follow_choose_resume_and_switch_options(browser_app, width):
    base = browser_app["base_url"]
    name = f"Flexible Training {width}"
    program_id, workout_id, cookie = prepare_workout(browser_app["database_url"], name)
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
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
            page.on("dialog", lambda dialog: dialog.accept())
            await page.goto(f"{base}/programs/{program_id}/workouts/{workout_id}")
            await prescribe(page, "Barbell Bench Press")
            await prescribe(
                page, "Dumbbell Bench Press", alternative=True, sets=2, reps=8
            )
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
            await prescribe(
                page, "Treadmill Walking", alternative=True, duration="00:10:00"
            )
            await prescribe(page, "Cycling", alternative=True, duration="00:20:00")
            await page.goto(f"{base}/programs/{program_id}/publish")
            await expect(page.get_by_text("or", exact=True)).to_have_count(3)
            await page.get_by_label("Public author name").fill("Coach")
            await page.get_by_label("Strength", exact=True).check()
            await page.get_by_label("Sessions per week").fill("3")
            await page.get_by_role("button", name="Confirm publication").click()
            await expect(page).to_have_url(f"{base}/programs/published")
            await page.context.clear_cookies()
            await page.context.add_cookies(
                [{"name": "session", "value": cookie, "url": base}]
            )
            await page.goto(
                f"{base}/programs/discover?equipment=dumbbell&equipment=other"
            )
            await page.get_by_role("link", name=re.compile(name)).click()
            await expect(page.get_by_text("or", exact=True)).to_have_count(3)
            await page.get_by_role("button", name="Follow Program").click()
            await expect(
                page.get_by_role("button", name="Start Press squat and move")
            ).to_be_visible()
            await page.get_by_role(
                "link", name=re.compile("Press squat and move")
            ).click()
            positions = page.locator("[data-workout-position]")
            await expect(positions).to_have_count(3)
            await expect(
                positions.first.locator("[data-workout-exercise-id]")
            ).to_have_count(2)
            await expect(positions.first.get_by_text("or", exact=True)).to_have_count(1)
            await expect(positions.last.get_by_text("or", exact=True)).to_have_count(2)
            anatomy = await page.locator(".workout-muscle-map").bounding_box()
            start = await page.get_by_role("button", name="Start").bounding_box()
            first = await positions.first.bounding_box()
            assert anatomy["y"] + anatomy["height"] <= start["y"]
            assert start["y"] + start["height"] <= first["y"]
            assert await page.evaluate(
                "document.documentElement.scrollWidth <= innerWidth"
            )
            workout = page.url
            await expect(
                page.get_by_role("link", name="View Workout Progress")
            ).to_be_visible()
            await page.get_by_role("button", name="Start").click()
            pending = page.locator("[data-pending-choice]")
            await expect(pending).to_have_count(2)
            assert await page.evaluate(
                "document.documentElement.scrollWidth <= innerWidth"
            )
            cards = page.locator("[data-exercise-card]")
            squat = cards.filter(has_text="Goblet Squat")
            notes = squat.get_by_label("Notes / RPE for set 1")
            await notes.fill("Warm up")
            await squat.get_by_label("kg").fill("15")
            await pending.get_by_role("button", name="Dumbbell Bench Press").press(
                "Enter"
            )
            await expect(cards.first.locator("[data-set-url]")).to_have_count(2)
            await expect(cards.first.get_by_label("kg").first).to_be_focused()
            await expect(notes).to_have_value("Warm up")
            await expect(squat.get_by_label("kg")).to_have_value("15")
            session = page.url
            await page.goto(workout)
            await page.get_by_role("button", name="Remove Cycling").click()
            await expect(
                page.get_by_role("button", name="Remove Cycling")
            ).to_have_count(0)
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
            await expect(
                cards.last.get_by_role("button", name="Start timer")
            ).to_be_visible()
            first_set = cards.first.locator("[data-set-url]").first
            weight = "25" if width == 390 else "30"
            await first_set.get_by_label("kg").fill(weight)
            await first_set.get_by_label("reps", exact=True).fill("8")
            await first_set.get_by_role("button", name="Complete set 1").click()
            await expect(first_set).to_have_attribute("data-completed", "")
            await page.get_by_label("Duration").fill("00:20:00")
            await page.get_by_role("button", name="Complete cardio").click()
            await expect(page.get_by_role("button", name="Edit result")).to_be_visible()
            await page.get_by_role("button", name="Finish Workout").last.click()
            totals = page.get_by_role("group", name="Cardio totals")
            await expect(totals).to_contain_text("20:00")
            await expect(page.get_by_text(f"{weight}.0 kg", exact=True)).to_be_visible()
            await expect(page.get_by_text("Outdoor Walking", exact=True)).to_have_count(
                0
            )
            await page.goto(workout)
            await page.get_by_role("button", name="Start").click()
            await pending.get_by_role("button", name="Barbell Bench Press").click()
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
            await expect(page.locator("body")).to_contain_text(
                f"Best weight{weight}.0 kg"
            )
        finally:
            await browser.close()


async def drag_first_past_third(cards):
    target = cards.nth(2)
    box = await target.bounding_box()
    await cards.first.get_by_title("Drag to reorder").drag_to(
        target,
        target_position={"x": box["width"] / 2, "y": box["height"] - 4},
    )


@pytest.mark.parametrize("scenario", ["save", "reject", "choose"])
async def test_active_session_saves_rapid_moves_in_order(browser_app, scenario):
    base = browser_app["base_url"]
    program, workout, cookie = prepare_workout(
        browser_app["database_url"], f"Rapid moves {scenario}", personal=True
    )
    plan = f"{base}/programs/{program}/workouts/{workout}"
    press, choice = "Barbell Bench Press", "Dumbbell Bench Press"
    squat, row, done = "Goblet Squat", "Barbell Row", "Deadlift"
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
            context = await browser.new_context(
                viewport={"width": 1280, "height": 1800}
            )
            page = await context.new_page()
            page.set_default_timeout(5000)
            await page.context.add_cookies(
                [{"name": "session", "value": cookie, "url": base}]
            )
            await page.goto(plan)
            await prescribe(page, press)
            await prescribe(page, choice, alternative=True, reps=8)
            for name in (squat, row, done):
                await prescribe(page, name)
            await page.get_by_role("button", name="Start").click()
            cards = page.locator("[data-exercise-card]")
            await cards.last.get_by_role("button", name="Complete set 1").click()
            await expect(cards.last).to_have_attribute("data-completed", "")
            notes = cards.filter(has_text=squat).get_by_label("Notes / RPE for set 1")
            await notes.fill("Warm up")
            orders = asyncio.Queue()
            await page.route("**/order", orders.put_nowait)
            await drag_first_past_third(cards)
            first = await asyncio.wait_for(orders.get(), 5)
            response = await first.fetch()
            assert response.status == 200
            await expect(cards).to_contain_text([squat, row, press, done])

            async def accept_first():
                async with page.expect_response("**/order"):
                    await first.fulfill(response=response)

            async def choose_press():
                await page.get_by_role("button", name=choice).click()
                await expect(cards.get_by_role("link", name=choice)).to_have_count(1)

            if scenario == "choose":
                await choose_press()
                await accept_first()
            await expect(cards.first).to_have_css("transform", "none")
            await drag_first_past_third(cards)
            await expect(cards).to_contain_text([row, choice, squat, done])
            if scenario != "choose":
                if scenario == "save":
                    await choose_press()
                assert orders.empty()
                await accept_first()

            second = await asyncio.wait_for(orders.get(), 5)
            await notes.focus()
            if scenario == "save":
                async with page.expect_response("**/order") as saved_order:
                    await second.continue_()
                assert (await saved_order.value).status == 200
                final = [row, choice, squat, done]
            else:
                await second.fulfill(status=409)
                await expect(page.locator("#exercise-order-status")).to_contain_text(
                    "restored"
                )
                final = [squat, row, choice, done]

            await expect(notes).to_have_value("Warm up")
            await expect(notes).to_be_focused()
            fresh = await context.new_page()
            await fresh.goto(page.url)
            for view in (page, fresh):
                saved = view.locator("[data-exercise-card]")
                await expect(saved).to_have_count(4)
                await expect(saved).to_contain_text(final)
                await expect(saved.last).to_have_attribute("data-completed", "")
                await expect(saved.last.get_by_title("Drag to reorder")).to_have_count(
                    0
                )
                if scenario != "reject":
                    await expect(saved.get_by_role("link", name=choice)).to_have_count(
                        1
                    )
                    await expect(saved.locator("[data-pending-choice]")).to_have_count(
                        0
                    )
                else:
                    await expect(saved.get_by_role("button", name=press)).to_have_count(
                        1
                    )
                    await expect(
                        saved.get_by_role("button", name=choice)
                    ).to_have_count(1)
            await page.reload()
            await expect(cards).to_contain_text(final)
            await fresh.goto(plan)
            await expect(fresh.locator("[data-workout-exercise-id]")).to_contain_text(
                [press, choice, squat, row, done]
            )
        finally:
            await browser.close()
