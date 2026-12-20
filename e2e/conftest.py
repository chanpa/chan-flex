import base64
import json
import os
import shutil
import socket
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from functools import cache
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

import pytest
import pytest_asyncio
from itsdangerous import TimestampSigner
from playwright.async_api import async_playwright
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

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
        for context in chromium.contexts:
            await context.close()


@pytest.fixture(scope="session")
def database_template(tmp_path_factory):
    # Each worker builds only the migration paths it needs. Never serve a
    # template directly; browser modules write to independent copies.
    @cache
    def template(fresh):
        return build_database(tmp_path_factory, fresh=fresh)

    return template


def build_database(tmp_path_factory, *, fresh):
    temp_dir = tmp_path_factory.mktemp("playwright")
    database_path = temp_dir / "playwright.db"
    db_engine = create_engine(f"sqlite:///{database_path}")
    database_url = f"sqlite+aiosqlite:///{database_path}"

    def upgrade(revision):
        subprocess.run(
            [sys.executable, "-m", "alembic", "upgrade", revision],
            cwd=ROOT,
            env={**os.environ, "DATABASE_URL": database_url},
            check=True,
            timeout=30,
        )

    upgrade("head" if fresh else "20261216_program_runs")

    with Session(db_engine) as db:
        user = User(
            google_id="playwright-user",
            email="playwright@example.test",
            email_verified=True,
            name="Playwright User",
            timezone="Europe/Helsinki",
        )
        db.add(user)
        db.commit()
        user_id = user.id

    db_engine.dispose()
    if not fresh:
        upgrade("head")
    return database_path, user_id


@pytest.fixture(scope="module")
def browser_app(tmp_path_factory, request, database_template):
    template, user_id = database_template(getattr(request, "param", None) == "fresh")
    database_path = tmp_path_factory.mktemp("app") / "playwright.db"
    shutil.copyfile(template, database_path)
    db_engine = create_engine(f"sqlite:///{database_path}")
    with Session(db_engine) as db:
        user = db.get(User, user_id)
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

        current_finished_at = datetime.now(timezone.utc).replace(tzinfo=None)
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
                    "rest_seconds": row.rest_seconds,
                }
                for row in (workout_exercise, other_workout_exercise)
            ],
            user_id=user.id,
            workout_id=workout.id,
            started_at=datetime.now(timezone.utc),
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

    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]

    base_url = f"http://127.0.0.1:{port}"
    environment = os.environ.copy()
    environment.update(
        {
            "ADMIN_EMAIL": "admin@example.test",
            "DATABASE_URL": f"sqlite+aiosqlite:///{database_path}",
            "SECRET_KEY": SECRET_KEY,
        }
    )
    server = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "app.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            str(port),
            "--no-access-log",
        ],
        cwd=ROOT,
        env=environment,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    try:
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            if server.poll() is not None:
                raise RuntimeError("Playwright test server exited before starting")
            try:
                with urlopen(f"{base_url}/healthz", timeout=1) as response:
                    if response.status == 200:
                        break
            except OSError, URLError:
                time.sleep(0.1)
        else:
            raise RuntimeError("Playwright test server did not become ready")

        cookie_data = base64.b64encode(json.dumps({"user_id": user_id}).encode("utf-8"))
        session_cookie = TimestampSigner(SECRET_KEY).sign(cookie_data).decode("utf-8")
        yield {
            "base_url": base_url,
            "database_url": f"sqlite:///{database_path}",
            "exercise_id": str(exercise_id),
            "program_id": str(program_id),
            "workout_id": str(workout_id),
            "session_cookie": session_cookie,
            "current_session_id": current_session_id,
            "current_session_local_date": current_local_date.isoformat(),
            "current_session_local_label": current_local_date.strftime(
                "%A, %B %-d, %Y"
            ),
            "active_session_id": active_session_id,
            "active_set_id": active_set_id,
        }
    finally:
        server.terminate()
        try:
            server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server.kill()
            server.wait(timeout=5)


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
        await save(context)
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
