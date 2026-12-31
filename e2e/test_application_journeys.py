import asyncio
import base64
import json
import re
from datetime import datetime, timedelta
from urllib.parse import parse_qs, urlparse

import pytest
from browser_helpers import (
    confirm_program_action,
    confirm_finish,
    discard_workout,
    jump_to,
    reorder_workout,
    review_workout,
    signed_in_page,
    start_workout,
)
from itsdangerous import TimestampSigner
from playwright.async_api import expect
from progress_helpers import select_exercise_metric
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.db.models import (
    CardioResult,
    Exercise,
    ExerciseMuscle,
    Program,
    SessionSet,
    User,
    Workout,
    WorkoutExercise,
    WorkoutSession,
)
from app.db.models.exercise import (
    ActivityType,
    Equipment,
    ExerciseCategory,
    ExerciseType,
    MuscleGroup,
    MuscleRole,
)

pytestmark = pytest.mark.asyncio(loop_scope="session")


async def open_account_theme_switch(page):
    menu = page.locator("details.account-menu")
    if not await menu.evaluate("element => element.open"):
        await menu.locator("summary").click()
    return page.locator("#theme-toggle")


async def test_filter_session_history_and_return(browser, browser_app):
    page = await browser.new_page(viewport={"width": 390, "height": 844})
    url = browser_app["base_url"]
    await page.context.add_cookies(
        [{"name": "session", "value": browser_app["session_cookie"], "url": url}]
    )
    engine = create_engine(browser_app["database_url"])
    with Session(engine) as db:
        current = db.get(WorkoutSession, browser_app["current_session_id"])
        next(row for row in current.sets if row.weight_kg == 62).notes = "steady tempo"
        db.commit()
    engine.dispose()
    await page.goto(url + "/sessions")
    search = page.get_by_role("searchbox", name="Search session history")
    await expect(search).to_be_visible()
    await page.get_by_role("button", name="Finished", exact=True).click()
    await search.fill("playwright back squat")
    row = page.get_by_role("main").get_by_role("link", name="Browser Test Workout")
    await expect(row).to_have_count(1)
    await search.fill("")
    await page.get_by_role("button", name="Records", exact=True).click()
    await expect(row).to_have_count(1)
    await expect(page.get_by_text("1 session", exact=True)).to_be_visible()
    await expect(row).to_contain_text(re.compile(r"[1-9]\d*\s*personal\s+records?"))
    await page.get_by_role("button", name="Finished", exact=True).click()
    await search.fill("steady tempo")
    await expect(row).to_have_count(1)
    await search.fill("missing workout")
    await expect(page.get_by_text("No matching sessions")).to_be_visible()
    await page.get_by_role("button", name="Clear filters").press("Enter")
    await expect(search).to_be_focused()
    await expect(search).to_have_value("")
    await expect(page.get_by_role("button", name="All", exact=True)).to_have_attribute(
        "aria-pressed", "true"
    )
    await page.get_by_role("button", name="Finished", exact=True).click()
    await search.fill("Browser Test Workout")
    await expect(row).to_have_count(2)
    date = browser_app["current_session_local_date"]
    await search.fill(date)
    await expect(row).to_have_count(1)
    await row.click()
    await expect(
        page.get_by_role("group", name="Strength totals").get_by_text(
            "682 kg", exact=True
        )
    ).to_be_visible()
    await expect(page.get_by_role("heading", name="Previous attempt")).to_be_visible()
    await expect(page.get_by_text("+202 kg", exact=True)).to_be_visible()
    await expect(page.get_by_role("heading", name="Next time")).to_be_visible()
    await expect(page.get_by_role("link", name="Workout progress")).to_have_attribute(
        "href", re.compile("/progress/workouts\\?workout_id=")
    )
    note = page.get_by_text("steady tempo", exact=True)
    await expect(note).to_be_visible()
    await expect(page.locator(".report-reps")).to_have_text("Total reps 11")
    await expect(page.locator(".report-reps")).to_be_visible()
    await expect(page.locator(".report-reps")).to_have_css("position", "static")
    # Both exercises in a short session start expanded.
    await expect(page.locator(".report-exercise details[open]")).to_have_count(2)
    toggle = page.get_by_label("Set results for Playwright Bench Press")
    await toggle.press("Enter")
    await expect(note).to_be_hidden()
    await page.get_by_role("button", name="Show all", exact=True).click()
    await expect(note).to_be_visible()
    await toggle.click(position={"x": 5, "y": 15})
    await toggle.press("Enter")
    await expect(note).to_be_visible()
    await page.get_by_role("button", name="Delete session", exact=True).click()
    delete = page.get_by_role("dialog", name="Delete session?")
    await expect(delete).to_contain_text("can’t be undone")
    await delete.get_by_role("button", name="Cancel").click()
    await expect(note).to_be_visible()
    await page.go_back()
    await expect(search).to_have_value(date)
    await expect(row).to_have_count(1)
    await expect(row).to_be_focused()
    await page.context.close()


async def test_session_filters_and_later_record(browser, browser_app):
    engine = create_engine(browser_app["database_url"])
    with Session(engine) as db:
        current = db.get(WorkoutSession, browser_app["current_session_id"])
        walk = db.scalar(select(Exercise).filter_by(name="Planning Outdoor Walk"))
        workout = Workout(library_user_id=current.user_id, name="Walk and lift")
        for position, exercise_id in enumerate(
            (walk.id, walk.id, browser_app["exercise_id"]), 1
        ):
            cardio = position < 3
            workout.exercises.append(
                WorkoutExercise(
                    exercise_id=exercise_id,
                    position=position,
                    sets=None if cardio else 1,
                    reps=None if cardio else 8,
                    targets={"duration": 120} if cardio else None,
                )
            )
        db.add(workout)
        db.flush()
        end = current.finished_at + timedelta(hours=2)
        warmup, cooldown, lift = workout.exercises
        mixed = WorkoutSession(
            user_id=current.user_id,
            workout_id=workout.id,
            started_at=end - timedelta(hours=1, minutes=11, seconds=50),
            finished_at=end,
            exercise_order=[warmup.id, cooldown.id, lift.id],
            cardio_results=[
                CardioResult(
                    workout_exercise_id=exercise.id,
                    duration_seconds=120,
                    measurements={},
                    completed_at=end - timedelta(minutes=offset),
                )
                for exercise, offset in ((warmup, 8), (cooldown, 5))
            ],
            sets=[
                SessionSet(
                    workout_exercise_id=lift.id,
                    set_number=1,
                    weight_kg=72.5,
                    reps_completed=8,
                    completed=True,
                    completed_at=end,
                )
            ],
        )
        db.add(mixed)
        db.commit()
        mixed_id = mixed.id
    engine.dispose()
    page = await signed_in_page(browser, browser_app, 390)
    await page.goto(browser_app["base_url"] + "/sessions")
    rows = page.locator(".session-history .history-attempt:visible")
    for label, count in (
        ("Programs", 3),
        ("Active", 1),
        ("Independent", 1),
        ("Cardio", 1),
    ):
        await page.get_by_role("button", name=label, exact=True).click()
        await expect(rows).to_have_count(count)
        if label == "Active":
            await expect(rows).to_have_attribute(
                "href", f"/sessions/{browser_app['active_session_id']}"
            )
        elif label != "Programs":
            if label == "Independent":
                query = page.get_by_role("searchbox", name="Search session history")
                await query.fill("Browser Test Program")
                await expect(rows).to_have_count(0)
                await query.fill("Walk and lift")
            await expect(rows).to_have_attribute("href", f"/sessions/{mixed_id}")
            await expect(rows).to_contain_text("1h 12m")
    await rows.click()
    results = page.locator(".report-exercise details")
    await expect(results).to_have_count(3)
    await expect(results.first).to_have_attribute("open", "")
    await expect(results.nth(1)).not_to_have_attribute("open", "")
    await expect(results.last).to_have_attribute("open", "")
    await expect(results.last.get_by_text("72.5 kg", exact=True)).to_be_visible()
    await expect(
        results.last.get_by_role("list", name="Personal records earned")
    ).to_be_visible()


async def test_session_history_shows_more_with_program_search(browser, browser_app):
    engine = create_engine(browser_app["database_url"])
    with Session(engine) as db:
        current = db.get(WorkoutSession, browser_app["current_session_id"])
        for index in range(18):
            when = datetime(2024, 1, index + 1, 10)
            db.add(
                WorkoutSession(
                    user_id=current.user_id,
                    workout_id=current.workout_id,
                    started_at=when,
                    finished_at=when + timedelta(minutes=45),
                )
            )
        db.commit()
    engine.dispose()
    page = await signed_in_page(browser, browser_app, 390)
    await page.goto(browser_app["base_url"] + "/sessions")
    search = page.get_by_role("searchbox", name="Search session history")
    await search.fill("Browser Test Program")
    await page.get_by_role("button", name="Finished", exact=True).click()
    matches = page.locator(".history-attempt:visible")
    await expect(matches).to_have_count(16)
    await expect(page.get_by_text("18 sessions", exact=True)).to_be_visible()
    more = page.get_by_role("button", name="Show more sessions")
    await expect(more).to_contain_text("· 4 left")
    await more.click()
    await expect(matches).to_have_count(20)
    await expect(matches.nth(16)).to_be_focused()
    await expect(more).to_be_hidden()
    await matches.last.scroll_into_view_if_needed()
    scroll = await page.evaluate("scrollY")
    assert scroll > 0
    await matches.last.click()
    await expect(page.locator(".session-report")).to_be_visible()
    await page.get_by_role("link", name="Back to Sessions").click()
    await expect(search).to_have_value("Browser Test Program")
    await expect(matches).to_have_count(20)
    await expect(matches.last).to_be_focused()
    await expect(
        page.get_by_role("button", name="Finished", exact=True)
    ).to_have_attribute("aria-pressed", "true")
    await page.wait_for_function(
        "y => Math.abs(scrollY - y) < 3", arg=scroll, timeout=3000
    )
    await search.fill("Browser Test Workout")
    await expect(matches).to_have_count(16)
    await expect(more).to_be_visible()
    await page.close()


async def test_plans_can_be_archived_and_restored_from_planning(browser, browser_app):
    base_url = browser_app["base_url"]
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
    await page.goto(f"{base_url}/programs/new")
    await page.locator('input[name="name"]').fill("Archive Test Program")
    await page.locator('button[type="submit"]').click()
    await page.get_by_role("link", name="New workout").first.click()
    await page.locator('input[name="name"]').fill("Archive Test Workout")
    await page.get_by_role("button", name="Create Workout").click()
    await page.get_by_role("button", name="Archive Workout").click()
    await (
        page.get_by_role("dialog", name="Archive workout?")
        .get_by_role("button", name="Archive", exact=True)
        .click()
    )
    workout_link = page.get_by_role("link", name="Archive Test Workout")
    await expect(workout_link).to_have_count(0)
    await page.get_by_role("link", name="Archived Workouts", exact=True).click()
    await workout_link.click()
    await page.get_by_role("button", name="Restore Workout").click()
    await page.get_by_role("link", name="Archive Test Program").click()
    await expect(workout_link).to_be_visible()
    await confirm_program_action(page, "Archive program")
    await expect(page.get_by_role("link", name="Archive Test Program")).to_have_count(0)
    await page.get_by_role("link", name="Programs", exact=True).click()
    await page.get_by_role("link", name="Archived", exact=True).click()
    await page.get_by_role("link", name="Archive Test Program").click()
    await page.get_by_role("button", name="Restore Program").click()
    await page.goto(f"{base_url}/programs")
    await expect(page.get_by_role("link", name="Archive Test Program")).to_be_visible()


async def test_session_page_shows_previous_weight_and_rep_comparisons(
    browser, browser_app
):
    context = await browser.new_context()
    await context.add_cookies(
        [
            {
                "name": "session",
                "value": browser_app["session_cookie"],
                "url": browser_app["base_url"],
            }
        ]
    )
    page = await context.new_page()
    response = await page.goto(
        f"{browser_app['base_url']}/sessions/{browser_app['current_session_id']}"
    )
    assert response is not None and response.status == 200
    await expect(
        page.get_by_role("link", name="View Playwright Bench Press", exact=True)
    ).to_be_visible()
    await expect(page.get_by_text("Weight up 2 kg")).to_be_visible()
    await expect(page.get_by_text("Reps up 3")).to_be_visible()
    await expect(page.get_by_text("vs prior")).to_be_visible()


