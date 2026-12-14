from datetime import datetime, timezone

from playwright.async_api import async_playwright, expect
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.db.models import Exercise, Workout, WorkoutExercise
from app.services.timezones import local_datetime


async def test_cardio_only_finish_updates_dashboard_and_overview(browser_app):
    base_url = browser_app["base_url"]
    program_id = browser_app["program_id"]
    engine = create_engine(browser_app["database_url"])
    with Session(engine) as db:
        exercise = db.scalar(
            select(Exercise).where(Exercise.name == "Planning Outdoor Walk")
        )
        workout = Workout(program_id=program_id, name="Cardio Walk", day_number=2)
        db.add(workout)
        db.flush()
        db.add(
            WorkoutExercise(
                workout_id=workout.id,
                exercise_id=exercise.id,
                position=1,
                sets=None,
                reps=None,
                targets={"duration": 900},
            )
        )
        workout_id = workout.id
        db.commit()
    engine.dispose()

    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
            context = await browser.new_context()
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
            await page.goto(f"{base_url}/sessions/{browser_app['active_session_id']}")
            page.once("dialog", lambda dialog: dialog.accept())
            await page.get_by_role("button", name="Abandon").click()
            await expect(page).to_have_url(f"{base_url}/sessions")
            await page.goto(f"{base_url}/programs/{program_id}/workouts/{workout_id}")
            await page.get_by_role("button", name="Start").click()
            session_url = page.url
            await page.get_by_label("Duration").fill("00:15:00")
            await page.get_by_label("Distance").fill("1.25")
            await page.get_by_text("More details").click()
            await page.get_by_label("Calories").fill("0")
            await page.get_by_role("button", name="Complete cardio").click()
            await expect(page.get_by_role("button", name="Edit result")).to_be_visible()
            page.once("dialog", lambda dialog: dialog.accept())
            await page.get_by_role("button", name="Finish Workout").last.click()
            await expect(page.get_by_role("button", name="Edit result")).to_have_count(
                0
            )
            day = local_datetime(datetime.now(timezone.utc), "Europe/Helsinki").date()
            count = (
                2 if day.isoformat() == browser_app["current_session_local_date"] else 1
            )
            title = f"{day.strftime('%A, %B %-d, %Y')}: {count} {'sessions' if count == 2 else 'session'}"

            await page.goto(base_url)
            calendar = page.get_by_role("link", name="View Progress activity")
            await expect(
                calendar.locator("title").filter(has_text=title)
            ).to_have_count(1)
            await calendar.click()
            await expect(
                page.get_by_role("article", name="Cardio duration")
            ).to_contain_text("15:00")
            await expect(
                page.get_by_role("article", name="Cardio distance")
            ).to_contain_text("1.25 km")
            await expect(
                page.get_by_role("article", name="Cardio calories")
            ).to_contain_text("0 kcal")
            await page.get_by_role("link", name=f"{title}. View sessions").click()
            focus = page.locator("#focused-sessions")
            await expect(focus.get_by_role("heading")).to_have_text(
                f"Sessions on {day.strftime('%b %-d, %Y')}"
            )
            await focus.get_by_role("link", name="Cardio Walk").click()
            await expect(page).to_have_url(session_url)
            await expect(
                page.get_by_role("definition").filter(has_text="1.25 km")
            ).to_be_visible()
        finally:
            await browser.close()
