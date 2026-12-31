import re
from datetime import datetime, timedelta, timezone

import pytest
from browser_helpers import jump_to, signed_in_page
from jinja2 import ChoiceLoader, DictLoader
from playwright.async_api import expect
from progress_helpers import select_exercise_metric
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from ui_probe import MEASUREMENT_SUFFIX

from app.db.models import (
    CardioResult,
    Exercise,
    Program,
    WorkoutExercise,
    WorkoutSession,
)
from app.db.models.exercise import ActivityType, ExerciseType
from app.frontend import templates

pytestmark = pytest.mark.asyncio(loop_scope="session")


@pytest.fixture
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
                    notes=f"Lap {position}",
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


async def choose_exercise(page, name):
    await page.get_by_role("button", name="Choose exercise").click()
    await page.get_by_role("dialog").get_by_role("button", name=name).click()
    await expect(page.get_by_role("heading", name=name, exact=True)).to_be_visible()
    await expect(page.locator("#progress-view.htmx-settling")).to_have_count(0)


@pytest.mark.parametrize("width", [390, 1280])
async def test_progress_record_dialog(browser, browser_app, cardio_history, width):
    page = await signed_in_page(browser, browser_app, width)
    await page.goto(browser_app["base_url"] + "/progress?range=all")
    recent = page.get_by_role("region", name="Recent records")
    await expect(recent.locator("ul .record-gold").first).to_be_visible()
    opener = recent.get_by_role("button", name=re.compile(r"All \d+"))
    await opener.press("Enter")
    dialog = page.get_by_role("dialog", name="Personal records")
    await expect(dialog.get_by_role("button", name="Close")).to_be_focused()
    await expect(
        dialog.locator(f'a[href="/sessions/{cardio_history}"]').first
    ).to_be_visible()
    await expect(dialog.locator(".record-gold").first).to_have_css(
        "display", "none" if width == 390 else "grid"
    )
    await page.keyboard.press("Escape")
    await expect(opener).to_be_focused()
    await page.close()


@pytest.mark.parametrize("width", [390, 1280], ids=["mobile", "desktop"])
async def test_cardio_exercise_chart_selection_and_drilldown(
    browser, browser_app, cardio_history, width
):
    base_url = browser_app["base_url"]
    mobile = width == 390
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
    await choose_exercise(page, "Pool Swim")
    metric = page.get_by_label("Exercise chart metric")
    await expect(metric.locator("option")).to_have_text(
        ["Duration", "Distance", "Average pace", "Average speed"]
    )
    await expect(metric).to_have_value("pace")
    chart = page.get_by_role("group", name="Average pace chart", exact=True)
    await expect(chart).to_contain_text("Lower pace is faster")
    line, markers = await chart.evaluate(
        """chart => [
                    Array.from(chart.querySelector("polyline").points, point => [point.x, point.y]),
                    Array.from(chart.querySelectorAll('a > g[transform]'), marker => {
                        const {e, f} = marker.transform.baseVal.getItem(0).matrix;
                        return [e, f];
                    }),
                ]"""
    )
    assert len(markers) == 2
    assert line == markers
    await select_exercise_metric(page, "distance", "Distance chart")
    await expect(
        page.get_by_role("link", name=re.compile(r"300 m\..*efforts"))
    ).to_be_visible()
    await select_exercise_metric(page, "pace", "Average pace chart")
    await expect(page).to_have_url(re.compile(r"metric=pace"))
    program_id = browser_app["program_id"]
    workout_id = browser_app["workout_id"]
    if mobile:
        await page.get_by_role("button", name="Filter", exact=True).tap()
    await page.get_by_role("combobox", name="Program", exact=True).select_option(
        program_id
    )
    await expect(page).to_have_url(re.compile(f"program_id={program_id}"))
    await expect(page.locator("#progress-view.htmx-settling")).to_have_count(0)
    await page.get_by_role("combobox", name="Workout", exact=True).select_option(
        workout_id
    )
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
            page.locator(".progress-tip").filter(has_text="2:40 min/100m")
        ).to_be_visible()
        await point.press("Enter")
    await expect(page).to_have_url(re.compile(r"#efforts-"))
    efforts = page.locator("#attempt-details")
    await expect(efforts).to_be_focused()
    await expect(efforts).to_contain_text("Average pace · 2:40 min/100m")
    await expect(efforts.get_by_text("Distance: 100 m", exact=True)).to_be_in_viewport()
    await expect(efforts.get_by_text("Distance: 200 m", exact=True)).to_be_visible()
    await expect(efforts.get_by_text("Distance: 1000 m", exact=True)).to_have_count(0)
    await expect(efforts.locator(".attempt-note")).to_have_text(["Lap 3", "Lap 4"])
    selected = page.url
    await efforts.get_by_role("link").click()
    await expect(page).to_have_url(f"{base_url}/sessions/{cardio_history}")
    await page.go_back()
    await expect(page).to_have_url(selected)
    await expect(page.get_by_role("navigation", name="Progress views")).to_be_visible()
    await expect(efforts).to_be_in_viewport()
    await expect(point).to_have_attribute("aria-current", "true")
    await expect(efforts.locator(".attempt-note")).to_have_text(["Lap 3", "Lap 4"])
    await expect(efforts).to_contain_text("Average pace · 2:40 min/100m")
    await page.get_by_role("link", name="Show table", exact=True).click()
    row = page.get_by_role("row").filter(has_text="Lap 3")
    await expect(row).to_be_visible()
    await expect(row).to_contain_text("2:40 min/100m")
    date = await row.get_by_role("rowheader").inner_text()
    await expect(point).to_have_attribute("aria-label", re.compile(re.escape(date)))
    await expect(row.get_by_role("rowheader").get_by_role("link")).to_have_attribute(
        "href", f"/sessions/{cardio_history}"
    )
    await expect(metric).to_have_value("pace")
    await page.goto(f"{base_url}/progress/exercises")
    await choose_exercise(page, "Indoor Row")
    await select_exercise_metric(page, "pace", "Average pace chart")
    await expect(
        page.get_by_role("link", name="2:00 min/500m. Inspect recorded efforts")
    ).to_be_visible()