async def test_program_progress_shows_weekly_chart_table_and_session_drilldown(
    browser,
    browser_app,
):
    context = await browser.new_context(viewport={"width": 390, "height": 844})
    await context.add_cookies(
        [
            {
                "name": "session",
                "value": browser_app["session_cookie"],
                "url": browser_app["base_url"],
            }
        ]
    )
    page = await context.new_page()
    response = await page.goto(
        f"{browser_app['base_url']}/progress/programs"
        f"?program_id={browser_app['program_id']}&range=1y&metric=volume"
    )
    assert response is not None and response.status == 200
    await expect(
        page.get_by_role("heading", name="Browser Test Program")
    ).to_be_visible()
    await expect(
        page.get_by_role("group", name="Weekly Program progression chart")
    ).to_be_visible()
    await expect(page.locator(".history-entry").first).to_contain_text("682 kg")
    await page.get_by_role("link", name="Show table", exact=True).click()
    rows = page.get_by_role("table").get_by_role("row")
    await expect(rows.filter(has_text="682 kg")).to_have_count(1)
    await expect(rows.filter(has_text="480 kg")).to_have_count(1)
    await (
        rows.filter(has_text="480 kg").get_by_role("link", name="View sessions").click()
    )
    await expect(page.get_by_text("Browser Test Workout").last).to_be_visible()
    period = page.locator("#focused-sessions")
    await expect(period.get_by_role("heading", level=2)).to_have_text(
        re.compile(r"\d+ \w+(?: \d{4})?\s+–\s+\d+ \w+ \d{4}")
    )
    await expect(period).to_contain_text("1 session")
    await expect(period).to_contain_text("480 kg")
    await (
        page.get_by_role("group", name="Chart measure")
        .get_by_role("button", name="Sessions", exact=True)
        .click()
    )
    await expect(page).to_have_url(
        f"{browser_app['base_url']}/progress/programs"
        f"?program_id={browser_app['program_id']}&range=1y&metric=sessions"
    )
    await page.get_by_role("link", name="Show table", exact=True).click()
    session_rows = page.get_by_role("table").get_by_role("row")
    await expect(session_rows.filter(has_text="1 session")).to_have_count(2)


async def test_overview_statistics_compare_custom_period_with_previous_week(
    browser,
    browser_app,
):
    context = await browser.new_context(viewport={"width": 390, "height": 844})
    await context.add_cookies(
        [
            {
                "name": "session",
                "value": browser_app["session_cookie"],
                "url": browser_app["base_url"],
            }
        ]
    )
    page = await context.new_page()
    current_date = browser_app["current_session_local_date"]
    start_date = (
        datetime.fromisoformat(current_date).date() - timedelta(days=6)
    ).isoformat()
    response = await page.goto(
        f"{browser_app['base_url']}/progress?range=custom"
        f"&start={start_date}&end={current_date}"
    )
    assert response is not None and response.status == 200
    cards = page.get_by_role("region", name="Overview statistics").get_by_role(
        "article"
    )
    await expect(cards).to_have_count(4)
    sessions = page.get_by_role("article", name="Finished sessions")
    volume = page.get_by_role("article", name="Training volume")
    training_time = page.get_by_role("article", name="Training time")
    records = page.get_by_role("article", name="Personal records")
    await expect(sessions).to_contain_text("1 session")
    await expect(sessions).to_contain_text("vs")
    await expect(volume).to_contain_text("682 kg")
    await expect(volume).to_contain_text("+202 kg")
    await expect(training_time).to_contain_text("60 minutes")
    await expect(training_time).to_contain_text("0 minutes")
    await expect(records).to_contain_text("3 records")
    await expect(records).to_contain_text("+3 records")


def seed_other_bench_sessions(browser_app):
    engine = create_engine(browser_app["database_url"])
    with Session(engine) as db:
        current = db.get(WorkoutSession, browser_app["current_session_id"])
        # Each filter removes a distinct session while the 62 kg result stays.
        for days, weight, workout in (
            (1, 58, Workout(library_user_id=current.user_id, name="Solo bench")),
            (
                2,
                56,
                Workout(
                    program_id=current.workout.program_id,
                    name="Light bench",
                    day_number=2,
                ),
            ),
        ):
            lift = WorkoutExercise(
                workout=workout,
                exercise_id=browser_app["exercise_id"],
                position=1,
                sets=1,
                reps=8,
            )
            end = current.finished_at - timedelta(days=days)
            db.add(
                WorkoutSession(
                    user_id=current.user_id,
                    workout=workout,
                    started_at=end - timedelta(hours=1),
                    finished_at=end,
                    sets=[
                        SessionSet(
                            workout_exercise=lift,
                            set_number=1,
                            weight_kg=weight,
                            reps_completed=8,
                            completed=True,
                            completed_at=end,
                        )
                    ],
                )
            )
        db.commit()
    engine.dispose()


async def test_exercise_progress_search_filters_metrics_and_drills_into_history(
    browser,
    browser_app,
):
    seed_other_bench_sessions(browser_app)
    base_url = browser_app["base_url"]
    page = await signed_in_page(browser, browser_app, 390)
    response = await page.goto(f"{base_url}/progress/exercises?range=all&q=")
    assert response is not None and response.status == 200
    await page.get_by_role("searchbox", name="Search Exercises by name").fill(
        "Playwright Bench"
    )
    await page.get_by_role("button", name="Search Progress").click()
    await page.get_by_role("link", name="Playwright Bench Press").click()
    await expect(
        page.get_by_role("heading", name="Playwright Bench Press")
    ).to_be_visible()
    history = page.locator(".history-entry:visible small")
    points = page.locator(".exercise-chart a")
    await expect(history).to_have_text(
        ["62 kg · 11 reps", "58 kg · 8 reps", "56 kg · 8 reps", "60 kg · 8 reps"]
    )
    await page.get_by_role("link", name="Show table", exact=True).click()
    await expect(page.get_by_role("table")).to_contain_text("Playwright Bench Press")
    await expect(page.get_by_role("table")).to_contain_text("62")
    await expect(page.locator("#exercise-chart-title")).to_have_text(
        "Heaviest weight for Playwright Bench Press"
    )
    assert (
        await page.locator(
            f'a[href="/sessions/{browser_app["current_session_id"]}"]'
        ).count()
        > 0
    )
    await page.get_by_role("button", name="Filter", exact=True).click()
    program_id = browser_app["program_id"]
    program = page.get_by_label("Program")
    await program.select_option(label="Browser Test Program")
    await expect(page).to_have_url(re.compile(rf"[?&]program_id={program_id}(&|$)"))
    await expect(history).to_have_text(
        ["62 kg · 11 reps", "56 kg · 8 reps", "60 kg · 8 reps"]
    )
    await expect(points).to_have_count(3)
    await expect(page.locator("#progress-view.htmx-settling")).to_have_count(0)
    await expect(program).to_have_value(program_id)

    workout_id = browser_app["workout_id"]
    workout = page.get_by_label("Workout")
    await workout.select_option(label="Browser Test Workout")
    await expect(page).to_have_url(re.compile(rf"[?&]workout_id={workout_id}(&|$)"))
    await expect(history).to_have_text(["62 kg · 11 reps", "60 kg · 8 reps"])
    await expect(points).to_have_count(2)
    await expect(page.locator("#progress-view.htmx-settling")).to_have_count(0)
    await expect(workout).to_have_value(workout_id)
    await expect(program).to_have_value(program_id)
    assert parse_qs(urlparse(page.url).query)["program_id"] == [program_id]

    await page.get_by_role("link", name="Show table", exact=True).click()
    await expect(page.get_by_role("table")).to_contain_text("62")
    await expect(page.get_by_role("table").locator("tbody tr")).to_have_count(2)
    await select_exercise_metric(page, "reps", "Most reps chart")
    await expect(page).to_have_url(re.compile(r"metric=reps"))
    await expect(page.locator("#exercise-chart-title")).to_have_text(
        "Most reps for Playwright Bench Press"
    )
    switch = await open_account_theme_switch(page)
    await expect(switch).to_have_text("Switch to light mode")
    await switch.click()
    await expect(switch).to_have_text("Switch to dark mode")
    await page.keyboard.press("Escape")
    await expect(
        page.get_by_role("heading", name="Playwright Bench Press")
    ).to_be_visible()


