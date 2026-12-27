import base64
import json
import os
import shutil
import socket
import sqlite3
import sys
import time
import uuid
from contextlib import AsyncExitStack, ExitStack, closing, contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from threading import Thread
from urllib.request import urlopen

import pytest
import pytest_asyncio
import uvicorn
from itsdangerous import TimestampSigner
from playwright.async_api import async_playwright
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.application import create_app  # noqa: E402
from app.config import Settings  # noqa: E402
from app.db.models import (  # noqa: E402
    Exercise,
    Program,
    SessionSet,
    User,
    Workout,
    WorkoutExercise,
    WorkoutSession,
)
from app.db.models.exercise import (  # noqa: E402
    ActivityType,
    Equipment,
    ExerciseCategory,
    ExerciseType,
)
from app.services.timezones import local_datetime  # noqa: E402
from tests import sqlite_migrations  # noqa: E402
from tests.database_templates import shared_template  # noqa: E402

SECRET_KEY = "playwright-test-secret"


@pytest_asyncio.fixture(scope="session")
async def chromium():
    async with async_playwright() as playwright:
        # Keep screenshot text grayscale even on hosts with RGB subpixel rendering.
        browser = await playwright.chromium.launch(args=["--disable-lcd-text"])
        try:
            yield browser
        finally:
            await browser.close()


@pytest_asyncio.fixture(loop_scope="session")
async def browser(chromium, browser_diagnostics):
    try:
        yield chromium
    finally:
        # A failed diagnostic write must not leave the other contexts running.
        async with AsyncExitStack() as cleanup:
            for context in chromium.contexts:
                cleanup.push_async_callback(context.close)


def build_database(database_path, *, fresh):
    sqlite_migrations.upgrade(
        database_path, "head" if fresh else "20261216_program_runs", timeout=30
    )

    # Use only fields present before the upgrade, as an older writer would.
    with closing(sqlite3.connect(database_path)) as db, db:
        db.execute(
            "INSERT INTO users (id, google_id, email, email_verified, name) "
            "VALUES (?, 'playwright-user', 'playwright@example.test', 1, 'Playwright User')",
            (str(uuid.uuid4()),),
        )
    if not fresh:
        sqlite_migrations.upgrade(database_path, "head", timeout=30)


@pytest.fixture
def browser_now():
    return datetime.now(timezone.utc)


@pytest.fixture
def browser_app(tmp_path_factory, worker_id, request, browser_now, serve_database):
    fresh = getattr(request, "param", None) == "fresh"
    template = shared_template(
        tmp_path_factory,
        worker_id,
        "fresh" if fresh else "upgraded",
        lambda path: build_database(path / "playwright.db", fresh=fresh),
    )
    base_url, database_path = serve_database(template / "playwright.db")
    data = seed_training(database_path, browser_now)
    return {**data, "base_url": base_url, "database_url": f"sqlite:///{database_path}"}