@pytest.mark.parametrize("width", [390, 1280], ids=["mobile", "desktop"])
async def test_cardio_milestone_across_exercise_overview_and_finished_session(
    browser, browser_app, cardio_history, width
):
    base_url = browser_app["base_url"]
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
    await choose_exercise(page, "Pool Swim")
    await expect(
        page.get_by_role("group", name="Average pace chart", exact=True)
    ).to_be_visible()
    await select_exercise_metric(page, "duration", "Duration chart")
    marker = page.get_by_role(
        "link",
        name=re.compile(r"8:00.*Fastest 100 m: 120 s.*previous best 150 s"),
    )
    await expect(marker.locator("polygon.record-gold")).to_be_visible()
    await expect(marker.locator('circle[r="5"]')).to_have_count(0)
    tooltip = await marker.locator("title").text_content()
    assert tooltip == " ".join(tooltip.split()) and "Personal record" in tooltip
    if width == 390:
        await marker.tap()
    else:
        await marker.focus()
        await marker.press("Enter")
    await expect(page).to_have_url(re.compile(rf"#efforts-{cardio_history}$"))
    efforts = page.locator("#attempt-details")
    award = efforts.get_by_role("listitem", name="Fastest 100 m record: 120 s")
    await expect(award).to_be_visible()
    await expect(award).to_contain_text("Previous 150 s")
    await expect(award).to_contain_text("+30 s")
    await efforts.get_by_role("link").click()
    badges = page.get_by_role(
        "list", name="Personal records earned in this Finished Session"
    )
    await expect(badges).to_have_count(1)
    await expect(badges).to_contain_text(
        re.compile(r"Fastest 100 m:\s*120\s*s\s*\(\+30\s*s;\s*previous best\s*150\s*s")
    )
    await page.locator(".report-records a").filter(has_text="Fastest 100 m").click()
    await expect(page.get_by_label("Exercise chart metric")).to_have_value("duration")
    await expect(marker.locator("polygon.record-gold")).to_be_visible()
    await page.get_by_role("link", name="Back to Finished Session").click()
    await expect(page).to_have_url(f"{base_url}/sessions/{cardio_history}")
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


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [390, 1280])
async def test_saved_result_propagation(
    browser, browser_app, cardio_history, width, theme, monkeypatch
):
    """Trace both recorded and legacy Cardio through results and Progress."""
    base = browser_app["base_url"]
    page = await signed_in_page(browser, browser_app, width)
    await page.add_init_script(f"localStorage.setItem('theme','{theme}')")
    active_id = browser_app["active_session_id"]
    with Session(create_engine(browser_app["database_url"])) as db:
        active = db.get(WorkoutSession, active_id)
        finished = db.get(WorkoutSession, cardio_history)
        swim, _, row = finished.prescription
        active.prescription = [*active.prescription, swim]
        # An older row has a result but no captured target or distance unit.
        for snapshot in (swim, row):
            db.add(
                CardioResult(
                    session_id=active_id,
                    workout_exercise_id=snapshot["workout_exercise_id"],
                    duration_seconds=180,
                    measurements={"distance": 75},
                    completed_at=active.started_at,
                )
            )
        db.commit()

    async def visit(owner=None):
        mark = "★" if owner == "sessions/_cardio.html" else ""
        record = "★" if owner == "progress/_record.html" else ""
        total = "★" if owner == "sessions/_report.html" else ""
        await page.goto(f"{base}/sessions/{active_id}")
        for snapshot, editable in [(swim, True), (row, False)]:
            card = page.locator("#exercise-" + snapshot["workout_exercise_id"])
            await jump_to(card)
            values = card.get_by_role("definition")
            await expect(values.nth(0)).to_have_text("3:00" + mark)
            distance = "75 m" if editable else "75"
            await expect(values.nth(1)).to_have_text(distance + mark)
            for value in await values.all():
                assert (await value.inner_text()).endswith("★") == bool(mark)
            await expect(card).to_contain_text("Recorded result" + mark)
            if not editable:
                await expect(card.get_by_text("Targets")).to_have_count(0)
        await page.goto(f"{base}/sessions/{cardio_history}")
        await page.get_by_role("button", name="Show all").press("Enter")
        results = page.locator(".report-exercise")
        await expect(results).to_have_count(3)
        for i, distance in enumerate(("100 m", "200 m", "1000 m")):
            result = results.filter(has_text=f"Lap {i + 3}")
            await expect(result).to_contain_text("Recorded result" + mark)
            values = result.get_by_role("definition")
            await expect(values.first).to_have_text("2:00" + mark)
            await expect(values.nth(2)).to_have_text(distance + mark)
            for value in await values.all():
                assert (await value.inner_text()).endswith("★") == bool(mark)
            await expect(result).to_contain_text("Targets" + mark)
        await expect(page.locator(".report-awards")).to_contain_text(
            "Fastest 100 m" + record + ":"
        )
        await expect(page.get_by_role("region", name="Session totals")).to_contain_text(
            "Cardio duration" + total
        )
        await expect(page.get_by_role("heading", level=1)).to_have_text(
            "Browser Test Workout"
        )
        await page.locator(".report-records a").filter(has_text="Fastest 100 m").click()
        winner = page.locator("[data-trend-panel] svg a").filter(
            has_text="Fastest 100 m"
        )
        await expect(winner).to_have_accessible_name(
            re.compile("Fastest 100 m" + record + ":")
        )
        await expect(winner.locator("title")).to_contain_text(
            "Fastest 100 m" + record + ":"
        )
        return await page.get_by_role(
            "link", name="Back to Finished Session"
        ).get_attribute("href")

    assert await visit() == f"/sessions/{cardio_history}"
    loader = templates.env.loader
    for owner, changes in {
        "sessions/_cardio.html": {
            **MEASUREMENT_SUFFIX,
            "Targets</h3>": "Targets★</h3>",
            "Recorded result</h3>": "Recorded result★</h3>",
        },
        "progress/_record.html": {"{{ record.label }}": "{{ record.label }}★"},
        "sessions/_report.html": {"{{ label }}": "{{ label }}★"},
    }.items():
        source, _, _ = loader.get_source(templates.env, owner)
        for token, change in changes.items():
            assert source.count(token) == 1
            source = source.replace(token, change)
        with monkeypatch.context() as patch:
            overlay = ChoiceLoader([DictLoader({owner: source}), loader])
            patch.setattr(templates, "env", templates.env.overlay(loader=overlay))
            assert await visit(owner) == f"/sessions/{cardio_history}"
    assert await visit() == f"/sessions/{cardio_history}"
