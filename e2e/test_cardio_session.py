import asyncio
import re
from datetime import datetime

import pytest
from browser_helpers import (
    confirm_finish,
    discard_workout,
    jump_to,
    review_workout,
    signed_in_page,
    start_workout,
)
from playwright.async_api import expect
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.db.models import (
    CardioResult,
    Exercise,
    User,
    Workout,
    WorkoutExercise,
    WorkoutSession,
)
from app.db.models.exercise import ActivityType, ExerciseType
from app.services.workout_prescriptions import capture_prescription

pytestmark = pytest.mark.asyncio(loop_scope="session")


@pytest.mark.parametrize("browser_app", ["rowing"], indirect=True)
async def test_use_last_preserves_cardio_timer_and_validates_metres(
    browser, browser_app
):
    base = browser_app["base_url"]
    program = browser_app["program_id"]
    engine = create_engine(browser_app["database_url"])
    with Session(engine) as db:
        user = db.scalar(select(User).where(User.google_id == "playwright-user"))
        user.timezone = "America/New_York"
        row = Exercise(
            name="Distance row",
            exercise_type=ExerciseType.CARDIO,
            activity_type=ActivityType.ROWING,
        )
        workout = Workout(program_id=program, name="Long row", day_number=2)
        db.add_all([row, workout])
        db.flush()
        workout_id = workout.id
        prescribed = WorkoutExercise(
            workout_id=workout_id,
            exercise_id=row.id,
            position=1,
            sets=None,
            reps=None,
            targets={"distance": 10000, "power": 180},
        )
        previous = WorkoutSession(
            user_id=user.id,
            workout_id=workout_id,
            started_at=datetime(2026, 3, 8, 1),
            finished_at=datetime(2026, 3, 8, 3),
        )
        db.add_all([prescribed, previous])
        db.flush()
        capture_prescription(previous, [prescribed])
        db.add(
            CardioResult(
                session_id=previous.id,
                workout_exercise_id=prescribed.id,
                duration_seconds=3723,
                measurements={"distance": 10000, "power": 150, "calories": 0},
                notes="Previous notes",
                completed_at=previous.finished_at,
            )
        )
        db.commit()
    engine.dispose()

    page = await signed_in_page(browser, browser_app, 320)
    await page.goto(f"{base}/sessions/{browser_app['active_session_id']}")
    await discard_workout(page)
    await expect(page).to_have_url(f"{base}/sessions")
    await page.goto(f"{base}/programs/{program}/workouts/{workout_id}")
    await start_workout(page.get_by_role("button", name="Start"))
    prior = page.get_by_role("group", name="Previous result")
    await expect(prior.locator("time")).to_have_attribute("datetime", "2026-03-07")
    await expect(prior).to_contain_text("1:02:03 · 10000 m · 150 W · 0 kcal")
    await expect(page.get_by_label("Average power")).to_be_visible()
    await page.get_by_text("More details").click()
    await page.get_by_label("Effort notes").fill("Fresh notes")
    await page.get_by_text("More details").click()
    await page.get_by_role("button", name="Start timer").click()
    pause = page.get_by_role("button", name="Pause timer")
    await expect(pause).to_be_visible()
    await page.get_by_role("button", name="Use last").press("Enter")
    await expect(pause).to_be_visible()
    await expect(page.get_by_label("Hours", exact=True)).to_have_value("01")
    minutes = page.get_by_label("Minutes", exact=True)
    await expect(minutes).to_have_value("02")
    await expect(page.get_by_label("Seconds", exact=True)).to_have_value("03")
    await expect(page.get_by_label("Average power")).to_have_value("150")
    await expect(page.get_by_label("Calories")).to_have_value("0")
    await expect(page.get_by_label("Effort notes")).to_have_value("Fresh notes")
    await expect(
        page.get_by_text("03:06 min/500m · 9.7 km/h", exact=True)
    ).to_be_visible()
    assert await page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    await pause.click()
    resume = page.get_by_role("button", name="Resume timer")
    await expect(resume).to_be_visible()
    save = page.get_by_role("button", name="Save effort")
    await minutes.fill("60")
    await save.click()
    await expect(minutes).to_be_focused()
    await minutes.fill("02")
    distance = page.get_by_label("Distance · m")
    await distance.fill("5.0000000000000001")
    await save.click()
    await expect(
        page.get_by_text("Distance cannot be stored exactly.", exact=False)
    ).to_be_visible()
    await expect(resume).to_be_visible()
    await distance.fill("10000")
    await save.click()
    await expect(page.locator("#all-logged [data-cardio-time]")).to_have_text(
        "01:02:03"
    )
    await page.locator("#finish-form button").click()
    await expect(page.locator("#session-end [data-unsaved]")).to_be_empty()
    await (
        page.get_by_role("dialog").get_by_role("button", name="Finish workout").click()
    )
    report = page.locator(".session-report")
    await expect(report.get_by_role("region", name="Session totals")).to_be_visible()
    await expect(report.get_by_text("Fresh notes")).to_be_visible()
    await expect(page.get_by_text("3:06 min/500m", exact=True)).to_be_visible()