async def test_active_workout_logs_set_and_finishes_session(browser, browser_app):
    context = await browser.new_context(viewport={"width": 390, "height": 844})
    await context.add_cookies(
        [
            {
                "name": "session",
                "value": browser_app["session_cookie"],
                "url": browser_app["base_url"],
            }
        ]
    )
    page = await context.new_page()
    response = await page.goto(
        f"{browser_app['base_url']}/sessions/{browser_app['active_session_id']}"
    )
    assert response is not None and response.status == 200
    squat = page.locator("#exercise-list > [data-exercise-card]").filter(
        has=page.get_by_role("link", include_hidden=True, name="Playwright Back Squat")
    )
    await jump_to(squat)
    squat_weight = squat.locator('input[name="weight_kg"]').first
    squat_reps = squat.locator('input[name="reps_completed"]')
    await expect(squat_weight).to_have_attribute("placeholder", "0")
    await expect(squat_reps.first).to_have_attribute("placeholder", "0")
    await expect(squat_reps.nth(1)).to_have_attribute("placeholder", "6")
    await page.get_by_role("button", name="Log set 1").click()
    await expect(squat_weight).to_have_value("0")
    await expect(squat.locator('input[name="weight_kg"]').nth(1)).to_have_attribute(
        "placeholder", "0"
    )
    await expect(squat_reps.first).to_have_value("0")
    bench = page.locator("#exercise-list > [data-exercise-card]").filter(
        has=page.get_by_role("link", include_hidden=True, name="Playwright Bench Press")
    )
    weight = page.locator(f"#weight-{browser_app['active_set_id']}")
    reps = page.locator(f"#reps-{browser_app['active_set_id']}")
    await expect(weight).to_have_attribute("placeholder", "62")
    await expect(reps).to_have_attribute("placeholder", "11")
    notes = bench.locator('input[name="notes"]')
    await jump_to(bench)
    await bench.get_by_text("Notes & discomfort").click()
    await notes.fill("Working set")
    request_saved = asyncio.Event()
    drop_response = asyncio.Event()

    async def save_then_drop(route):
        saved = await route.fetch()
        assert saved.ok
        request_saved.set()
        await drop_response.wait()
        await route.abort()

    log_url = f"{page.url}/sets/{browser_app['active_set_id']}/log"
    log_requests = []

    def observe_log(request):
        if request.url == log_url:
            log_requests.append(request.method)

    page.on("request", observe_log)
    await page.route(log_url, save_then_drop, times=1)
    await page.get_by_role("button", name="Log set 1").click()
    await asyncio.wait_for(request_saved.wait(), timeout=5)
    status = bench.locator('[data-set-number="1"] [role="status"]')
    try:
        await expect(status).to_have_text("Saving…")
        await expect(weight).to_be_disabled()
        log = page.get_by_role("button", name="Log set 1")
        await expect(log).to_be_disabled()
        await log.dispatch_event("click")
        # The disabled primary control masks the delegated action's own guard.
        await bench.locator("[data-set-action]").dispatch_event("click")
        await expect(status).to_have_text("Saving…")
        assert log_requests == ["POST"]
        await expect(weight).to_have_value("")
    finally:
        drop_response.set()
    await expect(status).to_contain_text("Could not save")
    await expect(weight).to_be_enabled()
    await expect(notes).to_have_value("Working set")
    await weight.fill("70")
    await page.get_by_role("button", name="Retry set 1").press("Enter")
    await expect(status).to_have_text("Saved.")
    await expect(weight).to_be_disabled()
    await expect(reps).to_be_disabled()
    await expect(weight).to_have_value("62")
    await expect(reps).to_have_value("11")
    await expect(notes).to_have_value("Working set")
    assert log_requests == ["POST", "POST"]
    page.remove_listener("request", observe_log)
    cards = page.locator("#exercise-list > [data-exercise-card]")
    await expect(cards.nth(0)).to_contain_text("Playwright Back Squat")
    await expect(cards.nth(1)).to_contain_text("Playwright Bench Press")
    await expect(squat).to_be_focused()
    await expect(squat.get_by_text("Exercise 02 / 02")).to_be_visible()
    await reorder_workout(page)
    queue = page.locator("#session-order li")
    await expect(queue.last.get_by_title("Drag to reorder")).to_have_count(0)
    await expect(queue.first.get_by_title("Drag to reorder")).to_be_visible()
    await queue.last.get_by_role("link").click()
    await expect(bench.get_by_text("Exercise 01 / 02")).to_be_visible()
    await expect(page.get_by_role("button", name="Edit set 1")).to_be_enabled()
    db_engine = create_engine(browser_app["database_url"])
    try:
        with Session(db_engine) as db:
            logged_set = db.get(SessionSet, browser_app["active_set_id"])
            assert logged_set is not None
            assert logged_set.weight_kg == 62
            assert logged_set.reps_completed == 11
    finally:
        db_engine.dispose()
    for failure, kg, count, note in (
        (lambda route: route.abort(), "65", "9", "Slow descent"),
        (lambda route: route.fulfill(status=500), "67", "8", "Paused"),
    ):
        await page.get_by_role("button", name="Edit set 1").click()
        await expect(weight).to_be_enabled()
        await weight.fill(kg)
        await reps.fill(count)
        await notes.fill(note)
        await page.route("**/sets/*/edit", failure, times=1)
        await page.get_by_role("button", name="Save set 1").press("Enter")
        await expect(status).to_contain_text("Could not save")
        await expect(weight).to_be_enabled()
        await expect(weight).to_have_value(kg)
        await expect(reps).to_have_value(count)
        await expect(notes).to_have_value(note)
        retry = page.get_by_role("button", name="Retry set 1")
        await expect(retry).to_be_focused()
        await page.keyboard.press("Enter")
        await expect(status).to_have_text("Saved.")
        await expect(weight).to_be_disabled()
        await expect(weight).to_have_value(kg)
        await expect(reps).to_have_value(count)
        await expect(notes).to_have_value(note)
    stale_page = await context.new_page()
    await stale_page.goto(page.url)
    stale_weight = stale_page.locator(f"#weight-{browser_app['active_set_id']}")
    stale_reps = stale_page.locator(f"#reps-{browser_app['active_set_id']}")
    stale_bench = stale_page.locator("#exercise-list > [data-exercise-card]").filter(
        has=stale_page.get_by_role(
            "link", include_hidden=True, name="Playwright Bench Press"
        )
    )
    await jump_to(stale_bench)
    await stale_bench.get_by_text("Notes & discomfort").click()
    await stale_page.get_by_role("button", name="Edit set 1").click()
    stale_notes = stale_bench.get_by_role("textbox", name="Notes / RPE for set 1")
    await expect(stale_weight).to_have_value("67")
    await expect(stale_reps).to_have_value("8")
    await expect(stale_notes).to_have_value("Paused")
    await stale_weight.fill("80")
    await stale_reps.fill("12")
    await stale_notes.fill("Unsaved correction")
    await page.get_by_role("button", name="Edit set 1").click()
    await weight.fill("")
    await reps.fill("")
    await page.get_by_role("button", name="Save set 1").click()
    await expect(status).to_have_text("Saved.")
    for field in (weight, reps):
        await expect(field).to_be_disabled()
        await expect(field).to_have_value("")
        assert await field.get_attribute("placeholder") in (None, "")
    await page.reload()
    cards = page.locator("#exercise-list > [data-exercise-card]")
    await expect(cards.nth(0)).to_contain_text("Playwright Back Squat")
    await expect(cards.nth(1)).to_contain_text("Playwright Bench Press")
    await reorder_workout(page)
    await expect(queue.last.get_by_title("Drag to reorder")).to_have_count(0)
    await page.get_by_role("button", name="Done", exact=True).click()
    for field in (weight, reps):
        await expect(field).to_be_disabled()
        await expect(field).to_have_value("")
        assert await field.get_attribute("placeholder") in (None, "")
    # Finish with values different from both the stale tab's saved and typed values.
    await jump_to(bench)
    await bench.get_by_text("Notes & discomfort").click()
    await page.get_by_role("button", name="Edit set 1").click()
    await weight.fill("68")
    await reps.fill("7")
    await notes.fill("Final effort")
    await page.get_by_role("button", name="Save set 1").click()
    await expect(status).to_have_text("Saved.")
    await jump_to(squat)
    mobile_notes = page.locator("textarea[form='finish-form']")
    release_final_log = asyncio.Event()

    async def delay_final_log(route):
        await release_final_log.wait()
        await route.continue_()

    await page.route("**/sets/*/log", delay_final_log, times=1)
    await page.get_by_role("button", name="Log set 2").press("Enter")
    try:
        await review_workout(page)
        await mobile_notes.fill("Browser test completed")
    finally:
        release_final_log.set()
    await expect(squat.get_by_label("Go to set 2, completed")).to_have_count(1)
    await expect(mobile_notes).to_be_focused()
    await expect(squat_reps.nth(1)).to_have_value("6")
    await expect(squat.locator('input[name="weight_kg"]').nth(1)).to_have_value("0")
    notes_area = page.locator("#session-notes")
    assert await notes_area.input_value() == "Browser test completed"
    form_data = await page.locator("#finish-form").evaluate(
        "form => new FormData(form).get('notes')"
    )
    assert form_data == "Browser test completed"

    await page.get_by_role("dialog").get_by_role("button", name="Done").click()
    await confirm_finish(page)
    await expect(page.get_by_text("Browser test completed")).to_be_visible()
    await stale_page.get_by_role("button", name="Save set 1").click()
    await expect(
        stale_bench.locator('[data-set-number="1"] [role="status"]')
    ).to_have_text("Session finished. Showing saved values.")
    await expect(stale_bench.locator("[data-set-action]")).to_be_hidden()
    await expect(stale_notes).to_be_disabled()
    await expect(stale_notes).to_have_value("Final effort")
    await expect(stale_page.get_by_role("button", name="Save set 1")).to_have_count(0)
    await expect(stale_page.get_by_role("button", name="Edit set 1")).to_have_count(0)
    for field, value in ((stale_weight, "68"), (stale_reps, "7")):
        await expect(field).to_be_disabled()
        await expect(field).to_have_value(value)
        assert await field.get_attribute("placeholder") in (None, "")
    await page.get_by_role("button", name="Delete session", exact=True).click()
    delete = page.get_by_role("dialog", name="Delete session?")
    await expect(delete).to_contain_text("can’t be undone")
    await delete.get_by_role("button", name="Delete session").click()
    await expect(page).to_have_url(f"{browser_app['base_url']}/sessions")


async def test_exercise_filters_persist_across_catalog_pages(browser, browser_app):
    engine = create_engine(browser_app["database_url"])
    with Session(engine) as db:
        matching = [
            Exercise(
                name=f"Pagination Match {index:02}",
                category=ExerciseCategory.STRENGTH,
                equipment=Equipment.BARBELL,
                muscles=[
                    ExerciseMuscle(muscle=MuscleGroup.CHEST, role=MuscleRole.PRIMARY)
                ],
            )
            for index in range(11)
        ]
        distractors = [
            Exercise(
                name="Pagination Match Cardio Treadmill",
                exercise_type=ExerciseType.CARDIO,
                activity_type=ActivityType.TREADMILL,
                equipment=Equipment.BARBELL,
            ),
            Exercise(
                name="Pagination Match Cardio Walk",
                exercise_type=ExerciseType.CARDIO,
                activity_type=ActivityType.WALKING,
                equipment=Equipment.MACHINE,
            ),
            Exercise(
                name="Pagination Match Strength Dumbbell",
                category=ExerciseCategory.STRENGTH,
                equipment=Equipment.DUMBBELL,
                muscles=[
                    ExerciseMuscle(muscle=MuscleGroup.CHEST, role=MuscleRole.PRIMARY)
                ],
            ),
            Exercise(
                name="Pagination Match Strength Back",
                category=ExerciseCategory.STRENGTH,
                equipment=Equipment.BARBELL,
                muscles=[
                    ExerciseMuscle(muscle=MuscleGroup.LATS, role=MuscleRole.PRIMARY)
                ],
            ),
        ]
        db.add_all([*matching, *distractors])
        db.commit()
    engine.dispose()

    context = await browser.new_context()
    await context.add_cookies(
        [
            {
                "name": "session",
                "value": browser_app["session_cookie"],
                "url": browser_app["base_url"],
            }
        ]
    )
    page = await context.new_page()
    catalog = f"{browser_app['base_url']}/discover/exercises"
    await page.goto(catalog + "?search=Pagination+Match")
    await expect(page.get_by_role("article")).to_have_count(12)
    await page.get_by_role("button", name="Show more · 3 remaining").click()
    await expect(page.get_by_role("article")).to_have_count(15)
    await expect(page).to_have_url(catalog + "?search=Pagination+Match")
    await page.get_by_role("button", name="List view").click()
    await expect(page.get_by_role("link", name="Pagination Match 00")).to_be_visible()
    last = page.get_by_role("article").last
    await last.get_by_role("button", name="Bookmark").click()
    await expect(last.get_by_role("button", name="Bookmark")).to_have_attribute(
        "aria-pressed", "true"
    )
    await last.get_by_role("link").click()
    preview = page.get_by_role("dialog", name=re.compile("Pagination Match"))
    await expect(preview).to_be_visible()
    await page.keyboard.press("Escape")
    await expect(preview).to_be_hidden()
    await expect(last.get_by_role("link")).to_be_focused()

    await page.goto(catalog + "?limit=9")
    await page.locator('input[name="search"]').fill("Pagination Match")
    await page.get_by_role("button", name="Filters", exact=True).click()
    await page.locator('select[name="type"]').select_option("strength")
    await page.locator('select[name="muscle"]').select_option("chest")
    await page.locator('select[name="equipment"]').select_option("barbell")
    await page.get_by_role("button", name="Apply filters").click()
    await expect(page.get_by_text("1–9 of 11")).to_be_visible()
    await expect(page.get_by_role("link", name="Pagination Match 00")).to_be_visible()
    await expect(
        page.get_by_role("link", name="Pagination Match Cardio Treadmill")
    ).to_have_count(0)
    await expect(page.locator('select[name="activity_type"]')).to_be_disabled()
    await page.get_by_role("link", name="Next", exact=True).click()
    query = parse_qs(urlparse(page.url).query)
    assert query == {
        "offset": ["9"],
        "limit": ["9"],
        "search": ["Pagination Match"],
        "type": ["strength"],
        "muscle": ["chest"],
        "equipment": ["barbell"],
    }
    await expect(page.get_by_text("10–11 of 11")).to_be_visible()
    await expect(page.get_by_role("link", name="Pagination Match 09")).to_be_visible()
    await expect(
        page.get_by_role("link", name="Pagination Match Strength Dumbbell")
    ).to_have_count(0)
    await expect(page.locator('select[name="type"]')).to_have_value("strength")
    await expect(page.locator('select[name="muscle"]')).to_have_value("chest")
    await expect(page.locator('select[name="equipment"]')).to_have_value("barbell")
    await page.get_by_role("link", name="Prev", exact=True).click()
    await expect(page.get_by_text("1–9 of 11")).to_be_visible()
    await page.get_by_role("link", name="Clear").click()
    await page.locator('input[name="search"]').fill("Pagination Match")
    await page.get_by_role("button", name="Search", exact=True).click()
    await expect(page.get_by_text("1–9 of 15")).to_be_visible()
    await page.get_by_role("link", name="Next", exact=True).click()
    await expect(
        page.get_by_role("link", name="Pagination Match Cardio Treadmill")
    ).to_be_visible()
    await expect(
        page.get_by_role("link", name="Pagination Match Strength Dumbbell")
    ).to_be_visible()
    await page.get_by_role("link", name="Clear").click()
    await page.get_by_role("button", name="Filters", exact=True).click()
    await page.locator('select[name="muscle"]').select_option("chest")
    await page.get_by_role("button", name="Apply filters").click()
    await expect(page.get_by_text("1–9 of 12")).to_be_visible()
    await expect(page.get_by_role("link", name="Pagination Match 00")).to_be_visible()
    await expect(
        page.get_by_role("link", name="Pagination Match Strength Back")
    ).to_have_count(0)
    await page.get_by_role("link", name="Clear").click()
    await page.get_by_role("button", name="Filters", exact=True).click()
    await page.locator('select[name="equipment"]').select_option("dumbbell")
    await page.get_by_role("button", name="Apply filters").click()
    await expect(
        page.get_by_role("link", name="Pagination Match Strength Dumbbell")
    ).to_be_visible()
    await expect(page.get_by_role("link", name="Pagination Match 00")).to_have_count(0)
    await page.get_by_role("link", name="Clear").click()
    await page.get_by_role("button", name="Filters", exact=True).click()
    await page.get_by_label("Type", exact=True).select_option("cardio")
    await page.get_by_role("button", name="Apply filters").click()
    await expect(
        page.get_by_role("link", name="Pagination Match Cardio Treadmill")
    ).to_be_visible()
    await expect(
        page.get_by_role("link", name="Pagination Match Cardio Walk")
    ).to_be_visible()
    await expect(page.get_by_role("link", name="Pagination Match 00")).to_have_count(0)
    await expect(page.locator('select[name="muscle"]')).to_be_disabled()
    await expect(page.locator('select[name="category"]')).to_be_disabled()
    await page.get_by_role("button", name="Filters", exact=True).click()
    await expect(page.locator('select[name="activity_type"]')).to_be_visible()
    await page.get_by_label("Activity", exact=True).select_option("treadmill")
    await page.get_by_role("button", name="Apply filters").click()
    await expect(
        page.get_by_role("link", name="Pagination Match Cardio Treadmill")
    ).to_be_visible()
    await expect(
        page.get_by_role("link", name="Pagination Match Cardio Walk")
    ).to_have_count(0)
    query = parse_qs(urlparse(page.url).query)
    assert query["type"] == ["cardio"]
    assert query["activity_type"] == ["treadmill"]
    await expect(page.locator('select[name="activity_type"]')).to_have_value(
        "treadmill"
    )
    await page.get_by_role("link", name="Clear").click()
    await page.locator('input[name="search"]').fill("No Such Catalog Match")
    await page.get_by_role("button", name="Search", exact=True).click()
    await expect(page.get_by_text("No exercises found")).to_be_visible()
    await expect(
        page.get_by_role("link", name="Add Exercise", exact=True)
    ).to_be_visible()
    await expect(page.get_by_role("link", name="Clear")).to_be_visible()