def seed_training(database_path, browser_now):
    db_engine = create_engine(f"sqlite:///{database_path}")
    with Session(db_engine) as db:
        user = db.query(User).filter_by(google_id="playwright-user").one()
        exercise = Exercise(
            name="Playwright Bench Press",
            category=ExerciseCategory.STRENGTH,
            equipment=Equipment.BARBELL,
        )
        other_exercise = Exercise(
            name="Playwright Back Squat",
            category=ExerciseCategory.STRENGTH,
            equipment=Equipment.BARBELL,
        )
        walks = [
            Exercise(
                name="Planning " + name,
                exercise_type=ExerciseType.CARDIO,
                activity_type=activity,
            )
            for name, activity in (
                ("Treadmill Walk", ActivityType.TREADMILL),
                ("Outdoor Walk", ActivityType.WALKING),
            )
        ]
        db.add_all([exercise, other_exercise, *walks])
        db.flush()

        program = Program(user_id=user.id, name="Browser Test Program")
        db.add(program)
        db.flush()

        workout = Workout(
            program_id=program.id,
            name="Browser Test Workout",
            day_number=1,
        )
        db.add(workout)
        db.flush()

        workout_exercise = WorkoutExercise(
            workout_id=workout.id,
            exercise_id=exercise.id,
            position=1,
            sets=1,
            reps=8,
        )
        other_workout_exercise = WorkoutExercise(
            workout_id=workout.id,
            exercise_id=other_exercise.id,
            position=2,
            sets=2,
            reps=6,
        )
        db.add_all([workout_exercise, other_workout_exercise])
        db.flush()

        current_finished_at = browser_now.replace(tzinfo=None)
        previous_finished_at = current_finished_at - timedelta(days=7)
        previous = WorkoutSession(
            user_id=user.id,
            workout_id=workout.id,
            started_at=previous_finished_at - timedelta(hours=1),
            finished_at=previous_finished_at,
        )
        current = WorkoutSession(
            user_id=user.id,
            workout_id=workout.id,
            started_at=current_finished_at - timedelta(hours=1),
            finished_at=current_finished_at,
        )
        active = WorkoutSession(
            prescription=[
                {
                    "workout_exercise_id": row.id,
                    "exercise_id": row.exercise_id,
                    "position": row.position,
                    "sets": row.sets,
                    "reps": row.reps,
                    "rest_seconds": 60 if row.position == 1 else row.rest_seconds,
                }
                for row in (workout_exercise, other_workout_exercise)
            ],
            user_id=user.id,
            workout_id=workout.id,
            started_at=browser_now,
        )
        db.add_all([previous, current, active])
        db.flush()
        db.add_all(
            [
                SessionSet(
                    session_id=previous.id,
                    workout_exercise_id=workout_exercise.id,
                    set_number=1,
                    completed=True,
                    completed_at=previous_finished_at - timedelta(minutes=30),
                    weight_kg=60,
                    reps_completed=8,
                ),
                SessionSet(
                    session_id=current.id,
                    workout_exercise_id=workout_exercise.id,
                    set_number=1,
                    completed=True,
                    completed_at=current_finished_at - timedelta(minutes=30),
                    weight_kg=62,
                    reps_completed=11,
                ),
                SessionSet(
                    session_id=active.id,
                    workout_exercise_id=workout_exercise.id,
                    set_number=1,
                ),
                SessionSet(
                    session_id=current.id,
                    workout_exercise_id=other_workout_exercise.id,
                    set_number=1,
                    completed=True,
                    completed_at=current_finished_at - timedelta(minutes=20),
                    weight_kg=0,
                    reps_completed=0,
                ),
                SessionSet(
                    session_id=current.id,
                    workout_exercise_id=other_workout_exercise.id,
                    set_number=2,
                    completed=True,
                    completed_at=current_finished_at - timedelta(minutes=15),
                ),
                SessionSet(
                    session_id=active.id,
                    workout_exercise_id=other_workout_exercise.id,
                    set_number=1,
                ),
                SessionSet(
                    session_id=active.id,
                    workout_exercise_id=other_workout_exercise.id,
                    set_number=2,
                ),
            ]
        )
        db.commit()
        user_id = user.id
        exercise_id = exercise.id
        program_id = program.id
        workout_id = workout.id
        current_session_id = current.id
        current_local_date = local_datetime(current_finished_at, user.timezone).date()
        active_session_id = active.id
        active_set_id = next(
            session_set.id
            for session_set in active.sets
            if session_set.workout_exercise_id == workout_exercise.id
        )

    db_engine.dispose()

    cookie_data = base64.b64encode(json.dumps({"user_id": user_id}).encode("utf-8"))
    session_cookie = TimestampSigner(SECRET_KEY).sign(cookie_data).decode("utf-8")
    return {
        "exercise_id": str(exercise_id),
        "program_id": str(program_id),
        "workout_id": str(workout_id),
        "session_cookie": session_cookie,
        "current_session_id": current_session_id,
        "current_session_local_date": current_local_date.isoformat(),
        "current_session_local_label": current_local_date.strftime("%A, %B %-d, %Y"),
        "active_session_id": active_session_id,
        "active_set_id": active_set_id,
    }


# Later Python modules can freeze the monotonic clock under Uvicorn's loop.
@pytest.fixture(scope="module")
def serve_database(tmp_path_factory):
    # Reset on entry so even a failed teardown cannot skip the next case's reset.
    with ExitStack() as servers:
        running = None

        def serve(seed):
            nonlocal running
            if running is not None:
                base_url, state, path = running
                # The previous case's contexts have closed. A disconnected
                # request can still be committing on the server thread.
                if not state.connections and not state.tasks:
                    uri = f"{seed.as_uri()}?mode=ro"
                    with (
                        closing(sqlite3.connect(uri, uri=True)) as source,
                        closing(sqlite3.connect(path)) as target,
                    ):
                        source.backup(target)
                    return base_url, path
                running = None
                servers.close()

            path = tmp_path_factory.mktemp("app") / "playwright.db"
            shutil.copyfile(seed, path)
            base_url, state = servers.enter_context(serve_browser_app(path))
            running = base_url, state, path
            return base_url, path

        yield serve


