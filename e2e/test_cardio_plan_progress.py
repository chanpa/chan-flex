import re
from datetime import datetime

from playwright.async_api import async_playwright, expect
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.db.models import CardioResult, Exercise, WorkoutExercise, WorkoutSession


async def test_cardio_workout_and_program_progress_filters_and_drills_into_session(
    browser_app,
):
    session_id = browser_app["current_session_id"]
    workout_id = browser_app["workout_id"]
    program_id = browser_app["program_id"]
    engine = create_engine(browser_app["database_url"])
    with Session(engine) as db:
        exercise = db.scalar(
            select(Exercise).where(Exercise.name == "Planning Outdoor Walk")
        )
        walk = WorkoutExercise(
            workout_id=workout_id,
            exercise_id=exercise.id,
            position=3,
            targets={"duration": 1200},
        )
        db.add(walk)
        db.flush()
        attempt = db.get(WorkoutSession, session_id)
        attempt.prescription = [
            {
                "workout_exercise_id": walk.id,
                "exercise_id": exercise.id,
                "exercise_type": "cardio",
                "activity_type": "walking",
                "position": 3,
                "targets": {"duration": 1200},
                "measurement_units": {"distance": "km"},
                "supported_measurements": ["duration", "distance", "calories"],
            }
        ]
        db.add(
            CardioResult(
                session_id=session_id,
                workout_exercise_id=walk.id,
                duration_seconds=1020,
                measurements={"distance": 1.25, "calories": 0},
                completed_at=attempt.finished_at,
            )
        )
        db.commit()
    engine.dispose()

    base_url = browser_app["base_url"]
    day = datetime.fromisoformat(browser_app["current_session_local_date"])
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
            await page.goto(
                f"{base_url}/progress/workouts?workout_id={workout_id}&range=all"
            )
            await page.locator('select[name="metric"]').select_option("cardio_duration")
            await expect(page).to_have_url(
                re.compile(r"/progress/workouts\?.*metric=cardio_duration")
            )
            await expect(
                page.get_by_role("cell", name="17:00", exact=True)
            ).to_be_visible()
            await expect(
                page.get_by_role("cell", name="Unknown", exact=True)
            ).to_be_visible()
            await expect(
                page.get_by_role("cell", name="60 min", exact=True).first
            ).to_be_visible()
            point = page.locator("svg a").filter(has_text="17:00")
            await expect(point).to_have_count(1)
            await point.click()
            await expect(page).to_have_url(f"{base_url}/sessions/{session_id}")
            await expect(page.get_by_text("1.25 km", exact=True).last).to_be_visible()

            bounds = f"start={day.date()}&end={day.date()}"
            await page.goto(
                f"{base_url}/progress/programs?program_id={program_id}&range=custom&{bounds}"
            )
            await page.locator('select[name="metric"]').select_option("cardio_distance")
            await expect(page).to_have_url(
                re.compile(
                    r"/progress/programs\?.*range=custom.*metric=cardio_distance"
                )
            )
            await expect(
                page.get_by_role("cell", name="1.25 km", exact=True)
            ).to_be_visible()
            await expect(page.get_by_role("row")).to_have_count(2)
            await page.get_by_role(
                "link", name=re.compile(r"Week of .*: 1\.25 km, 1 session")
            ).click()
            await expect(
                page.get_by_role("heading", name=re.compile("Sessions ·"))
            ).to_be_in_viewport()
            await page.get_by_role("link", name="Browser Test Workout").click()
            await expect(page).to_have_url(f"{base_url}/sessions/{session_id}")
        finally:
            await browser.close()