async def test_mobile_mixed_session_records_repeated_cardio_and_strength(
    browser, browser_app
):
    base_url = browser_app["base_url"]
    workout_id = browser_app["workout_id"]
    workout_url = (
        f"{base_url}/programs/{browser_app['program_id']}/workouts/{workout_id}"
    )
    engine = create_engine(browser_app["database_url"])
    with Session(engine) as db:
        exercises = {
            exercise.name: exercise.id for exercise in db.scalars(select(Exercise))
        }
        treadmill = exercises["Planning Treadmill Walk"]
        warmup = WorkoutExercise(
            workout_id=workout_id,
            exercise_id=treadmill,
            position=3,
            sets=None,
            reps=None,
            targets={"duration": 900, "incline": 12},
            notes="Warm up steadily",
        )
        cooldown = WorkoutExercise(
            workout_id=workout_id,
            exercise_id=treadmill,
            position=4,
            sets=None,
            reps=None,
            targets={"distance": 2},
        )
        outdoor = WorkoutExercise(
            workout_id=workout_id,
            exercise_id=exercises["Planning Outdoor Walk"],
            position=5,
            sets=None,
            reps=None,
            targets={"distance": 5},
        )
        cardio_only = Workout(
            program_id=browser_app["program_id"], name="Just Walking", day_number=2
        )
        db.add_all([warmup, cooldown, outdoor, cardio_only])
        db.flush()
        warmup_id, cooldown_id, outdoor_id = warmup.id, cooldown.id, outdoor.id
        cardio_workout_id = cardio_only.id
        db.add(
            WorkoutExercise(
                workout_id=cardio_workout_id,
                exercise_id=treadmill,
                position=1,
                sets=None,
                reps=None,
                targets={"duration": 900},
            )
        )
        db.commit()
    engine.dispose()

    context = await browser.new_context(
        viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True
    )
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
    await page.goto(f"{base_url}/sessions/{browser_app['current_session_id']}")
    strength_totals = page.get_by_role("group", name="Strength totals")
    cardio_totals = page.get_by_role("group", name="Cardio totals")
    await expect(strength_totals.get_by_text("Sets", exact=True)).to_be_visible()
    await expect(cardio_totals).to_have_count(0)
    await page.goto(f"{base_url}/sessions/{browser_app['active_session_id']}")
    await discard_workout(page)
    await expect(page).to_have_url(f"{base_url}/sessions")
    await page.goto(workout_url)
    await start_workout(page.get_by_role("button", name="Start"))
    await expect(page).to_have_url(re.compile(r"/sessions/[\w-]+$"))
    active_url = page.url
    first = page.locator(f"#exercise-{warmup_id}")
    second = page.locator(f"#exercise-{cooldown_id}")
    outside = page.locator(f"#exercise-{outdoor_id}")
    bench = page.locator("[data-exercise-card]").filter(
        has=page.get_by_role("link", name="Playwright Bench Press", include_hidden=True)
    )
    cards = page.locator("[data-exercise-card]")
    await jump_to(first)
    await expect(first.get_by_text("Warm up steadily")).to_be_visible()
    await expect(first.get_by_role("group", name="Targets")).to_have_text(
        "15 min · 12%"
    )
    await expect(first.get_by_role("button", name="Use last")).to_have_count(0)
    for label in ("Hours", "Minutes", "Seconds"):
        await expect(first.get_by_label(label, exact=True)).to_have_value("")
    await expect(first.get_by_label("Distance")).to_have_value("")
    await expect(first.get_by_label("Incline")).to_be_visible()
    await expect(first.get_by_label("Calories")).to_be_hidden()
    await expect(first.get_by_label("Effort notes")).to_be_hidden()
    await expect(first.get_by_label("Private discomfort")).to_be_hidden()
    await expect(second.get_by_label("Incline")).to_be_hidden()
    await expect(outside.get_by_label("Incline")).to_have_count(0)
    await first.get_by_role("button", name="Start timer").press("Enter")
    await expect(first.get_by_role("button", name="Pause timer")).to_be_focused()
    await expect(
        first.get_by_text(re.compile(r"Running · 00:(?!00)\d{2}"))
    ).to_be_visible()
    progress = first.get_by_role("progressbar", name="Time target")
    await expect(progress).to_have_attribute("max", "900")
    assert await progress.evaluate("el => el.value") >= 1
    await expect(second.get_by_role("progressbar")).to_have_count(0)
    await page.reload()
    await expect(first.get_by_role("button", name="Pause timer")).to_be_visible()
    current = page.locator("#session-order a[aria-current]")
    await expect(current).to_have_attribute("href", f"#exercise-{warmup_id}")
    await jump_to(second)
    await second.get_by_role("button", name="Start timer").click()
    await expect(second.get_by_role("button", name="Pause timer")).to_be_visible()
    await jump_to(first)
    await expect(first.get_by_role("button", name="Resume timer")).to_be_visible()
    await page.goto(f"{base_url}/sessions")
    await page.goto(active_url)
    await expect(second.get_by_role("button", name="Pause timer")).to_be_visible()
    await expect(current).to_have_attribute("href", f"#exercise-{cooldown_id}")
    await jump_to(first)
    await first.get_by_role("button", name="Resume timer").click()
    await expect(first.get_by_role("button", name="Pause timer")).to_be_visible()
    await expect(current).to_have_attribute("href", f"#exercise-{warmup_id}")
    await jump_to(second)
    await expect(second.get_by_role("button", name="Resume timer")).to_be_visible()
    await jump_to(first)
    await first.get_by_role("button", name="Stop timer").press("Enter")
    seconds = first.get_by_label("Seconds", exact=True)
    minutes = first.get_by_label("Minutes", exact=True)
    await expect(seconds).to_be_focused()
    await expect(seconds).to_have_value(re.compile(r"(?!00)\d{2}"))
    await expect(first.get_by_text("Recorded result")).to_be_hidden()
    stopped_seconds = await seconds.input_value()
    await page.reload()
    await jump_to(first)
    await expect(seconds).to_have_value(stopped_seconds)
    await first.get_by_text("More details").click()
    await expect(first.get_by_label("Private discomfort")).to_be_visible()
    await first.get_by_label("Effort notes").fill("Comfortable start")
    await first.get_by_label("Calories").fill("0")
    await minutes.fill("12")
    await seconds.fill("00")
    await first.get_by_label("Distance").fill("1")
    await expect(first.get_by_text("12:00 min/km · 5.0 km/h")).to_be_visible()
    committed = asyncio.Event()
    release = asyncio.Event()

    async def delay_completion(route):
        response = await route.fetch()
        committed.set()
        await release.wait()
        await route.fulfill(response=response)

    await page.route(f"**/cardio/{warmup_id}/log", delay_completion)
    await minutes.press("Enter")
    try:
        await asyncio.wait_for(committed.wait(), timeout=10)
        await expect(page.get_by_role("button", name="Save effort")).to_be_focused()
        await jump_to(bench)
        await bench.get_by_label("Weight · kg").fill("42.5")
        await bench.get_by_label("Reps", exact=True).fill("7")
        await page.get_by_role("button", name="Log set 1").click()
        await expect(bench).to_have_attribute("data-completed", "")
        await jump_to(second)
        await second.get_by_label("Minutes", exact=True).fill("06")
        await second.get_by_label("Distance").fill("0.5")
        await second.get_by_label("Minutes", exact=True).press("Enter")
        await expect(second).to_have_attribute("data-completed", "")
        await expect(cards.first).to_be_focused()
    finally:
        release.set()
    await expect(first).to_have_attribute("data-completed", "")
    await expect(cards.first).to_be_focused()
    await jump_to(first)
    await expect(first.get_by_text("0 kcal")).to_be_visible()
    await expect(first.get_by_text("12:00 min/km", exact=True)).to_be_visible()
    await expect(first.get_by_text("5.0 km/h", exact=True)).to_be_visible()
    await expect(cards.nth(2)).to_have_id(f"exercise-{warmup_id}")
    await expect(cards.last).to_have_id(f"exercise-{cooldown_id}")
    await page.get_by_role("button", name="Edit result").click()
    await expect(first.get_by_label("Effort notes")).to_be_hidden()
    await expect(minutes).to_have_value("12")
    await minutes.fill("10")
    await page.get_by_role("button", name="Save result").click()
    await expect(first.get_by_text("10:00 min/km", exact=True)).to_be_visible()
    await page.reload()
    await expect(cards.nth(2)).to_have_id(f"exercise-{warmup_id}")
    await expect(cards.last).to_have_id(f"exercise-{cooldown_id}")
    await jump_to(first)
    await expect(first.get_by_text("10:00 min/km", exact=True)).to_be_visible()
    await page.locator("#finish-form button").click()
    summary = page.get_by_role("dialog", name="Finish early?")
    await expect(summary.locator("[data-total-sets]")).to_have_text("1")
    await expect(summary.locator("[data-volume]")).to_have_text("297.5 kg")
    await expect(summary.locator("[data-cardio-time]")).to_have_text("16:00")
    await expect(summary.locator("[data-distance]")).to_have_text("1.5 km")
    await expect(summary.locator("[data-calories]")).to_have_text("0 kcal")
    await summary.get_by_role("button", name="Keep training").click()
    await jump_to(outside)
    await outside.get_by_role("button", name="Start timer").click()
    await expect(outside.get_by_role("button", name="Pause timer")).to_be_visible()
    await confirm_finish(page)
    finish = page.get_by_role("dialog", name="Finish with a running timer?")
    await expect(finish.get_by_text("Planning Outdoor Walk")).to_be_visible()
    await finish.get_by_role("button", name="Keep training").click()
    await expect(finish).to_be_hidden()
    await page.reload()
    await expect(outside.get_by_text("Recorded result")).to_be_hidden()
    await expect(outside.get_by_label("Minutes", exact=True)).to_have_value("")
    await expect(outside.get_by_role("button", name="Pause timer")).to_be_visible()
    await review_workout(page)
    await page.get_by_label("Session notes · optional").last.fill(
        "Skipped the last walk"
    )
    await page.keyboard.press("Escape")
    await confirm_finish(page)
    await finish.get_by_role("button", name="Discard timer and finish").click()
    await expect(
        page.get_by_label("Cardio results for Planning Outdoor Walk").get_by_text(
            "Skipped", exact=True
        )
    ).to_be_visible()
    await expect(
        page.get_by_label("Set results for Playwright Back Squat").get_by_text(
            "Skipped", exact=True
        )
    ).to_be_visible()
    results = page.locator(".report-exercise details")
    await expect(results.first).to_have_attribute("open", "")
    await expect(results.last).not_to_have_attribute("open", "")
    await expect(page.get_by_text("Skipped the last walk")).to_be_visible()
    await page.get_by_role("button", name="Show all", exact=True).click()
    await expect(page.get_by_text("10:00 min/km")).to_be_visible()
    await expect(page.get_by_role("button", name="Edit result")).to_have_count(0)
    await expect(page.get_by_text("Sets", exact=True)).to_be_visible()
    await expect(page.get_by_text("42.5")).to_be_visible()
    await expect(strength_totals.get_by_text("297.5 kg", exact=True)).to_be_visible()
    await expect(cardio_totals.get_by_text("16:00", exact=True)).to_be_visible()
    await expect(cardio_totals.get_by_text("1.5 km", exact=True)).to_be_visible()
    await expect(cardio_totals.get_by_text("0 kcal", exact=True)).to_be_visible()
    await expect(
        page.get_by_role("region", name="Session totals").get_by_text(
            "Duration", exact=True
        )
    ).to_be_visible()
    await page.goto(workout_url)
    for toggle in await page.locator('[data-prescription-type="cardio"] summary').all():
        await toggle.click()
    await expect(
        page.get_by_role("heading", name=re.compile("Last cardio result"))
    ).to_have_count(2)
    await expect(page.get_by_text("10:00 min/km")).to_be_visible()
    await start_workout(page.get_by_role("button", name="Start"))
    await jump_to(first)
    previous = first.get_by_role("group", name="Previous result")
    await expect(previous).to_contain_text("10:00 · 1 km · 0 kcal")
    await expect(previous).to_contain_text("Comfortable start")
    await expect(previous.locator("time")).to_have_text(re.compile(r"\d{1,2} \w{3}"))
    await expect(minutes).to_have_value("")
    await expect(first.get_by_label("Distance")).to_have_value("")
    await first.get_by_role("button", name="Use last").click()
    await expect(minutes).to_have_value("10")
    await expect(seconds).to_have_value("00")
    await expect(first.get_by_label("Distance")).to_have_value("1")
    await expect(first.get_by_label("Calories")).to_be_visible()
    await expect(first.get_by_label("Calories")).to_have_value("0")
    await expect(first.get_by_label("Effort notes")).to_have_value("")
    await expect(
        first.get_by_text("10:00 min/km · 6.0 km/h", exact=True)
    ).to_be_visible()
    await expect(first.get_by_text("Recorded result")).to_be_hidden()
    await expect(first.get_by_role("button", name="Start timer")).to_be_visible()
    await jump_to(second)
    await expect(second.get_by_label("Minutes", exact=True)).to_have_value("")
    await second.get_by_role("button", name="Use last").click()
    await expect(second.get_by_label("Minutes", exact=True)).to_have_value("06")
    await expect(second.get_by_label("Distance")).to_have_value("0.5")
    assert page.url != active_url
    await jump_to(outside)
    await outside.get_by_role("button", name="Start timer").click()
    await expect(
        outside.get_by_text(re.compile(r"Running · 00:(?!00)\d{2}"))
    ).to_be_visible()
    await confirm_finish(page)
    record = finish.get_by_role("button", name="Record duration and finish")
    await expect(record.locator("svg")).to_be_visible()
    await record.click()
    await expect(page.get_by_role("button", name="Delete")).to_be_visible()
    await page.get_by_role("button", name="Show all", exact=True).click()
    await expect(page.get_by_role("heading", name="Recorded result")).to_be_visible()
    await expect(
        page.get_by_role("definition").filter(has_text=re.compile(r"^0:(?!00)\d{2}$"))
    ).to_be_visible()
    await expect(page.get_by_role("button", name="Start timer")).to_have_count(0)
    await page.goto(
        f"{base_url}/programs/{browser_app['program_id']}/workouts/{cardio_workout_id}"
    )
    await start_workout(page.get_by_role("button", name="Start"))
    await page.get_by_role("button", name="Start timer").click()
    await expect(page.get_by_role("button", name="Pause timer")).to_be_visible()
    await page.get_by_label("Minutes", exact=True).fill("09")
    await page.get_by_role("button", name="Save effort").click()
    await expect(
        page.get_by_role("heading", name="All exercises logged")
    ).to_be_visible()
    await page.reload()
    await expect(page.locator("#last-result")).to_contain_text("Cardio saved · 09:00")
    await page.get_by_role("button", name="Undo").click()
    await expect(page.get_by_label("Minutes", exact=True)).to_have_value("09")
    await page.get_by_role("button", name="Save effort").click()
    await page.locator("#last-result").click()
    edit = page.get_by_role("dialog", name="Edit cardio")
    await expect(edit.get_by_label("Minutes", exact=True)).to_have_value("09")
    await edit.get_by_label("Minutes", exact=True).fill("00")
    await edit.get_by_role("button", name="Save changes").click()
    await expect(edit.get_by_role("alert")).to_have_text(
        "Duration must be greater than zero."
    )
    await edit.get_by_label("Minutes", exact=True).fill("09")
    await edit.get_by_label("Seconds", exact=True).fill("30")
    await edit.get_by_role("button", name="Save changes").click()
    await expect(edit).to_be_hidden()
    await expect(page.locator("#all-logged [data-cardio-time]")).to_have_text("09:30")
    await page.reload()
    await expect(page.locator("#saved-bar")).to_be_hidden()
    await expect(page.get_by_role("button", name="Pause timer")).to_be_hidden()
    await confirm_finish(page)
    await expect(cardio_totals.get_by_text("9:30", exact=True)).to_be_visible()
    await expect(cardio_totals.get_by_text("Total distance")).to_have_count(0)
    await expect(cardio_totals.get_by_text("Total calories")).to_have_count(0)
    await expect(strength_totals).to_have_count(0)