async def assert_exercise_anatomy(page):
    await page.evaluate("document.fonts.ready")
    card = page.get_by_role("region", name="Muscles worked")
    legend = card.get_by_role("list")
    await expect(legend.locator("p")).to_have_text(["Primary", "Secondary", "Tertiary"])
    diagram = card.locator("svg")
    await expect(diagram).to_be_visible()
    await expect(diagram.locator("use")).to_have_count(34)
    for outline in ("outline", "outline_back"):
        await expect(diagram.locator(f'use[href$="#{outline}"]')).to_have_count(1)
    key = await legend.bounding_box()
    image = await diagram.bounding_box()
    bounds = await card.bounding_box()
    assert image["x"] + image["width"] <= key["x"]
    assert key["x"] + key["width"] <= bounds["x"] + bounds["width"]
    assert bounds["x"] <= image["x"]
    assert bounds["y"] <= image["y"]
    assert image["y"] + image["height"] <= bounds["y"] + bounds["height"]
    viewport = page.viewport_size
    width, height = viewport["width"], viewport["height"]
    expected_height = (
        min(235, max(158, width * 0.53))
        if width <= 600
        else min(322, max(226, height * 0.30))
    )
    assert image["height"] == pytest.approx(expected_height, abs=1)
    assert image["width"] / bounds["width"] == pytest.approx(0.55, abs=0.07)
    return card


@pytest.mark.parametrize(
    ("viewport_name", "viewport"),
    [
        ("mobile", {"width": 390, "height": 844}),
        ("desktop", {"width": 1280, "height": 800}),
    ],
)
async def test_exercise_catalog_discovers_cardio_and_strength_on_mobile_and_desktop(
    browser, browser_app, viewport_name, viewport
):
    engine = create_engine(browser_app["database_url"])
    with Session(engine) as db:
        for muscle, role in (
            (MuscleGroup.TRICEPS, MuscleRole.PRIMARY),
            (MuscleGroup.BRACHIALIS, MuscleRole.SECONDARY),
            (MuscleGroup.FOREARMS, MuscleRole.TERTIARY),
        ):
            db.merge(
                ExerciseMuscle(
                    exercise_id=browser_app["exercise_id"], muscle=muscle, role=role
                )
            )
        db.add_all(
            [
                Exercise(
                    name=f"Discovery Treadmill Walk {viewport_name}",
                    exercise_type=ExerciseType.CARDIO,
                    activity_type=ActivityType.TREADMILL,
                    equipment=Equipment.MACHINE,
                    description="A machine walk for catalog discovery.",
                    instructions="Set a walking speed\nAdjust the incline",
                ),
                Exercise(
                    name=f"Discovery Outdoor Run {viewport_name}",
                    exercise_type=ExerciseType.CARDIO,
                    activity_type=ActivityType.RUNNING,
                    description="An outdoor run for catalog discovery.",
                ),
            ]
        )
        db.commit()
    engine.dispose()

    treadmill_name = f"Discovery Treadmill Walk {viewport_name}"
    run_name = f"Discovery Outdoor Run {viewport_name}"

    context = await browser.new_context(viewport=viewport)
    await context.add_cookies(
        [
            {
                "name": "session",
                "value": browser_app["session_cookie"],
                "url": browser_app["base_url"],
            }
        ]
    )
    page = await context.new_page()
    if viewport_name == "mobile":
        await page.add_init_script("localStorage.setItem('theme', 'light')")
    await page.goto(f"{browser_app['base_url']}/discover/exercises")
    await page.get_by_role("button", name="Filters", exact=True).click()
    await page.get_by_label("Type", exact=True).select_option("cardio")
    await page.get_by_role("button", name="Apply filters").click()
    await expect(page.get_by_role("link", name=treadmill_name)).to_be_visible()
    await expect(page.get_by_role("link", name=run_name)).to_be_visible()
    await expect(page.get_by_role("link", name="Playwright Bench Press")).to_have_count(
        0
    )
    await page.get_by_role("button", name="Filters", exact=True).click()
    await page.get_by_label("Activity", exact=True).select_option("treadmill")
    await page.get_by_role("button", name="Apply filters").click()
    await expect(page.get_by_role("link", name=treadmill_name)).to_be_visible()
    await expect(page.get_by_role("link", name=run_name)).to_have_count(0)
    await page.get_by_role("link", name=treadmill_name).click()
    preview = page.get_by_role("dialog", name=treadmill_name)
    await expect(preview.get_by_role("heading", name=treadmill_name)).to_be_visible()
    await expect(preview.get_by_text("Activity type")).to_be_visible()
    await expect(preview.get_by_text("Treadmill", exact=True).first).to_be_visible()
    await expect(preview.get_by_text("Supported measurements")).to_be_visible()
    await expect(preview.get_by_text("Duration (hh:mm:ss)")).to_be_visible()
    await expect(preview.get_by_text("Distance (km)")).to_be_visible()
    await expect(preview.get_by_text("Incline (%)")).to_be_visible()
    await expect(
        preview.get_by_role("link", name="Track personal progress")
    ).to_be_visible()
    await expect(preview.get_by_role("region", name="Muscles worked")).to_have_count(0)
    await page.goto(
        f"{browser_app['base_url']}/discover/exercises?type=strength&activity_type=walking&search=Playwright"
    )
    await expect(
        page.get_by_role("link", name="Playwright Bench Press")
    ).to_be_visible()
    await expect(page.get_by_role("link", name=treadmill_name)).to_have_count(0)
    await page.get_by_role("button", name="Filters", exact=True).click()
    await expect(page.locator('select[name="muscle"]')).to_be_visible()
    await expect(page.get_by_label("Activity", exact=True)).to_be_hidden()
    await page.keyboard.press("Escape")
    await page.get_by_role("link", name="Playwright Bench Press").click()
    preview = page.get_by_role("dialog", name="Playwright Bench Press")
    close = preview.get_by_role("button", name="Close")
    await expect(close).to_be_focused()
    await page.keyboard.press("Tab")
    await expect(preview.get_by_role("link", name="Discover")).to_be_focused()
    await page.keyboard.press("Shift+Tab")
    await expect(close).to_be_focused()
    card = await assert_exercise_anatomy(page)
    for muscle, back, color in (
        ("triceps", "triceps_back", "rgb(239, 68, 68)"),
        ("brachialis", "brachialis_back", "rgb(250, 204, 21)"),
        ("forearms", "forearm_back", "rgb(34, 197, 94)"),
        ("quads", "quads_back", "rgb(255, 255, 255)"),
    ):
        if muscle != "quads":
            await expect(card.get_by_text(muscle.title(), exact=True)).to_be_visible()
        for part in (muscle, back):
            path = card.locator(f'use[href$="#{part}"]')
            await expect(path).to_have_css("fill", color)
            assert await path.evaluate("p => p.getBBox().width > 0")
    await page.keyboard.press("Escape")
    result = page.get_by_role("link", name="Playwright Bench Press")
    await expect(result).to_be_focused()
    await result.click()
    await expect(preview).to_be_visible()
    await preview.get_by_role("button", name="Save Exercise").click()
    await expect(
        preview.get_by_role("button", name="Remove from Saved")
    ).to_be_visible()
    await preview.get_by_role("button", name="Back", exact=True).click()
    await expect(result).to_be_focused()
    bookmark = page.get_by_role("button", name="Bookmark Playwright Bench Press")
    await expect(bookmark).to_have_attribute("aria-pressed", "true")
    await bookmark.click()
    await expect(bookmark).to_have_attribute("aria-pressed", "false")
    await result.click()
    await expect(preview).to_be_visible()
    await page.go_back()
    await expect(result).to_be_focused()
    await page.locator('input[name="search"]').fill("Discovery")
    await page.get_by_role("button", name="Search", exact=True).click()
    await expect(page.get_by_text("No exercises found")).to_be_visible()
    await page.goto(
        f"{browser_app['base_url']}/discover/exercises?type=cardio&muscle=quads&category=strength&search={treadmill_name}"
    )
    await expect(page.get_by_role("link", name=treadmill_name)).to_be_visible()


