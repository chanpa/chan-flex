import re
from datetime import datetime, timedelta, timezone

import pytest
from playwright.async_api import async_playwright, expect
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db.models import (
    CardioResult,
    Exercise,
    Program,
    WorkoutExercise,
    WorkoutSession,
)
from app.db.models.exercise import ActivityType, ExerciseType


@pytest.fixture(scope="module")
def cardio_history(browser_app):
    engine = create_engine(browser_app["database_url"])
    now = datetime.now(timezone.utc)
    with Session(engine) as db:
        finished = WorkoutSession(
            user_id=db.get(Program, browser_app["program_id"]).user_id,
            workout_id=browser_app["workout_id"],
            started_at=now - timedelta(hours=1),
            finished_at=now,
        )
        swim = Exercise(
            name="Pool Swim",
            exercise_type=ExerciseType.CARDIO,
            activity_type=ActivityType.SWIMMING,
        )
        row = Exercise(
            name="Indoor Row",
            exercise_type=ExerciseType.CARDIO,
            activity_type=ActivityType.ROWING,
        )
        db.add_all([finished, swim, row])
        db.flush()
        snapshots = []
        for position, (exercise, duration, distance) in enumerate(
            [(swim, 120, 100), (swim, 360, 200), (row, 240, 1000)], 3
        ):
            occurrence = WorkoutExercise(
                exercise_id=exercise.id,
                workout_id=finished.workout_id,
                position=position,
                targets={"duration": 120},
            )
            db.add(occurrence)
            db.flush()
            snapshots.append(
                {
                    "exercise_id": exercise.id,
                    "exercise_type": "cardio",
                    "workout_exercise_id": occurrence.id,
                    "activity_type": exercise.activity_type.value,
                    "position": position,
                    "supported_measurements": ["duration", "distance", "calories"],
                    "measurement_units": {"duration": "hh:mm:ss", "distance": "m"},
                    "targets": occurrence.targets,
                }
            )
            db.add(
                CardioResult(
                    session_id=finished.id,
                    workout_exercise_id=occurrence.id,
                    duration_seconds=duration,
                    measurements={"distance": distance},
                    completed_at=now,
                )
            )
        finished.prescription = snapshots
        baseline = WorkoutSession(
            user_id=finished.user_id,
            workout_id=finished.workout_id,
            started_at=finished.started_at - timedelta(days=1),
            finished_at=finished.finished_at - timedelta(days=1),
            prescription=snapshots[:2],
        )
        db.add(baseline)
        db.flush()
        db.add_all(
            [
                CardioResult(
                    session_id=baseline.id,
                    workout_exercise_id=snapshot["workout_exercise_id"],
                    duration_seconds=duration,
                    measurements={"distance": distance},
                    completed_at=baseline.finished_at,
                )
                for snapshot, duration, distance in (
                    (snapshots[0], 150, 100),
                    (snapshots[1], 500, 250),
                )
            ]
        )
        session_id = finished.id
        db.commit()
    engine.dispose()
    return session_id


