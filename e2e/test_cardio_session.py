import asyncio
import re

from playwright.async_api import async_playwright, expect
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.db.models import Exercise, Workout, WorkoutExercise


async def test_mobile_mixed_session_records_repeated_cardio_and_strength(browser_app):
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

    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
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
            await expect(strength_totals.get_by_text("Sets done")).to_be_visible()
            await expect(cardio_totals).to_have_count(0)

            await page.goto(f"{base_url}/sessions/{browser_app['active_session_id']}")
            page.once("dialog", lambda dialog: dialog.accept())
            await page.get_by_role("button", name="Abandon").click()
            await expect(page).to_have_url(f"{base_url}/sessions")
            await page.goto(workout_url)
            await page.get_by_role("button", name="Start").click()
            await expect(page).to_have_url(re.compile(r"/sessions/[\w-]+$"))
            active_url = page.url

            first = page.locator(f"#exercise-{warmup_id}")
            second = page.locator(f"#exercise-{cooldown_id}")
            outside = page.locator(f"#exercise-{outdoor_id}")
            bench = page.locator("[data-exercise-card]").filter(
                has=page.get_by_role("link", name="Playwright Bench Press")
            )
            cards = page.locator("[data-exercise-card]")
            await expect(first.get_by_text("Warm up steadily")).to_be_visible()
            await expect(first.get_by_text("12%", exact=True)).to_be_visible()
            await expect(first.get_by_label("Duration")).to_have_value("")
            await expect(first.get_by_label("Distance")).to_have_value("")
            await expect(first.get_by_label("Incline")).to_be_visible()
            await expect(first.get_by_label("Calories")).to_be_hidden()
            await expect(first.get_by_label("Notes", exact=True)).to_be_hidden()
            await expect(second.get_by_label("Incline")).to_be_hidden()
            await expect(outside.get_by_label("Incline")).to_have_count(0)
            await first.get_by_role("button", name="Start timer").press("Enter")
            await expect(
                first.get_by_role("button", name="Pause timer")
            ).to_be_focused()
            await expect(
                first.get_by_text(re.compile(r"Running · 0:(?!00)\d{2}"))
            ).to_be_visible()
            await page.reload()
            await expect(
                first.get_by_role("button", name="Pause timer")
            ).to_be_visible()
            await second.get_by_role("button", name="Start timer").click()
            await expect(
                first.get_by_role("button", name="Resume timer")
            ).to_be_visible()
            await page.goto(f"{base_url}/sessions")
            await page.goto(active_url)
            await expect(
                first.get_by_role("button", name="Resume timer")
            ).to_be_visible()
            await expect(
                second.get_by_role("button", name="Pause timer")
            ).to_be_visible()
            await first.get_by_role("button", name="Resume timer").click()
            await expect(
                second.get_by_role("button", name="Resume timer")
            ).to_be_visible()
            await first.get_by_role("button", name="Stop timer").press("Enter")
            await expect(first.get_by_label("Duration")).to_be_focused()
            await expect(first.get_by_label("Duration")).to_have_value(
                re.compile(r"0:(?!00)\d{2}")
            )
            await expect(first.get_by_text("Recorded result")).to_be_hidden()
            stopped_duration = await first.get_by_label("Duration").input_value()
            await page.reload()
            await expect(first.get_by_label("Duration")).to_have_value(stopped_duration)
            await first.get_by_text("More details").click()
            await first.get_by_label("Calories").fill("0")
            await first.get_by_label("Duration").fill("00:12:00")
            await first.get_by_label("Distance").fill("1")
            committed = asyncio.Event()
            release = asyncio.Event()

            async def delay_completion(route):
                response = await route.fetch()
                committed.set()
                await release.wait()
                await route.fulfill(response=response)

            await page.route(f"**/cardio/{warmup_id}/log", delay_completion)
            await first.get_by_label("Duration").press("Enter")
            try:
                await asyncio.wait_for(committed.wait(), timeout=10)
                await expect(
                    first.get_by_role("button", name="Complete cardio")
                ).to_be_focused()
                await bench.get_by_label("kg").fill("42.5")
                await bench.get_by_label("reps", exact=True).fill("7")
                await bench.get_by_role("button", name="Complete set 1").click()
                await expect(
                    bench.get_by_role("button", name="Edit set 1")
                ).to_be_visible()
                await second.get_by_label("Duration").fill("00:06:00")
                await second.get_by_label("Distance").fill("0.5")
                await second.get_by_label("Duration").press("Enter")
                await expect(
                    second.get_by_role("button", name="Edit result")
                ).to_be_focused()
            finally:
                release.set()
            await expect(first.get_by_text("0 kcal")).to_be_visible()
            await expect(first.get_by_text("12:00 min/km")).to_be_visible()
            await expect(
                second.get_by_role("button", name="Edit result")
            ).to_be_focused()
            await expect(cards.nth(2)).to_have_id(f"exercise-{warmup_id}")
            await expect(cards.last).to_have_id(f"exercise-{cooldown_id}")

            await first.get_by_role("button", name="Edit result").click()
            await expect(first.get_by_label("Notes", exact=True)).to_be_hidden()
            await expect(first.get_by_label("Duration")).to_have_value("12:00")
            await first.get_by_label("Duration").fill("00:10:00")
            await first.get_by_role("button", name="Save result").click()
            await expect(first.get_by_text("10:00 min/km")).to_be_visible()
            await page.reload()
            await expect(cards.nth(2)).to_have_id(f"exercise-{warmup_id}")
            await expect(cards.last).to_have_id(f"exercise-{cooldown_id}")
            await expect(first.get_by_text("10:00 min/km")).to_be_visible()

            await outside.get_by_role("button", name="Start timer").click()
            await expect(
                outside.get_by_role("button", name="Pause timer")
            ).to_be_visible()
            await page.get_by_role("button", name="Finish Workout").last.click()
            finish = page.get_by_role("dialog", name="Finish with a running timer?")
            await expect(finish.get_by_text("Planning Outdoor Walk")).to_be_visible()
            await finish.get_by_role("button", name="Keep training").click()
            await expect(finish).to_be_hidden()
            await page.reload()
            await expect(outside.get_by_text("Recorded result")).to_be_hidden()
            await expect(outside.get_by_label("Duration")).to_have_value("")
            await expect(
                outside.get_by_role("button", name="Pause timer")
            ).to_be_visible()
            await page.get_by_placeholder("Session notes...").last.fill(
                "Skipped the last walk"
            )
            await page.get_by_role("button", name="Finish Workout").last.click()
            await finish.get_by_role("button", name="Discard timer and finish").click()
            await expect(page.get_by_text("Skipped", exact=True)).to_be_visible()
            await expect(page.get_by_text("Skipped the last walk")).to_be_visible()
            await expect(page.get_by_text("10:00 min/km")).to_be_visible()
            await expect(page.get_by_role("button", name="Edit result")).to_have_count(
                0
            )
            await expect(page.get_by_text("Sets done")).to_be_visible()
            await expect(page.get_by_text("42.5")).to_be_visible()
            await expect(strength_totals.get_by_text("298", exact=True)).to_be_visible()
            await expect(cardio_totals.get_by_text("16:00", exact=True)).to_be_visible()
            await expect(
                cardio_totals.get_by_text("1.5 km", exact=True)
            ).to_be_visible()
            await expect(
                cardio_totals.get_by_text("0 kcal", exact=True)
            ).to_be_visible()
            await expect(page.get_by_text("Elapsed minutes")).to_be_visible()

            await page.goto(workout_url)
            await expect(
                page.get_by_role("heading", name=re.compile("Last cardio result"))
            ).to_have_count(2)
            await expect(page.get_by_text("10:00 min/km")).to_be_visible()
            await page.get_by_role("button", name="Start").click()
            await expect(first.get_by_text("Previous result")).to_be_visible()
            await expect(first.get_by_text("10:00 min/km")).to_be_visible()
            await expect(first.get_by_label("Duration")).to_have_value("")
            assert page.url != active_url
            await outside.get_by_role("button", name="Start timer").click()
            await expect(
                outside.get_by_text(re.compile(r"Running · 0:(?!00)\d{2}"))
            ).to_be_visible()
            await page.get_by_role("button", name="Finish Workout").last.click()
            await finish.get_by_role(
                "button", name="Record duration and finish"
            ).click()
            await expect(page.get_by_role("button", name="Delete")).to_be_visible()
            await expect(
                page.get_by_role("heading", name="Recorded result")
            ).to_be_visible()
            await expect(
                page.get_by_role("definition").filter(
                    has_text=re.compile(r"^0:(?!00)\d{2}$")
                )
            ).to_be_visible()
            await expect(page.get_by_role("button", name="Start timer")).to_have_count(
                0
            )

            await page.goto(
                f"{base_url}/programs/{browser_app['program_id']}/workouts/{cardio_workout_id}"
            )
            await page.get_by_role("button", name="Start").click()
            await page.get_by_role("button", name="Start timer").click()
            await expect(page.get_by_role("button", name="Pause timer")).to_be_visible()
            await page.get_by_label("Duration").fill("00:09:00")
            await page.get_by_role("button", name="Complete cardio").click()
            await expect(page.get_by_role("button", name="Edit result")).to_be_visible()
            await page.reload()
            await expect(page.get_by_role("button", name="Pause timer")).to_be_hidden()
            page.once("dialog", lambda dialog: dialog.accept())
            await page.get_by_role("button", name="Finish Workout").last.click()
            await expect(cardio_totals.get_by_text("9:00", exact=True)).to_be_visible()
            await expect(cardio_totals.get_by_text("Total distance")).to_have_count(0)
            await expect(cardio_totals.get_by_text("Total calories")).to_have_count(0)
            await expect(strength_totals).to_have_count(0)
        finally:
            await browser.close()