async def test_create_and_inspect_private_exercise(browser, browser_app):
    engine = create_engine(browser_app["database_url"])
    with Session(engine) as db:
        other_user = User(
            google_id="other-playwright-user",
            email="other-playwright@example.test",
            email_verified=True,
            name="Other Playwright User",
        )
        workout = Workout(
            program_id=browser_app["program_id"],
            name="Published Exercise Workout",
            day_number=2,
        )
        db.add_all([other_user, workout])
        db.flush()
        other_user_id = other_user.id
        workout_id = workout.id
        db.commit()
    engine.dispose()

    other_cookie_payload = base64.b64encode(
        json.dumps({"user_id": other_user_id}).encode("utf-8")
    )
    other_session_cookie = (
        TimestampSigner("playwright-test-secret")
        .sign(other_cookie_payload)
        .decode("utf-8")
    )

    context = await browser.new_context()
    await context.add_cookies(
        [
            {
                "name": "session",
                "value": browser_app["session_cookie"],
                "url": browser_app["base_url"],
            }
        ]
    )
    page = await context.new_page()
    await page.goto(f"{browser_app['base_url']}/exercises")
    await page.get_by_role("link", name="New Exercise").click()
    roles = page.locator("dl").filter(has_text="Secondary")
    await expect(roles.locator("dt")).to_have_text(["Primary", "Secondary", "Tertiary"])
    await page.evaluate("document.fonts.ready")
    for width in (320, 390, 1024, 1280):
        await page.set_viewport_size({"width": width, "height": 800})
        assert await page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert await page.evaluate(
            """() => ["strength_unit", "equipment", "category", "description"].every(id => {
                const field = document.getElementById(id);
                const label = field.labels[0].getBoundingClientRect();
                return field.getBoundingClientRect().top - label.bottom === 8;
            })"""
        ), width
        target, equipment, category = [
            await page.get_by_role("combobox", name=label, exact=True).bounding_box()
            for label in ("Set target", "Equipment", "Category")
        ]
        assert target["x"] < equipment["x"] and target["y"] == equipment["y"]
        if width < 600:
            assert category["x"] == target["x"] and category["y"] > target["y"]
        else:
            assert category["x"] > equipment["x"] and category["y"] == target["y"]
        assert await roles.evaluate(
            """guide => [...guide.querySelectorAll("dt")].every(term => {
                        const description = term.nextElementSibling.getBoundingClientRect();
                        const label = term.getBoundingClientRect();
                        return term.scrollWidth <= term.clientWidth &&
                            label.right < description.left &&
                            description.right <= guide.getBoundingClientRect().right + 1;
                    })"""
        ), width
    await page.get_by_role("button", name="Create Exercise").click()
    await expect(page.get_by_text("Name is required")).to_be_visible()
    category = page.get_by_role("combobox", name="Equipment", exact=True)
    summary = page.locator("#required-equipment summary")
    await category.select_option("barbell")
    await expect(summary).to_contain_text("Barbell, Plates")
    await summary.click()
    bench = page.get_by_role("checkbox", name="Adjustable bench")
    await bench.check()
    await category.select_option("dumbbell")
    await expect(summary).to_contain_text("Dumbbells, Adjustable bench")
    await bench.uncheck()
    await category.select_option("")
    await summary.click()
    await page.set_viewport_size({"width": 390, "height": 844})
    await expect(summary).to_contain_text("Not specified")
    await expect(page.locator("#required-equipment fieldset")).to_be_hidden()
    await summary.click()
    await page.get_by_role("checkbox", name="No extra equipment").check()
    await expect(summary).to_contain_text("No extra equipment")
    await page.get_by_role("checkbox", name="Dumbbells").check()
    await page.get_by_role("checkbox", name="Adjustable bench").check()
    await expect(
        page.get_by_role("checkbox", name="No extra equipment")
    ).not_to_be_checked()
    rack = page.get_by_role("checkbox", name="Rack", exact=True)
    await rack.check()
    await expect(summary).to_contain_text("3 selected")
    await rack.uncheck()
    await summary.click()
    await expect(summary).to_contain_text("Dumbbells, Adjustable bench")
    await page.set_viewport_size({"width": 1280, "height": 800})
    await page.locator('input[name="name"]').fill("Personal Dumbbell Press")
    await page.locator('select[name="category"]').select_option("strength")
    await page.locator('select[name="equipment"]').select_option("dumbbell")
    await page.locator('[data-region="chest"]').click()
    await page.get_by_role("button", name="Create Exercise").click()
    await expect(page).to_have_url(f"{browser_app['base_url']}/exercises")
    await page.get_by_role("link", name="New Exercise").click()
    await summary.click()
    await page.get_by_role("checkbox", name="Dumbbells").check()
    await page.get_by_role("checkbox", name="Adjustable bench").check()
    await page.locator('input[name="name"]').fill("Personal Dumbbell Press")
    await page.locator('textarea[name="description"]').fill(
        "A duplicate entry that should remain editable."
    )
    await page.locator('select[name="category"]').select_option("hypertrophy")
    await page.locator('select[name="equipment"]').select_option("dumbbell")
    await page.locator('textarea[name="instructions"]').fill(
        "Duplicate setup\nDuplicate press"
    )
    await page.locator('input[name="video_url"]').fill(
        "https://example.test/duplicate-demo"
    )
    for muscle, role in (
        ("quads", "Primary"),
        ("glutes", "Secondary"),
        ("hamstrings", "Tertiary"),
        ("chest", "Tertiary"),
    ):
        await page.get_by_role("button", name=role, exact=True).click()
        region = page.locator(f'[data-region="{muscle}"]')
        await region.click()
        await expect(region).to_contain_text(role)
    await region.click()
    await expect(region).to_have_attribute("aria-pressed", "false")
    await expect(page.locator("[data-region][aria-pressed=true]")).to_have_count(3)
    await page.get_by_role("button", name="Create Exercise").click()
    await expect(
        page.get_by_text("'Personal Dumbbell Press' already exists")
    ).to_be_visible()
    await expect(page.locator('textarea[name="description"]')).to_have_value(
        "A duplicate entry that should remain editable."
    )
    await expect(page.locator('select[name="category"]')).to_have_value("hypertrophy")
    await expect(
        page.locator('#muscle-rows input[name="muscles[1][muscle]"]')
    ).to_have_value("glutes")
    await expect(
        page.locator('#muscle-rows input[name="muscles[2][role]"]')
    ).to_have_value("tertiary")
    await expect(summary).to_contain_text("Dumbbells, Adjustable bench")
    await summary.click()
    await expect(page.get_by_role("checkbox", name="Dumbbells")).to_be_checked()
    await page.locator('input[name="name"]').fill("Community Single Leg RDL")
    await page.locator('textarea[name="description"]').fill(
        "A controlled single-leg hip hinge."
    )
    await page.locator('select[name="category"]').select_option("strength")
    await page.locator('select[name="equipment"]').select_option("dumbbell")
    await page.locator('textarea[name="instructions"]').fill(
        "Hold one dumbbell at your side\nBrace and hinge from the hips\nStand tall to finish"
    )
    await page.locator('input[name="video_url"]').fill(
        "https://example.test/single-leg-rdl"
    )
    await expect(page.locator('[data-region="quads"]')).to_contain_text("Primary")
    await page.get_by_role("button", name="Create Exercise").click()
    await expect(page).to_have_url(f"{browser_app['base_url']}/exercises")
    exercise_link = page.get_by_role("link", name="Community Single Leg RDL")
    await expect(exercise_link).to_be_visible()
    await exercise_link.click()
    await expect(
        page.get_by_role("heading", name="Community Single Leg RDL")
    ).to_be_visible()
    await expect(
        page.get_by_role("paragraph").filter(
            has_text="A controlled single-leg hip hinge."
        )
    ).to_be_visible()
    await expect(page.get_by_text("Strength", exact=True)).to_be_visible()
    await expect(
        page.get_by_text("Dumbbell", exact=True).filter(visible=True)
    ).to_be_visible()
    await expect(page.get_by_text("Private", exact=True)).to_be_visible()
    await expect(page.get_by_text("Dumbbells, Adjustable bench")).to_be_visible()
    editors = page.get_by_role("region", name="Exercise settings")
    await expect(editors.locator("summary")).to_have_text(
        ["Edit details", "Edit required equipment"]
    )
    publication = page.get_by_role("region", name="Community publication")
    archive = page.get_by_role("button", name="Archive Exercise")
    for width in (390, 1280):
        await page.set_viewport_size({"width": width, "height": 844})
        await page.evaluate("document.fonts.ready")
        settings_box = await editors.bounding_box()
        panel = await publication.bounding_box()
        button = await archive.bounding_box()
        assert panel["y"] >= settings_box["y"] + settings_box["height"]
        assert button["y"] >= panel["y"] + panel["height"]
        assert await archive.evaluate(
            "b => parseFloat(getComputedStyle(b).borderRadius) >= b.offsetHeight / 2"
        )
        assert await page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    await page.get_by_text("Edit required equipment").click()
    await expect(
        page.get_by_role("combobox", name="Equipment category", exact=True)
    ).to_have_value("dumbbell")
    await page.get_by_role("checkbox", name="Adjustable bench").uncheck()
    await page.get_by_role("button", name="Save equipment").click()
    await expect(
        page.get_by_text("Required equipment · Dumbbells", exact=True)
    ).to_be_visible()
    await expect(
        page.get_by_role("paragraph").filter(has_text="Hold one dumbbell at your side")
    ).to_be_visible()
    await expect(
        page.get_by_role("paragraph").filter(has_text="Brace and hinge from the hips")
    ).to_be_visible()
    card = await assert_exercise_anatomy(page)
    for role, muscle, color in (
        ("Primary", "Quads", "rgb(239, 68, 68)"),
        ("Secondary", "Glutes", "rgb(250, 204, 21)"),
        ("Tertiary", "Hamstrings", "rgb(34, 197, 94)"),
    ):
        await expect(card.locator(f'use[href$="#{muscle.lower()}"]')).to_have_css(
            "fill", color
        )
        row = card.get_by_role("listitem").filter(
            has=page.get_by_text(role, exact=True)
        )
        await expect(row.get_by_text(muscle, exact=True)).to_be_visible()
    await expect(page.get_by_role("link", name="Watch Demo")).to_have_attribute(
        "href", "https://example.test/single-leg-rdl"
    )
    await page.get_by_role("link", name="Edit Exercise", exact=True).click()
    await expect(page.locator('textarea[name="instructions"]')).to_be_visible()
    await page.get_by_text("Edit details").click()
    await expect(page.locator('textarea[name="instructions"]')).to_be_hidden()
    await page.get_by_text("Edit details").click()
    await page.locator('textarea[name="instructions"]').fill("Slow hinge")
    await page.get_by_role("button", name="Save details").click()
    await expect(
        page.get_by_role("paragraph").filter(has_text="Slow hinge")
    ).to_be_visible()
    await page.get_by_role("button", name="Archive Exercise").click()
    await (
        page.get_by_role("dialog", name="Archive exercise?")
        .get_by_role("button", name="Archive", exact=True)
        .click()
    )
    restore = page.get_by_role("button", name="Restore Exercise")
    await expect(restore).to_have_css("border-top-style", "solid")
    assert await restore.evaluate(
        "b => parseFloat(getComputedStyle(b).borderRadius) >= b.offsetHeight / 2"
    )
    await restore.click()
    await expect(page.get_by_role("button", name="Archive Exercise")).to_be_visible()
    second_context = await browser.new_context()
    await second_context.add_cookies(
        [
            {
                "name": "session",
                "value": other_session_cookie,
                "url": browser_app["base_url"],
            }
        ]
    )
    second_page = await second_context.new_page()
    await second_page.goto(
        f"{browser_app['base_url']}/discover/exercises?search=Community%20Single%20Leg%20RDL"
    )
    await expect(
        second_page.get_by_role("link", name="Community Single Leg RDL")
    ).to_have_count(0)
    assert (await second_page.goto(page.url)).status == 404
    draft = page.url.split("?")[0]
    filters = "?search=Single&category=hypertrophy&offset=20"
    await page.goto(draft + filters)
    await page.set_viewport_size({"width": 390, "height": 844})
    await page.get_by_label("Public author name").fill("Coach R")
    await page.get_by_role("button", name="Preview publication").click()
    await expect(page.get_by_text("Slow hinge")).to_be_visible()
    preview_nav = page.get_by_role("navigation", name="Breadcrumb")
    await expect(preview_nav.get_by_role("link", name="Exercises")).to_have_attribute(
        "href", "/exercises" + filters
    )
    await page.get_by_role("link", name="Cancel").click()
    await expect(page).to_have_url(draft + filters)
    await page.get_by_label("Public author name").fill("Coach R")
    await page.get_by_role("button", name="Preview publication").click()
    await page.get_by_role("button", name="Publish Exercise").click()
    listing = page.url
    await expect(page.get_by_role("button", name="Save Exercise")).to_have_count(0)
    await expect(page.get_by_role("link", name="Open your Exercise")).to_have_attribute(
        "href", urlparse(draft).path
    )
    program = browser_app["base_url"] + "/programs/" + browser_app["program_id"]
    await page.goto(f"{program}/workouts/{workout_id}")
    await page.get_by_placeholder("Search exercises...").fill("Coach R")
    await page.locator("#exercise-results").get_by_text("By Coach R").click()
    await page.get_by_role("button", name="Add to Workout").click()
    await expect(
        page.get_by_role("link", name="Community Single Leg RDL · By Coach R")
    ).to_be_visible()
    await second_page.goto(listing)
    await expect(second_page.get_by_text("By Coach R", exact=False)).to_be_visible()
    await second_page.get_by_role("button", name="Save Exercise").click()
    await second_page.get_by_text("Report Exercise").click()
    await second_page.get_by_label("Reason").fill("Private feedback")
    await second_page.get_by_role("button", name="Submit private report").click()
    await expect(second_page.get_by_text("Report received")).to_be_visible()
    await second_page.get_by_role("button", name="Copy to Library").click()
    await expect(second_page.get_by_text("Private", exact=True)).to_be_visible()
    copy_url = second_page.url
    assert copy_url != draft
    progress = second_page.get_by_role("link", name="Track personal progress")
    archive_copy = second_page.get_by_role("button", name="Archive Exercise")
    assert (
        abs(
            (await progress.bounding_box())["y"]
            - (await archive_copy.bounding_box())["y"]
        )
        < 5
    )
    await archive_copy.click()
    await (
        second_page.get_by_role("dialog", name="Archive exercise?")
        .get_by_role("button", name="Archive", exact=True)
        .click()
    )
    await second_page.goto(listing)
    await second_page.get_by_role("button", name="Restore copy").click()
    await expect(second_page).to_have_url(copy_url)
    await second_page.goto(listing)
    await second_page.get_by_role("link", name="Open copy").click()
    await expect(second_page).to_have_url(copy_url)
    await page.goto(draft)
    await page.get_by_role("button", name="Withdraw Exercise").click()
    await second_page.reload()
    await expect(
        second_page.get_by_text("Slow hinge", exact=False).first
    ).to_be_visible()
    await second_page.goto(browser_app["base_url"] + "/programs/saved")
    await (
        second_page.get_by_role("navigation", name="Library destinations")
        .get_by_role("link", name="Exercises")
        .click()
    )
    await second_page.get_by_role("link", name="Saved", exact=True).click()
    await expect(second_page.get_by_text("Unavailable")).to_be_visible()
    published_draft = draft + "?from_published=true"
    await page.goto(published_draft)
    await page.get_by_role("button", name="Preview publication").click()
    await expect(preview_nav.get_by_role("link", name="Published")).to_have_attribute(
        "href", "/exercises/published"
    )
    await page.get_by_role("link", name="Cancel").click()
    await expect(page).to_have_url(published_draft)
    await page.get_by_role("button", name="Preview publication").click()
    await page.get_by_role("button", name="Republish Exercise").click()
    await expect(page).to_have_url(listing + "?from_published=true")
    await second_page.reload()
    await second_page.get_by_role("link", name="View Exercise").click()
    await expect(second_page).to_have_url(listing + "?from_saved=true")
    await second_page.get_by_role("button", name="Remove from Saved").click()
    await expect(second_page).to_have_url(browser_app["base_url"] + "/exercises/saved")


