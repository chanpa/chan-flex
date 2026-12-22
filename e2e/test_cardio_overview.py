from datetime import datetime, timezone

import pytest
from browser_helpers import confirm_finish, discard_workout, start_workout
from playwright.async_api import expect
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.db.models import Exercise, Workout, WorkoutExercise
from app.services.timezones import local_datetime

pytestmark = pytest.mark.asyncio(loop_scope="session")


async def test_cardio_only_finish_updates_dashboard_and_overview(browser, browser_app):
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
    await discard_workout(page)
    await expect(page).to_have_url(f"{base_url}/sessions")
    await page.goto(f"{base_url}/programs/{program_id}/workouts/{workout_id}")
    await start_workout(page.get_by_role("button", name="Start"))
    session_url = page.url
    # Preview the same round-to-even rates as the saved result.
    await page.get_by_label("Minutes", exact=True).fill("10")
    await page.get_by_label("Seconds", exact=True).fill("01")
    await page.get_by_label("Distance").fill("2")
    await expect(page.get_by_text("05:00 min/km · 12.0 km/h")).to_be_visible()
    await page.get_by_label("Seconds", exact=True).fill("")
    await page.get_by_label("Minutes", exact=True).fill("15")
    await page.get_by_label("Distance").fill("1.3125")
    await expect(page.get_by_text("11:26 min/km · 5.2 km/h")).to_be_visible()
    await page.get_by_label("Distance").fill("1.25")
    await page.get_by_text("More details").click()
    await page.get_by_label("Calories").fill("0")
    await page.get_by_role("button", name="Save effort").click()
    await expect(
        page.get_by_role("heading", name="All exercises logged")
    ).to_be_visible()
    await page.locator("#last-result").click()
    edit = page.get_by_role("dialog", name="Edit cardio")
    await expect(edit.get_by_label("Minutes", exact=True)).to_have_value("15")
    await expect(edit.get_by_label("Calories")).to_have_value("0")
    await expect(edit.get_by_text("12:00 min/km · 5.0 km/h")).to_be_visible()
    await page.keyboard.press("Escape")
    await confirm_finish(page)
    await expect(page.get_by_role("region", name="Session totals")).to_be_visible()
    await expect(page.get_by_role("button", name="Edit result")).to_have_count(0)
    day = local_datetime(datetime.now(timezone.utc), "Europe/Helsinki").date()
    count = 2 if day.isoformat() == browser_app["current_session_local_date"] else 1
    title = f"{day.strftime('%A, %B %-d, %Y')}: {count} {'sessions' if count == 2 else 'session'}"
    await page.goto(base_url)
    calendar = page.get_by_role("link", name="View Progress activity")
    await calendar.click()
    await expect(
        page.locator(".activity-calendar title").filter(has_text=title)
    ).to_have_count(1)
    duration = page.get_by_role("article", name="Cardio duration")
    await expect(duration.get_by_role("button")).to_have_text("15 min")
    await expect(page.get_by_role("article", name="Cardio distance")).to_contain_text(
        "1.25 km"
    )
    await expect(page.get_by_role("article", name="Cardio calories")).to_contain_text(
        "0 kcal"
    )
    await page.get_by_role("link", name=f"{title}. View sessions").click()
    focus = page.locator("#focused-sessions")
    await expect(focus.get_by_role("heading", level=2)).to_have_accessible_name(
        f"Sessions on {day.strftime('%b %-d, %Y')}"
    )
    await expect(focus.get_by_role("link", name="Cardio Walk")).to_contain_text(
        "1.25 km"
    )
    await focus.get_by_role("link", name="Cardio Walk").click()
    await expect(page).to_have_url(session_url)
    await expect(
        page.get_by_role("definition").filter(has_text="1.25 km")
    ).to_be_visible()