@contextmanager
def serve_browser_app(database_path):
    settings = Settings(
        production=False,
        provider="local",
        secret_key=SECRET_KEY,
        database_url=f"sqlite+aiosqlite:///{database_path}",
    )
    server = uvicorn.Server(
        uvicorn.Config(
            create_app(settings), log_config=None, timeout_graceful_shutdown=3
        )
    )
    # Keep the socket bound between selecting a port and starting Uvicorn.
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        base_url = f"http://127.0.0.1:{sock.getsockname()[1]}"
        thread = Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
        thread.start()
        try:
            deadline = time.monotonic() + 15
            while not server.started:
                if not thread.is_alive() or time.monotonic() >= deadline:
                    raise RuntimeError("Playwright test server did not start")
                time.sleep(0.01)
            with urlopen(f"{base_url}/healthz", timeout=5) as response:
                assert response.status == 200
            yield base_url, server.server_state
        finally:
            server.should_exit = True
            thread.join(timeout=5)
            if thread.is_alive():
                raise RuntimeError("Playwright test server did not stop")


@pytest.fixture(autouse=True)
def browser_diagnostics(request, monkeypatch, tmp_path_factory):
    """Capture browsers closed by journeys or during fixture teardown."""
    if not os.environ.get("CHANFLEX_BROWSER_DIAGNOSTICS"):
        return
    from playwright.async_api import Browser, BrowserContext, Error

    output = tmp_path_factory.mktemp("browser") / "diagnostics"
    output.mkdir()
    request.node.diagnostics = output
    (output / "test.txt").write_text(request.node.nodeid)
    active = {}
    new_context, new_page = Browser.new_context, Browser.new_page
    close_browser, close_context = Browser.close, BrowserContext.close
    serial = 0

    async def start(context):
        nonlocal serial
        if context in active:
            return
        serial += 1
        active[context] = serial

        def log(message):
            with (output / "errors.log").open("a") as stream:
                print(message, file=stream)

        context.on("weberror", lambda event: log(event.error))
        context.on(
            "console", lambda msg: log(msg.text) if msg.type == "error" else None
        )
        context.on(
            "requestfailed", lambda req: log(f"{req.method} {req.url} {req.failure}")
        )
        await context.add_init_script(path=ROOT / "e2e/chart_diagnostics.js")
        await context.tracing.start(screenshots=True, snapshots=True, sources=True)

    async def open_context(browser, **kwargs):
        context = await new_context(browser, **kwargs)
        await start(context)
        return context

    async def open_page(browser, **kwargs):
        page = await new_page(browser, **kwargs)
        await start(page.context)
        return page

    async def save(context):
        index = active.pop(context, None)
        if index is None:
            return
        for number, page in enumerate(context.pages):
            try:
                chart = await page.evaluate("window.exerciseChartDiagnostic?.()")
            except Error:
                chart = {"status": "unavailable"}
            if chart is not None:
                chart["viewport"] = page.viewport_size or "unavailable"
                (output / f"{index}-{number}-chart.json").write_text(
                    json.dumps(chart, indent=2)
                )
            try:
                await page.screenshot(
                    path=output / f"{index}-{number}.png", timeout=3000
                )
            except Error as exc:
                (output / f"{index}-{number}.txt").write_text(str(exc))
        try:
            await context.tracing.stop(path=output / f"{index}.zip")
        except Error as exc:
            (output / f"{index}-trace.txt").write_text(str(exc))

    async def finish_context(context, **kwargs):
        try:
            await save(context)
        finally:
            await close_context(context, **kwargs)

    async def finish_browser(browser, **kwargs):
        for context in browser.contexts:
            await save(context)
        await close_browser(browser, **kwargs)

    monkeypatch.setattr(Browser, "new_context", open_context)
    monkeypatch.setattr(Browser, "new_page", open_page)
    monkeypatch.setattr(BrowserContext, "close", finish_context)
    monkeypatch.setattr(Browser, "close", finish_browser)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    report = (yield).get_result()
    output = getattr(item, "diagnostics", None)
    if output is None:
        return
    if report.failed:
        item.keep_diagnostics = True
    if report.when == "teardown" and not getattr(item, "keep_diagnostics", False):
        shutil.rmtree(output)