@pytest.mark.parametrize(
    ("viewport_name", "viewport"),
    [
        ("mobile", {"width": 390, "height": 844}),
        ("desktop", {"width": 1280, "height": 800}),
    ],
)
async def test_create_and_rediscover_custom_cardio_exercise(
    browser, browser_app, viewport_name, viewport
):
    exercise_name = f"Playwright Custom Rower {viewport_name}"
    corrected_name = f"Playwright Custom Rower Corrected {viewport_name}"
    description = "An unfamiliar rower console."

    engine = create_engine(browser_app["database_url"])
    with Session(engine) as db:
        other_user = User(
            google_id=f"cardio-other-{viewport_name}",
            email=f"cardio-other-{viewport_name}@example.test",
            email_verified=True,
            name=f"Cardio Other {viewport_name}",
        )
        db.add(other_user)
        db.flush()
        other_user_id = other_user.id
        db.commit()
    engine.dispose()

    other_cookie_payload = base64.b64encode(
        json.dumps({"user_id": other_user_id}).encode("utf-8")
    )
    other_session_cookie = (
        TimestampSigner("playwright-test-secret")
        .sign(other_cookie_payload)
        .decode("utf-8")
    )

    context = await browser.new_context(viewport=viewport)
    await context.add_cookies(
        [
            {
                "name": "session",
                "value": browser_app["session_cookie"],
                "url": browser_app["base_url"],
            }
        ]
    )
    page = await context.new_page()
    await page.goto(f"{browser_app['base_url']}/exercises/new")
    await expect(page.locator('select[name="category"]')).to_be_visible()
    await expect(page.locator("[data-region]").first).to_be_visible()
    await expect(page.locator('select[name="activity_type"]')).to_be_hidden()
    await page.get_by_role("radio", name="Cardio").check()
    await expect(page.locator('select[name="category"]')).to_be_hidden()
    await expect(page.locator("[data-region]").first).to_be_hidden()
    await expect(page.locator('select[name="activity_type"]')).to_be_visible()
    await expect(
        page.locator('input[name="measurements"][value="distance"]')
    ).to_be_hidden()
    await page.locator('input[name="name"]').fill(exercise_name)
    await page.get_by_role("button", name="Create Exercise").click()
    await expect(page.get_by_text("Select an activity type").last).to_be_visible()
    await page.locator('select[name="activity_type"]').select_option("other")
    for measurement in ("distance", "power", "heart_rate"):
        await expect(
            page.locator(f'input[name="measurements"][value="{measurement}"]')
        ).to_be_visible()
    await page.locator('select[name="equipment"]').select_option("machine")
    await expect(page.locator("#move-meta")).to_have_text("Cardio · Other · Machine")
    await page.locator('textarea[name="description"]').fill(description)
    await page.locator('textarea[name="instructions"]').fill(
        "Set the damper to five\nKeep the stroke long"
    )
    await page.locator('input[name="video_url"]').fill(
        "https://example.test/custom-rower"
    )
    await page.locator('input[name="measurements"][value="distance"]').check()
    await page.locator('input[name="measurements"][value="power"]').check()
    await page.locator('input[name="measurements"][value="heart_rate"]').check()
    await page.get_by_role("radio", name="Strength").check()
    await expect(page.locator('select[name="category"]')).to_be_visible()
    await expect(page.locator("[data-region]").first).to_be_visible()
    await expect(page.locator('select[name="activity_type"]')).to_be_hidden()
    await page.get_by_role("radio", name="Cardio").check()
    await page.get_by_role("button", name="Create Exercise").click()
    await expect(page).to_have_url(f"{browser_app['base_url']}/exercises")
    await page.goto(f"{browser_app['base_url']}/exercises/new")
    await page.get_by_role("radio", name="Cardio").check()
    await page.locator('select[name="activity_type"]').select_option("other")
    await page.locator('input[name="name"]').fill(exercise_name)
    await page.locator('select[name="equipment"]').select_option("machine")
    await page.locator('textarea[name="description"]').fill(
        "A duplicate rower entry that must remain editable."
    )
    await page.locator('textarea[name="instructions"]').fill("Duplicate rower setup")
    await page.locator('input[name="measurements"][value="distance"]').check()
    await page.locator('input[name="measurements"][value="calories"]').check()
    await page.get_by_role("button", name="Create Exercise").click()
    await expect(page.get_by_text(f"{exercise_name}' already exists")).to_be_visible()
    await expect(page.get_by_role("radio", name="Cardio")).to_be_checked()
    await expect(page.locator('select[name="activity_type"]')).to_have_value("other")
    await expect(page.locator('select[name="equipment"]')).to_have_value("machine")
    await expect(page.locator('textarea[name="description"]')).to_have_value(
        "A duplicate rower entry that must remain editable."
    )
    await expect(page.locator('textarea[name="instructions"]')).to_have_value(
        "Duplicate rower setup"
    )
    await expect(
        page.locator('input[name="measurements"][value="distance"]')
    ).to_be_checked()
    await expect(
        page.locator('input[name="measurements"][value="calories"]')
    ).to_be_checked()
    await page.locator('input[name="name"]').fill(corrected_name)
    await page.get_by_role("button", name="Create Exercise").click()
    await expect(page).to_have_url(f"{browser_app['base_url']}/exercises")
    standard_name = f"Playwright Equipment-Free Walk {viewport_name}"
    await page.goto(f"{browser_app['base_url']}/exercises/new")
    await page.get_by_role("radio", name="Cardio").check()
    await page.get_by_label("Activity").select_option("other")
    await page.get_by_label("Floors climbed").check()
    await page.get_by_label("Activity").select_option("walking")
    await expect(page.get_by_label("Floors climbed")).to_be_hidden()
    await page.get_by_label("Exercise Name").fill(standard_name)
    await page.get_by_role("button", name="Create Exercise").click()
    await expect(page).to_have_url(f"{browser_app['base_url']}/exercises")
    await page.get_by_role("link", name=standard_name).click()
    await expect(page.get_by_text("Distance (km)")).to_be_visible()
    await expect(page.get_by_text("Floors climbed")).to_have_count(0)
    await expect(
        page.get_by_text("Barbell", exact=True).filter(visible=True)
    ).to_have_count(0)
    await expect(
        page.get_by_text("Required equipment · Requirements unknown")
    ).to_be_visible()
    await page.goto(f"{browser_app['base_url']}/exercises")
    await page.get_by_role("link", name=exercise_name).click()
    await expect(page.get_by_role("heading", name=exercise_name)).to_be_visible()
    await expect(page.get_by_text("cardio", exact=True).first).to_be_visible()
    await expect(page.get_by_text("Other", exact=True).first).to_be_visible()
    await expect(page.get_by_text("Supported measurements")).to_be_visible()
    await expect(page.get_by_text("Distance (km)")).to_be_visible()
    await expect(page.get_by_text("Average power (W)")).to_be_visible()
    await expect(page.get_by_text("Average heart rate (bpm)")).to_be_visible()
    await expect(page.get_by_text("Private", exact=True)).to_be_visible()
    await expect(
        page.get_by_role("paragraph").filter(has_text=description)
    ).to_be_visible()
    await expect(
        page.get_by_role("paragraph").filter(has_text="Set the damper to five")
    ).to_be_visible()
    await expect(
        page.get_by_role("paragraph").filter(has_text="Keep the stroke long")
    ).to_be_visible()
    await expect(page.get_by_role("region", name="Muscles worked")).to_have_count(0)
    await expect(page.get_by_role("link", name="Watch Demo")).to_have_attribute(
        "href", "https://example.test/custom-rower"
    )
    second_context = await browser.new_context(viewport=viewport)
    await second_context.add_cookies(
        [
            {
                "name": "session",
                "value": other_session_cookie,
                "url": browser_app["base_url"],
            }
        ]
    )
    second_page = await second_context.new_page()
    await second_page.goto(f"{browser_app['base_url']}/exercises")
    await expect(second_page.get_by_role("link", name=exercise_name)).to_have_count(0)
    assert (await second_page.goto(page.url)).status == 404


async def test_removing_prescribed_exercise_keeps_order_and_session_history(
    browser,
    browser_app,
):
    context = await browser.new_context()
    await context.add_cookies(
        [
            {
                "name": "session",
                "value": browser_app["session_cookie"],
                "url": browser_app["base_url"],
            }
        ]
    )
    page = await context.new_page()
    await page.goto(f"{browser_app['base_url']}/programs")
    await page.get_by_role("link", name="Browser Test Program").click()
    await (
        page.get_by_role("main")
        .get_by_role("link", name="Browser Test Workout")
        .click()
    )
    prescription_links = page.locator("a[href^='/discover/exercises/']")
    await expect(prescription_links).to_have_count(2)
    await expect(prescription_links.nth(0)).to_have_text("Playwright Bench Press")
    await expect(prescription_links.nth(1)).to_have_text("Playwright Back Squat")
    bench_card = page.locator("[data-workout-exercise-id]").filter(
        has=page.get_by_role("link", name="Playwright Bench Press")
    )
    page.once("dialog", lambda dialog: dialog.accept())
    anchor = await bench_card.get_attribute("data-workout-exercise-id")
    await page.goto(f"{page.url}#exercise-{anchor}")
    await expect(bench_card.get_by_role("button", name="Move down")).to_be_visible()
    await bench_card.get_by_role("button", name="Remove Playwright Bench Press").click()
    remaining_links = page.locator("a[href^='/discover/exercises/']")
    await expect(remaining_links).to_have_count(1)
    await expect(remaining_links.first).to_have_text("Playwright Back Squat")
    await expect(page.get_by_text("No exercises yet")).to_have_count(0)
    await page.goto(
        f"{browser_app['base_url']}/sessions/{browser_app['current_session_id']}"
    )
    await expect(
        page.get_by_role("link", name="View Playwright Bench Press", exact=True)
    ).to_be_visible()
    results = page.locator("details").filter(
        has=page.get_by_label("Set results for Playwright Bench Press")
    )
    await expect(results.get_by_text("62 kg", exact=True)).to_be_visible()
    await expect(results.get_by_text("11 reps", exact=True)).to_be_visible()


async def test_archive_conflict_and_independent_restore_preserve_history(
    browser, browser_app
):
    engine = create_engine(browser_app["database_url"])
    with Session(engine) as db:
        active_sessions = db.scalars(
            select(WorkoutSession).where(WorkoutSession.finished_at.is_(None))
        ).all()
        for active_session in active_sessions:
            db.delete(active_session)
        if active_sessions:
            db.commit()
    engine.dispose()

    context = await browser.new_context()
    await context.add_cookies(
        [
            {
                "name": "session",
                "value": browser_app["session_cookie"],
                "url": browser_app["base_url"],
            }
        ]
    )
    page = await context.new_page()
    await page.goto(f"{browser_app['base_url']}/programs")
    await page.get_by_role("link", name="Browser Test Program").click()
    program_url = page.url
    await (
        page.get_by_role("main")
        .get_by_role("link", name="Browser Test Workout")
        .click()
    )
    await start_workout(page.get_by_role("button", name="Start workout"))
    active_session_url = page.url
    await expect(
        page.get_by_role("heading", name="Browser Test Workout")
    ).to_be_visible()
    await page.goto(program_url)
    await page.get_by_role("button", name="Archive program").click()
    blocked = page.get_by_role("dialog", name="Session in progress")
    await expect(blocked).to_be_visible()
    await expect(page).to_have_url(program_url)
    await blocked.get_by_role("link", name="Resume workout").click()
    await expect(page).to_have_url(active_session_url)
    await confirm_finish(page)
    await expect(page.get_by_role("link", name="Playwright Back Squat")).to_be_visible()
    await page.goto(program_url)
    await page.get_by_role("link", name="New workout").first.click()
    await page.get_by_label("Workout Name").fill("Independent Archived Workout")
    await page.get_by_role("button", name="Create Workout").click()
    await page.wait_for_url(re.compile(r"/workouts/[a-f0-9-]{36}$"))
    await page.get_by_role("link", name="Browser Test Program").click()
    await page.get_by_role("link", name="Independent Archived Workout").click()
    await page.get_by_role("button", name="Archive Workout").click()
    await (
        page.get_by_role("dialog", name="Archive workout?")
        .get_by_role("button", name="Archive", exact=True)
        .click()
    )
    await page.get_by_role("link", name="Archived Workouts", exact=True).click()
    await page.get_by_role("link", name="Independent Archived Workout").click()
    await expect(page.get_by_text("Archived Workout", exact=True)).to_be_visible()
    await expect(page.get_by_role("button", name="Start workout")).to_have_count(0)
    await page.goto(program_url)
    await confirm_program_action(page, "Archive program")
    await page.get_by_role("link", name="Programs", exact=True).click()
    await page.get_by_role("link", name="Archived", exact=True).click()
    await page.get_by_role("link", name="Browser Test Program").click()
    await page.get_by_role("button", name="Restore Program").click()
    await expect(
        page.get_by_role("main").get_by_role("link", name="Browser Test Workout")
    ).to_be_visible()
    await expect(
        page.get_by_role("link", name="Independent Archived Workout")
    ).to_have_count(0)
    await page.get_by_role("link", name="Archived Workouts", exact=True).click()
    await expect(
        page.get_by_role("link", name="Independent Archived Workout")
    ).to_be_visible()
    await page.goto(
        f"{browser_app['base_url']}/sessions/{browser_app['current_session_id']}"
    )
    await expect(
        page.get_by_role("link", name="View Playwright Bench Press", exact=True)
    ).to_be_visible()
    results = page.locator("details").filter(
        has=page.get_by_label("Set results for Playwright Bench Press")
    )
    await expect(results.get_by_text("62 kg", exact=True)).to_be_visible()


