import re
from datetime import datetime

import pytest
from playwright.async_api import expect
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.db.models import (
    CardioResult,
    Exercise,
    Program,
    ProgramRun,
    WorkoutExercise,
    WorkoutSession,
)

pytestmark = pytest.mark.asyncio(loop_scope="session")


async def test_cardio_workout_and_program_progress_filters_and_drills_into_session(
    browser,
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
        program = db.get(Program, program_id)
        program.is_archived = True
        other = Program(user_id=program.user_id, name="Other Program")
        earlier = ProgramRun(
            program_id=program_id, started_on=attempt.started_at, is_closed=True
        )
        latest = ProgramRun(
            program_id=program_id,
            started_on=attempt.started_at,
            paused_on=attempt.finished_at.date(),
        )
        db.add_all([other, earlier, latest])
        db.flush()
        other_id, latest_id, earlier_id = other.id, latest.id, earlier.id
        attempt.program_run_id = latest_id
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
    for width in (390, 1280):
        context = await browser.new_context(
            viewport={"width": width, "height": 844},
            has_touch=width == 390,
            is_mobile=width == 390,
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
        point = page.locator("svg a").filter(has_text="17:00")
        await expect(point).to_be_in_viewport()
        await page.get_by_role("link", name="Show table", exact=True).click()
        await expect(page.get_by_role("cell", name="17:00", exact=True)).to_be_visible()
        await expect(
            page.get_by_role("cell", name="Unknown", exact=True)
        ).to_be_visible()
        await expect(
            page.get_by_role("cell", name="60 min", exact=True).first
        ).to_be_visible()
        await expect(point).to_have_count(1)
        totals = page.get_by_role("region", name="Recorded totals")
        await expect(totals).to_contain_text("17:00")
        await expect(totals).to_contain_text("0 kcal")
        scope = page.url.split("#")[0]
        await point.click()
        panel = page.locator("#attempt-details")
        await expect(panel).to_be_in_viewport()
        await expect(panel).to_contain_text("17:00")
        await panel.get_by_role("link").click()
        await expect(page).to_have_url(f"{base_url}/sessions/{session_id}")
        await page.get_by_role("button", name="Show all", exact=True).click()
        await expect(
            page.locator("details").get_by_text("1.25 km", exact=True)
        ).to_be_visible()
        await page.go_back()
        await expect(page).to_have_url(f"{scope}#attempt-{session_id}")
        await expect(panel).to_contain_text("17:00")
        await panel.get_by_role("button", name="Previous attempt").click()
        await expect(panel).to_contain_text("Unknown")
        await expect(
            panel.get_by_role("button", name="Previous attempt")
        ).to_be_disabled()
        await page.get_by_role("link", name="Show table", exact=True).click()
        await expect(page.get_by_text("First attempt", exact=True)).to_be_visible()
        bounds = f"start={day.date()}&end={day.date()}"
        await page.goto(
            f"{base_url}/progress/programs?program_id={program_id}&range=custom&{bounds}"
        )
        runs = page.locator('select[name="run_id"]')
        await expect(runs).to_have_value("")
        labels = await runs.locator("option").all_text_contents()
        assert len(set(labels)) == 3
        if width == 390:
            await page.get_by_role("button", name="Filter", exact=True).tap()
        await runs.select_option(earlier_id)
        await expect(
            page.get_by_text("No qualifying Finished Sessions", exact=False)
        ).to_be_visible()
        await expect(page.locator("#progress-view.htmx-settling")).to_have_count(0)
        await runs.select_option(latest_id)
        await expect(page).to_have_url(re.compile(f"run_id={latest_id}"))
        await expect(page.locator("#progress-view.htmx-settling")).to_have_count(0)
        await page.locator('select[name="metric"]').select_option("cardio_distance")
        await expect(page).to_have_url(
            re.compile(r"/progress/programs\?.*range=custom.*metric=cardio_distance")
        )
        await page.get_by_role("link", name="Show table", exact=True).click()
        await expect(
            page.get_by_role("cell", name="1.25 km", exact=True)
        ).to_be_visible()
        await expect(totals).to_contain_text("1.25 km")
        await expect(page.get_by_role("row")).to_have_count(2)
        await expect(
            page.get_by_role("link", name="View sessions", exact=True)
        ).to_have_attribute("href", re.compile(f"run_id={latest_id}"))
        await page.get_by_role(
            "link", name=re.compile(r"Week of .*: 1\.25 km, 1 session")
        ).click()
        date_heading = page.locator("#focused-sessions").get_by_role("heading", level=2)
        await expect(date_heading).to_have_text(day.strftime("%-d %b %Y"))
        await expect(date_heading).to_be_in_viewport()
        await expect(page).to_have_url(re.compile(f"run_id={latest_id}"))
        await (
            page.locator("#focused-sessions")
            .get_by_role("link", name="Browser Test Workout")
            .click()
        )
        await expect(page).to_have_url(f"{base_url}/sessions/{session_id}")
        await page.go_back()
        await expect(runs).to_have_value(latest_id)
        await expect(runs.locator("option:checked")).to_contain_text("Paused")
        await page.get_by_role("link", name="Show table", exact=True).click()
        await expect(page.locator("tr[aria-current]")).to_contain_text("1.25 km")
        await expect(page.locator("svg a[aria-current]")).to_have_count(1)
        await page.get_by_label("Date range").select_option("4w")
        await expect(page).to_have_url(re.compile("range=4w"))
        await (
            page.locator("#recent-sessions")
            .get_by_role("button", name="Sessions")
            .click()
        )
        history = page.get_by_role("dialog", name="Session history")
        await expect(history.get_by_role("link")).to_have_attribute(
            "href", f"/sessions/{session_id}"
        )
        await expect(history).to_contain_text("1.25 km")
        await history.get_by_role("button", name="Close").click()
        await expect(history).to_be_hidden()
        await page.locator(".frequency-chart a").last.click()
        panel = page.locator("#focused-sessions")
        await expect(panel).to_contain_text("Cardio distance · 1.25 km")
        await expect(panel.get_by_role("button", name="Next date")).to_be_disabled()
        await panel.get_by_role("button", name="Previous date").click()
        await expect(panel).to_contain_text("No qualifying sessions")
        await expect(runs).to_have_value(latest_id)
        await panel.get_by_role("button", name="Next date").click()
        await expect(panel.get_by_role("link")).to_have_attribute(
            "href", f"/sessions/{session_id}"
        )
        await expect(runs).to_have_value(latest_id)
        await expect(panel).to_be_focused()
        empty_week = page.locator(".frequency-chart a").first
        if width == 390:
            await empty_week.tap()
        else:
            await empty_week.press("Enter")
        await expect(page.locator("#focused-sessions")).to_contain_text(
            "No qualifying sessions"
        )
        await expect(page.locator("tr[aria-current]")).to_have_count(0)
        await expect(page.locator("svg a[aria-current]")).to_have_count(1)
        await page.locator('select[name="program_id"]').select_option(other_id)
        await expect(page).to_have_url(re.compile(f"program_id={other_id}"))
        await expect(runs).to_have_value("")
        await context.close()