@pytest.mark.parametrize("width", [390, 1280], ids=["mobile", "desktop"])
async def test_cardio_exercise_chart_selection_and_drilldown(
    browser_app, cardio_history, width
):
    base_url = browser_app["base_url"]
    mobile = width == 390
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
            context = await browser.new_context(
                viewport={"width": width, "height": 844},
                has_touch=mobile,
                is_mobile=mobile,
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
            await page.goto(f"{base_url}/progress/exercises")
            await page.get_by_role("link", name="Pool Swim").click()
            metric = page.get_by_label("Exercise chart metric")
            await expect(metric.locator("option")).to_have_text(
                ["Duration", "Distance", "Average pace", "Average speed"]
            )
            await expect(metric).to_have_value("pace")
            chart = page.get_by_role("group", name="Average pace chart", exact=True)
            line, markers = await chart.evaluate(
                """chart => [
                    Array.from(chart.querySelector("polyline").points, point => [point.x, point.y]),
                    Array.from(chart.querySelectorAll('circle[r="5"]'), marker => [
                        marker.cx.baseVal.value, marker.cy.baseVal.value,
                    ]),
                ]"""
            )
            assert len(markers) == 2
            assert line == markers
            await expect(page.locator("#progress-view.htmx-settling")).to_have_count(0)
            await metric.select_option("distance")
            await expect(
                page.get_by_role("link", name=re.compile(r"300 m\..*efforts"))
            ).to_be_visible()
            await expect(page.locator("#progress-view.htmx-settling")).to_have_count(0)
            await metric.select_option("pace")
            await expect(page).to_have_url(re.compile(r"metric=pace"))
            await expect(page.locator("#progress-view.htmx-settling")).to_have_count(0)
            program_id = browser_app["program_id"]
            workout_id = browser_app["workout_id"]
            await page.get_by_role(
                "combobox", name="Program", exact=True
            ).select_option(program_id)
            await expect(page).to_have_url(re.compile(f"program_id={program_id}"))
            await expect(page.locator("#progress-view.htmx-settling")).to_have_count(0)
            await page.get_by_role(
                "combobox", name="Workout", exact=True
            ).select_option(workout_id)
            await expect(page).to_have_url(re.compile(f"workout_id={workout_id}"))
            await expect(metric).to_have_value("pace")
            point = page.get_by_role(
                "link", name=re.compile(r"2:40 min\/100m\..*Inspect recorded efforts")
            )
            if mobile:
                await point.tap()
            else:
                await point.focus()
                await expect(
                    page.get_by_role(
                        "group", name="Average pace chart", exact=True
                    ).get_by_text("2:40 min/100m", exact=True)
                ).to_be_visible()
                await point.press("Enter")
            await expect(page).to_have_url(re.compile(r"#efforts-"))
            efforts = page.get_by_role("region", name="Recorded efforts").and_(
                page.locator(f"#efforts-{cardio_history}")
            )
            await expect(
                efforts.get_by_text("Distance: 100 m", exact=True)
            ).to_be_in_viewport()
            await expect(
                efforts.get_by_text("Distance: 200 m", exact=True)
            ).to_be_visible()
            await expect(
                efforts.get_by_text("Distance: 1000 m", exact=True)
            ).to_have_count(0)
            await efforts.get_by_role("link", name="Open Finished Session").click()
            await expect(page).to_have_url(f"{base_url}/sessions/{cardio_history}")

            await page.goto(f"{base_url}/progress/exercises")
            await page.get_by_role("link", name="Indoor Row").click()
            await metric.select_option("pace")
            await expect(
                page.get_by_role("link", name="2:00 min/500m. Inspect recorded efforts")
            ).to_be_visible()
        finally:
            await browser.close()


@pytest.mark.parametrize("width", [390, 1280], ids=["mobile", "desktop"])
async def test_cardio_milestone_across_exercise_overview_and_finished_session(
    browser_app, cardio_history, width
):
    base_url = browser_app["base_url"]
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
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
            await page.goto(f"{base_url}/progress/exercises")
            await page.get_by_role("link", name="Pool Swim").click()
            await expect(
                page.get_by_role("group", name="Average pace chart", exact=True)
            ).to_be_visible()
            await expect(page.locator("#progress-view.htmx-settling")).to_have_count(0)
            await page.get_by_label("Exercise chart metric").select_option("duration")
            await expect(page.locator("#progress-view.htmx-settling")).to_have_count(0)
            await expect(
                page.get_by_role("group", name="Duration chart", exact=True)
            ).to_be_visible()
            marker = page.get_by_role(
                "link",
                name=re.compile(r"8:00.*Fastest 100 m: 120 s.*previous best 150 s"),
            )
            await expect(marker.get_by_text("★")).to_be_visible(timeout=2000)
            if width == 390:
                await marker.tap()
            else:
                await marker.focus()
                await marker.press("Enter")
            await expect(page).to_have_url(re.compile(rf"#efforts-{cardio_history}$"))
            efforts = page.get_by_role("region", name="Recorded efforts").filter(
                has_text="Fastest 100 m: 120 s"
            )
            await expect(
                efforts.get_by_text("Fastest 100 m: 120 s", exact=False)
            ).to_be_visible()
            await efforts.get_by_role("link", name="Open Finished Session").click()
            badges = page.get_by_role(
                "list", name="Personal records earned in this Finished Session"
            )
            await expect(badges).to_have_count(1)
            await expect(badges).to_contain_text(
                re.compile(
                    r"Fastest 100 m:\s*120\s*s\s*\(\+30\s*s;\s*previous best\s*150\s*s"
                )
            )

            await page.goto(f"{base_url}/progress")
            achievement = (
                page.get_by_role("list", name="Recent personal records")
                .get_by_role("listitem")
                .filter(has_text="Fastest 100 m record: 120 s")
            )
            await expect(achievement).to_contain_text("+30 s; previous best 150 s")
            await expect(achievement.get_by_role("link")).to_have_attribute(
                "href", f"/sessions/{cardio_history}"
            )
        finally:
            await browser.close()