async def test_set_suggestions_validation_finish_and_abandon_paths(
    browser, browser_app
):
    engine = create_engine(browser_app["database_url"])
    with Session(engine) as db:
        active_sessions = db.scalars(
            select(WorkoutSession).where(WorkoutSession.finished_at.is_(None))
        ).all()
        for active_session in active_sessions:
            db.delete(active_session)
        if active_sessions:
            db.commit()
    engine.dispose()

    context = await browser.new_context()
    await context.add_cookies(
        [
            {
                "name": "session",
                "value": browser_app["session_cookie"],
                "url": browser_app["base_url"],
            }
        ]
    )
    page = await context.new_page()
    base_url = browser_app["base_url"]
    await page.goto(f"{base_url}/programs/new")
    await page.get_by_label("Program Name").fill("Recording Paths Program")
    await page.get_by_role("button", name="Create Program").click()
    await page.wait_for_url(re.compile(r"/programs/[a-f0-9-]{36}$"))
    program_url = page.url
    await page.get_by_role("link", name="New workout").first.click()
    await page.get_by_label("Workout Name").fill("Recording Paths Day")
    await page.get_by_role("button", name="Create Workout").click()
    await page.wait_for_url(re.compile(r"/workouts/[a-f0-9-]{36}$"))
    await page.get_by_role("link", name="Recording Paths Program").click()
    await page.get_by_role("link", name="Recording Paths Day").click()
    recording_workout_url = page.url

    async def add_exercise(name, sets, reps):
        await page.get_by_placeholder("Search exercises...").fill(name)
        exercise = page.get_by_role("button", name=name)
        await expect(exercise).to_be_visible()
        await exercise.click()
        await page.locator('input[name="sets"]').fill(str(sets))
        await page.locator('input[name="reps"]').fill(str(reps))
        await page.get_by_role("button", name="Add to Workout").click()

    await add_exercise("Playwright Bench Press", 3, 10)
    await add_exercise("Playwright Back Squat", 1, 8)
    engine = create_engine(browser_app["database_url"])
    with Session(engine) as db:
        user = db.query(User).filter_by(email="playwright@example.test").one()
        workout_id = recording_workout_url.rstrip("/").split("/")[-1]
        workout_exercises = db.scalars(
            select(WorkoutExercise)
            .where(WorkoutExercise.workout_id == workout_id)
            .order_by(WorkoutExercise.position)
        ).all()
        prior = WorkoutSession(
            user_id=user.id,
            workout_id=workout_id,
            started_at=datetime(2026, 12, 1, 10),
            finished_at=datetime(2026, 12, 1, 11),
        )
        db.add(prior)
        db.flush()
        db.add_all(
            [
                SessionSet(
                    session_id=prior.id,
                    workout_exercise_id=workout_exercises[0].id,
                    set_number=1,
                    completed=True,
                    completed_at=datetime(2026, 12, 1, 10, 15),
                    weight_kg=60,
                    reps_completed=6,
                ),
                SessionSet(
                    session_id=prior.id,
                    workout_exercise_id=workout_exercises[0].id,
                    set_number=2,
                    completed=True,
                    completed_at=datetime(2026, 12, 1, 10, 20),
                    weight_kg=55,
                    reps_completed=8,
                ),
                SessionSet(
                    session_id=prior.id,
                    workout_exercise_id=workout_exercises[0].id,
                    set_number=3,
                ),
                SessionSet(
                    session_id=prior.id,
                    workout_exercise_id=workout_exercises[1].id,
                    set_number=1,
                    completed=True,
                    completed_at=datetime(2026, 12, 1, 10, 25),
                    weight_kg=0,
                    reps_completed=0,
                ),
            ]
        )
        db.commit()
    engine.dispose()
    await start_workout(page.get_by_role("button", name="Start workout"))
    bench = page.locator("#exercise-list > [data-exercise-card]").filter(
        has=page.get_by_role("link", include_hidden=True, name="Playwright Bench Press")
    )
    squat = page.locator("#exercise-list > [data-exercise-card]").filter(
        has=page.get_by_role("link", include_hidden=True, name="Playwright Back Squat")
    )
    bench_weight = bench.locator('input[name="weight_kg"]')
    bench_reps = bench.locator('input[name="reps_completed"]')
    await expect(bench_weight.nth(0)).to_have_attribute("placeholder", "60")
    await expect(bench_reps.nth(0)).to_have_attribute("placeholder", "6")
    comparison = bench.locator(".set-comparison:visible")
    await expect(comparison).to_contain_text("Last time")
    await expect(comparison).to_contain_text("60 kg · 6 reps")
    await expect(comparison).to_contain_text("Target 10 reps")
    await expect(comparison).to_contain_text("Aim for 7 reps at 60 kg")
    await page.get_by_role("button", name="Use last").click()
    await expect(bench_reps.nth(0)).to_have_value("6")
    await bench_weight.nth(0).fill("65")
    await bench_reps.nth(0).fill("9")
    await page.get_by_role("button", name="Log set 1").click()
    await expect(bench.locator('[data-set-number="1"] [role="status"]')).to_have_text(
        "Saved."
    )
    await expect(bench_weight.nth(0)).to_have_value("65")
    await expect(bench_weight.nth(1)).to_have_attribute("placeholder", "55")
    await bench_weight.nth(1).fill("-5")
    await bench_reps.nth(1).fill("8")
    await page.get_by_role("button", name="Log set 2").click()
    await expect(bench.locator('[data-set-number="2"] [role="status"]')).to_have_text(
        "Could not save this set. Try again."
    )
    await expect(bench_weight.nth(1)).to_be_enabled()
    await bench_weight.nth(1).fill("50")
    await page.get_by_role("button", name="Retry set 2").click()
    await expect(bench.locator('[data-set-number="2"] [role="status"]')).to_have_text(
        "Saved."
    )
    await expect(bench_weight.nth(1)).to_have_value("50")
    await expect(bench_weight.nth(2)).to_have_attribute("placeholder", "50")
    await jump_to(squat)
    squat_weight = squat.locator('input[name="weight_kg"]')
    squat_reps = squat.locator('input[name="reps_completed"]')
    await expect(squat_weight).to_have_attribute("placeholder", "0")
    await expect(squat_reps).to_have_attribute("placeholder", "0")
    await page.get_by_role("button", name="Log set 1").click()
    await expect(squat.locator('[data-set-number="1"] [role="status"]')).to_have_text(
        "Saved."
    )
    await expect(squat_weight).to_have_value("0")
    await expect(squat_reps).to_have_value("0")
    await confirm_finish(page)
    await expect(page.get_by_text("2/3 sets", exact=False)).to_be_visible()
    await expect(page.get_by_text("1/1 sets", exact=False)).to_be_visible()
    await expect(page.get_by_text("50 kg", exact=True)).to_be_visible()
    await expect(page.get_by_text("— kg", exact=True)).to_be_visible()
    await expect(page.get_by_text("— reps", exact=True)).to_be_visible()
    await page.goto(program_url)
    await page.get_by_role("link", name="New workout").first.click()
    await page.get_by_label("Workout Name").fill("After Abandon Day")
    await page.get_by_role("button", name="Create Workout").click()
    await page.wait_for_url(re.compile(r"/workouts/[a-f0-9-]{36}$"))
    await page.get_by_role("link", name="Recording Paths Program").click()
    await page.get_by_role("link", name="After Abandon Day").click()
    await add_exercise("Playwright Bench Press", 1, 5)
    await start_workout(page.get_by_role("button", name="Start workout"))
    await expect(page.get_by_role("heading", name="After Abandon Day")).to_be_visible()
    await discard_workout(page)
    await expect(page).to_have_url(f"{base_url}/sessions")
    await page.goto(recording_workout_url)
    await start_workout(page.get_by_role("button", name="Start workout"))
    await expect(
        page.get_by_role("heading", name="Recording Paths Day")
    ).to_be_visible()


async def test_session_history_links_summaries_deletion_and_empty_state(
    browser, browser_app
):
    engine = create_engine(browser_app["database_url"])
    with Session(engine) as db:
        active_sessions = db.scalars(
            select(WorkoutSession).where(WorkoutSession.finished_at.is_(None))
        ).all()
        for active_session in active_sessions:
            db.delete(active_session)
        other_user = User(
            google_id="empty-history-user",
            email="empty-history@example.test",
            email_verified=True,
            name="Empty History User",
        )
        db.add(other_user)
        db.flush()
        other_user_id = other_user.id
        db.commit()
    engine.dispose()

    empty_user_cookie = (
        TimestampSigner("playwright-test-secret")
        .sign(base64.b64encode(json.dumps({"user_id": other_user_id}).encode("utf-8")))
        .decode("utf-8")
    )

    context = await browser.new_context()
    await context.add_cookies(
        [
            {
                "name": "session",
                "value": browser_app["session_cookie"],
                "url": browser_app["base_url"],
            }
        ]
    )
    page = await context.new_page()
    base_url = browser_app["base_url"]
    await page.goto(f"{base_url}/programs/new")
    await page.get_by_label("Program Name").fill("History Journey Program")
    await page.get_by_role("button", name="Create Program").click()
    await page.get_by_role("link", name="New workout").first.click()
    await page.get_by_label("Workout Name").fill("History Journey Day")
    await page.get_by_role("button", name="Create Workout").click()
    await page.wait_for_url(re.compile(r"/workouts/[a-f0-9-]{36}$"))
    await page.get_by_role("link", name="History Journey Program").click()
    await page.get_by_role("link", name="History Journey Day").click()
    await page.get_by_placeholder("Search exercises...").fill("Playwright Bench Press")
    await page.get_by_role("button", name="Playwright Bench Press").click()
    await page.locator('input[name="sets"]').fill("1")
    await page.locator('input[name="reps"]').fill("8")
    await page.get_by_role("button", name="Add to Workout").click()
    await start_workout(page.get_by_role("button", name="Start workout"))
    active_url = page.url
    await page.goto(f"{base_url}/sessions")
    active_row = page.get_by_role("main").locator(
        f'a[href="{active_url.removeprefix(base_url)}"]'
    )
    await expect(active_row.get_by_text("In Progress", exact=True)).to_be_visible()
    await active_row.click()
    await expect(
        page.get_by_role("heading", name="History Journey Day")
    ).to_be_visible()
    await page.get_by_role("button", name="Workout options").click()
    await expect(page.get_by_role("button", name="Discard workout")).to_be_visible()
    await page.keyboard.press("Escape")
    weight = page.locator('input[name="weight_kg"]')
    reps = page.locator('input[name="reps_completed"]')
    await weight.fill("50")
    await reps.fill("8")
    await page.get_by_role("button", name="Log set 1").click()
    await expect(
        page.get_by_role("heading", name="All exercises logged")
    ).to_be_visible()
    await confirm_finish(page)
    await expect(page.get_by_text("Workout complete", exact=True)).to_be_visible()
    await expect(page.get_by_role("link", name="Done", exact=True)).to_have_attribute(
        "href", "/"
    )
    finished_url = page.url
    finished_session_id = finished_url.rstrip("/").split("/")[-1]
    await expect(
        page.get_by_role("group", name="Strength totals").get_by_text(
            "400 kg", exact=True
        )
    ).to_be_visible()
    await expect(page.get_by_text("Volume", exact=True).first).to_be_visible()
    await page.goto(f"{base_url}/programs")
    await page.get_by_role("link", name="History Journey Program").click()
    await page.get_by_role("link", name="History Journey Day").click()
    await start_workout(page.get_by_role("button", name="Start workout"))
    second_active_url = page.url
    second_active_id = second_active_url.rstrip("/").split("/")[-1]
    assert second_active_id != finished_session_id
    await page.goto(f"{base_url}/sessions")
    active_row = page.get_by_role("main").locator(
        f'a[href="/sessions/{second_active_id}"]'
    )
    finished_row = page.locator(f'a[href="/sessions/{finished_session_id}"]')
    await expect(active_row.get_by_text("In Progress", exact=True)).to_be_visible()
    await expect(finished_row.get_by_text("Done", exact=True)).to_be_visible()
    await finished_row.click()
    await expect(page.get_by_role("link", name="Done", exact=True)).to_have_count(0)
    await expect(
        page.get_by_role("heading", name="History Journey Day")
    ).to_be_visible()
    await expect(
        page.get_by_role("group", name="Strength totals").get_by_text(
            "400 kg", exact=True
        )
    ).to_be_visible()
    await expect(page.get_by_text("8 reps", exact=True)).to_be_visible()
    await page.get_by_role("button", name="Delete session", exact=True).click()
    delete = page.get_by_role("dialog", name="Delete session?")
    await expect(delete).to_contain_text("can’t be undone")
    await delete.get_by_role("button", name="Delete session").click()
    await expect(page).to_have_url(f"{base_url}/sessions")
    await expect(active_row.get_by_text("In Progress", exact=True)).to_be_visible()
    await expect(finished_row).to_have_count(0)
    missing = await page.request.get(finished_url)
    assert missing.status == 404
    await active_row.click()
    await expect(page).to_have_url(second_active_url)
    await weight.fill("55")
    await reps.fill("7")
    await page.get_by_role("button", name="Log set 1").click()
    await expect(
        page.get_by_role("heading", name="All exercises logged")
    ).to_be_visible()

    empty_context = await browser.new_context()
    await empty_context.add_cookies(
        [
            {
                "name": "session",
                "value": empty_user_cookie,
                "url": base_url,
            }
        ]
    )
    empty_page = await empty_context.new_page()
    await empty_page.goto(f"{base_url}/sessions")
    await expect(empty_page.get_by_role("searchbox")).to_be_visible()
    await expect(empty_page.get_by_role("button", name="Records")).to_be_visible()
    await expect(empty_page.get_by_text("No sessions yet")).to_be_visible()
    await empty_page.get_by_role("link", name="Go to Library").click()
    await expect(empty_page).to_have_url(f"{base_url}/programs")
    destinations = empty_page.get_by_role("navigation", name="Library destinations")
    await expect(destinations.locator('[aria-current="page"]')).to_have_text("Current")


async def test_active_session_completions_move_to_bottom_and_preserve_order(
    browser,
    browser_app,
):
    engine = create_engine(browser_app["database_url"])
    with Session(engine) as db:
        active_sessions = db.scalars(
            select(WorkoutSession).where(WorkoutSession.finished_at.is_(None))
        ).all()
        for active_session in active_sessions:
            db.delete(active_session)
        user = db.query(User).filter_by(email="playwright@example.test").one()
        program = Program(user_id=user.id, name="Session Order Program")
        db.add(program)
        db.flush()
        workout = Workout(program_id=program.id, name="Session Order Workout")
        db.add(workout)
        db.flush()
        exercises = [
            Exercise(
                name=f"Session Order Exercise {index}",
                category=ExerciseCategory.STRENGTH,
                equipment=Equipment.BARBELL,
            )
            for index in range(4)
        ]
        db.add_all(exercises)
        db.flush()
        workout_exercises = [
            WorkoutExercise(
                workout_id=workout.id,
                exercise_id=exercise.id,
                position=index,
                sets=2 if index == 1 else 1,
                reps=8,
            )
            for index, exercise in enumerate(exercises, start=1)
        ]
        db.add_all(workout_exercises)
        db.commit()
        workout_id = workout.id
        program_id = program.id
        workout_exercise_ids = [item.id for item in workout_exercises]
        exercise_names = [exercise.name for exercise in exercises]
    engine.dispose()

    context = await browser.new_context(viewport={"width": 1280, "height": 1800})
    await context.add_cookies(
        [
            {
                "name": "session",
                "value": browser_app["session_cookie"],
                "url": browser_app["base_url"],
            }
        ]
    )
    page = await context.new_page()
    await page.goto(f"{browser_app['base_url']}/programs")
    await page.get_by_role("link", name="Session Order Program").click()
    await page.get_by_role("link", name="Session Order Workout").click()
    await start_workout(page.get_by_role("button", name="Start workout"))
    cards = page.locator("#exercise-list > [data-exercise-card]")
    await expect(cards).to_have_count(4)
    await expect(cards.nth(0).get_by_role("link")).to_have_text(exercise_names[0])
    completed_card = page.locator(f"#exercise-{workout_exercise_ids[0]}")
    first_set_status = completed_card.locator('[data-set-number="1"] [role="status"]')
    await page.get_by_role("button", name="Log set 1").click()
    await expect(first_set_status).to_have_text("Saved.")
    await expect(completed_card).not_to_have_attribute("data-completed", "")
    queue = page.locator("#session-order li")
    await reorder_workout(page)
    await expect(queue.first.get_by_title("Drag to reorder")).to_be_visible()
    await page.get_by_role("button", name="Done", exact=True).click()
    assert (
        await cards.evaluate_all("items => items.map(item => item.dataset.exerciseId)")
        == workout_exercise_ids
    )
    await page.get_by_role("button", name="Log set 2").click()
    await expect(
        completed_card.locator('[data-set-number="2"] [role="status"]')
    ).to_have_text("Saved.")
    await expect(completed_card).to_have_attribute("data-completed", "")
    await expect(cards.first).to_be_focused()
    await expect(cards.first.get_by_role("link")).to_be_in_viewport()
    expected_order = [
        workout_exercise_ids[1],
        workout_exercise_ids[2],
        workout_exercise_ids[3],
        workout_exercise_ids[0],
    ]
    assert (
        await cards.evaluate_all("items => items.map(item => item.dataset.exerciseId)")
        == expected_order
    )
    await reorder_workout(page)
    await expect(queue.last.get_by_title("Drag to reorder")).to_have_count(0)
    source = queue.first.get_by_text("01", exact=True)
    target_card = queue.nth(2)
    target_box = await target_card.bounding_box()
    assert target_box is not None
    async with page.expect_response(
        lambda response: response.url.endswith("/order")
    ) as order_response:
        await source.drag_to(
            target_card,
            target_position={
                "x": target_box["width"] / 2,
                "y": target_box["height"] - 4,
            },
        )
    assert (await order_response.value).status == 200
    expected_order = [
        workout_exercise_ids[2],
        workout_exercise_ids[3],
        workout_exercise_ids[1],
        workout_exercise_ids[0],
    ]
    actual_order = await cards.evaluate_all(
        "items => items.map(item => item.dataset.exerciseId)"
    )
    assert actual_order == expected_order, actual_order
    await queue.first.get_by_role("link").click()
    second_completed = page.locator(f"#exercise-{workout_exercise_ids[2]}")
    await page.get_by_role("button", name="Log set 1").click()
    await expect(
        second_completed.locator('[data-set-number="1"] [role="status"]')
    ).to_have_text("Saved.")
    expected_order = [
        workout_exercise_ids[3],
        workout_exercise_ids[1],
        workout_exercise_ids[0],
        workout_exercise_ids[2],
    ]
    assert (
        await cards.evaluate_all("items => items.map(item => item.dataset.exerciseId)")
        == expected_order
    )
    await reorder_workout(page)
    await expect(queue.last.get_by_title("Drag to reorder")).to_have_count(0)
    await jump_to(completed_card)
    await page.get_by_role("button", name="Edit set 1").click()
    completed_first_set = completed_card.locator('[data-set-number="1"]')
    weight = completed_first_set.locator('input[name="weight_kg"]')
    reps = completed_first_set.locator('input[name="reps_completed"]')
    await weight.fill("62")
    await reps.fill("9")
    await page.get_by_role("button", name="Save set 1").click()
    await expect(completed_first_set.get_by_role("status")).to_have_text("Saved.")
    assert (
        await cards.evaluate_all("items => items.map(item => item.dataset.exerciseId)")
        == expected_order
    )
    await page.reload()
    cards = page.locator("#exercise-list > [data-exercise-card]")
    assert (
        await cards.evaluate_all("items => items.map(item => item.dataset.exerciseId)")
        == expected_order
    )
    session_url = page.url
    await page.goto(
        f"{browser_app['base_url']}/programs/{program_id}/workouts/{workout_id}"
    )
    await start_workout(page.get_by_role("button", name="Start workout"))
    await expect(page).to_have_url(session_url)
    cards = page.locator("#exercise-list > [data-exercise-card]")
    assert (
        await cards.evaluate_all("items => items.map(item => item.dataset.exerciseId)")
        == expected_order
    )
    await expect(
        page.locator(f"#exercise-{workout_exercise_ids[0]}")
    ).to_have_attribute("data-completed", "")
    await expect(
        page.locator(f"#exercise-{workout_exercise_ids[2]}")
    ).to_have_attribute("data-completed", "")
    db_engine = create_engine(browser_app["database_url"])
    try:
        with Session(db_engine) as db:
            workout_session = db.get(WorkoutSession, page.url.rsplit("/", 1)[-1])
            assert workout_session is not None
            assert workout_session.exercise_order == expected_order
            persisted_prescription = db.scalars(
                select(WorkoutExercise)
                .where(WorkoutExercise.workout_id == workout_id)
                .order_by(WorkoutExercise.position)
            ).all()
            assert [item.id for item in persisted_prescription] == workout_exercise_ids
    finally:
        db_engine.dispose()
    await confirm_finish(page)
    assert page.url.endswith(f"/sessions/{session_url.rsplit('/', 1)[-1]}")
    await expect(page.locator("#exercise-list")).to_have_count(0)

    async def expect_finished_order(order):
        finished_names = page.locator(".report-exercise .report-name")
        await expect(finished_names).to_have_text(
            [exercise_names[index] for index in order]
        )
        await expect(
            page.locator("main a[href^='/discover/exercises/']")
        ).to_have_count(len(exercise_names))
        await expect(page.get_by_title("Drag to reorder")).to_have_count(0)

    await expect_finished_order([3, 1, 0, 2])
    await expect(page.get_by_role("button", name="Delete")).to_be_visible()
    await page.goto(
        f"{browser_app['base_url']}/programs/{program_id}/workouts/{workout_id}"
    )
    await start_workout(page.get_by_role("button", name="Start workout"))
    second_cards = page.locator("#exercise-list > [data-exercise-card]")
    completion_order = [3, 1, 0, 2]
    for exercise_index in completion_order:
        exercise_id = workout_exercise_ids[exercise_index]
        card = page.locator(f"#exercise-{exercise_id}")
        await jump_to(card)
        set_count = 2 if exercise_index == 0 else 1
        for set_number in range(1, set_count + 1):
            await page.get_by_role("button", name=f"Log set {set_number}").click()
            await expect(
                card.locator(f'[data-set-number="{set_number}"] [role="status"]')
            ).to_have_text("Saved.")
    assert await second_cards.evaluate_all(
        "items => items.map(item => item.dataset.exerciseId)"
    ) == [workout_exercise_ids[index] for index in completion_order]
    await confirm_finish(page)
    await expect_finished_order(completion_order)


@pytest.mark.parametrize("width", [390, 1280])
async def test_private_exercise_live_roles_and_retry(browser, browser_app, width):
    page = await browser.new_page(viewport={"width": width, "height": 844})
    page.set_default_timeout(4000)
    base = browser_app["base_url"]
    await page.context.add_cookies(
        [dict(name="session", value=browser_app["session_cookie"], url=base)]
    )
    await page.goto(base + "/exercises/new")
    await page.get_by_label("Exercise Name").fill("   ")
    equipment = page.get_by_role("combobox", name="Equipment", exact=True)
    await expect(equipment).to_have_value("")
    preview = page.locator("#move-meta")
    await expect(preview).to_have_text("Strength")
    await equipment.select_option("barbell")
    await expect(preview).to_have_text("Strength · Barbell")
    await page.get_by_label("Set target").select_option("seconds")
    await expect(preview).to_have_text("Timed strength · Barbell")
    await page.get_by_text("Required equipment", exact=True).first.click()
    await page.get_by_role("checkbox", name="Plates", exact=True).uncheck()
    arm_button = page.locator('[data-region="forearms"]')
    figure = await page.locator(".region-editor svg").bounding_box()
    muscles = await page.locator(".region-options").bounding_box()
    if width == 390:
        assert figure["y"] + figure["height"] <= muscles["y"]
    else:
        assert figure["x"] + figure["width"] <= muscles["x"]
    await arm_button.press("Space")
    await expect(arm_button).to_contain_text("Primary")
    await page.get_by_role("button", name="Secondary", exact=True).click()
    await arm_button.click()
    await expect(arm_button).to_contain_text("Secondary")
    arm = page.locator('svg use[href$="#forearm_back"]').last
    await expect(arm).to_have_css("fill", "rgb(250, 204, 21)")
    save = page.get_by_role("button", name="Create Exercise")
    await save.click()
    await expect(page.get_by_text("Name is required")).to_be_visible()
    await expect(preview).to_have_text("Timed strength · Barbell")
    await expect(
        page.get_by_text("At least one primary muscle is required")
    ).to_be_visible()
    await expect(arm).to_have_css("fill", "rgb(250, 204, 21)")
    await page.get_by_role("button", name="Primary", exact=True).click()
    await arm_button.click()
    await expect(arm).to_have_css("fill", "rgb(239, 68, 68)")
    name = f"Lever curl {width}"
    await page.get_by_label("Exercise Name").fill(name)
    await expect(page.get_by_role("heading", name=name)).to_be_visible()
    await save.click()
    await expect(page.get_by_role("alert")).to_contain_text("Plates")
    await page.get_by_role("checkbox", name="Plates", exact=True).check()
    await save.click()
    await page.get_by_role("link", name=name).click()
    archive = page.get_by_role("button", name="Archive Exercise", exact=True)
    restore = page.get_by_role("button", name="Restore Exercise", exact=True)
    await expect(archive).to_be_visible()
    await page.wait_for_load_state("domcontentloaded")
    await archive.click()
    confirmation = page.get_by_role("dialog", name="Archive exercise?")
    await confirmation.get_by_role("button", name="Cancel").click()
    await expect(archive).to_be_focused()
    await archive.click()
    await confirmation.get_by_role("button", name="Archive", exact=True).click()
    await expect(restore).to_be_visible()
    await page.reload()
    await restore.click()
    await expect(archive).to_be_visible()
    await expect(page.get_by_role("heading", name=name)).to_be_visible()
    await page.close()
