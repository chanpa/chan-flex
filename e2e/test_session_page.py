import asyncio
import base64
import json
import os
import socket
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

import pytest
from itsdangerous import TimestampSigner
from playwright.async_api import async_playwright, expect
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db.base import Base
from app.db.models import (
    Exercise,
    Program,
    SessionSet,
    User,
    Workout,
    WorkoutExercise,
    WorkoutSession,
)
from app.db.models.exercise import Equipment, ExerciseCategory


ROOT = Path(__file__).resolve().parents[1]
SECRET_KEY = "playwright-test-secret"


@pytest.fixture(scope="module")
def browser_app(tmp_path_factory):
    temp_dir = tmp_path_factory.mktemp("playwright")
    database_path = temp_dir / "playwright.db"
    db_engine = create_engine(f"sqlite:///{database_path}")
    Base.metadata.create_all(db_engine)

    with Session(db_engine) as db:
        user = User(
            google_id="playwright-user",
            email="playwright@example.test",
            email_verified=True,
            name="Playwright User",
        )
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
        db.add_all([user, exercise, other_exercise])
        db.flush()

        program = Program(user_id=user.id, name="Browser Test Program")
        db.add(program)
        db.flush()

        workout = Workout(
            program_id=program.id,
            name="Browser Test Workout",
            day_number=1,
        )
        sibling_workout = Workout(
            program_id=program.id,
            name="Browser Test Sibling",
            day_number=2,
        )
        db.add_all([workout, sibling_workout])
        db.flush()
        sibling_prescription = WorkoutExercise(
            workout_id=sibling_workout.id,
            exercise_id=other_exercise.id,
            position=1,
            sets=3,
            reps=10,
        )
        db.add(sibling_prescription)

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

        previous = WorkoutSession(
            user_id=user.id,
            workout_id=workout.id,
            started_at=datetime(2026, 3, 1, 10),
            finished_at=datetime(2026, 3, 1, 11),
        )
        current = WorkoutSession(
            user_id=user.id,
            workout_id=workout.id,
            started_at=datetime(2026, 3, 8, 10),
            finished_at=datetime(2026, 3, 8, 11),
        )
        active = WorkoutSession(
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
                    completed_at=datetime(2026, 3, 1, 10, 30),
                    weight_kg=60,
                    reps_completed=8,
                ),
                SessionSet(
                    session_id=current.id,
                    workout_exercise_id=workout_exercise.id,
                    set_number=1,
                    completed=True,
                    completed_at=datetime(2026, 3, 8, 10, 30),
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
                    completed_at=datetime(2026, 3, 8, 10, 40),
                    weight_kg=0,
                    reps_completed=0,
                ),
                SessionSet(
                    session_id=current.id,
                    workout_exercise_id=other_workout_exercise.id,
                    set_number=2,
                    completed=True,
                    completed_at=datetime(2026, 3, 8, 10, 45),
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
        current_session_id = current.id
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
            "session_cookie": session_cookie,
            "current_session_id": current_session_id,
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


@pytest.mark.asyncio
async def test_landing_page_offers_google_sign_in(browser_app):
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
            page = await browser.new_page()
            response = await page.goto(browser_app["base_url"])

            assert response is not None and response.status == 200
            await expect(
                page.get_by_role("link", name="Sign in with Google")
            ).to_have_attribute("href", "/auth/login")
        finally:
            await browser.close()


@pytest.mark.asyncio
async def test_plans_can_be_archived_and_restored_from_planning(browser_app):
    base_url = browser_app["base_url"]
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
            await page.goto(f"{base_url}/programs/new")
            await page.locator('input[name="name"]').fill("Archive Test Program")
            await page.locator('button[type="submit"]').click()

            await page.get_by_role("link", name="Add Workout").first.click()
            await page.locator('input[name="name"]').fill("Archive Test Workout")
            await page.get_by_role("button", name="Create Workout").click()
            await page.get_by_role("button", name="Archive Workout").click()
            workout_link = page.get_by_role("link", name="Archive Test Workout")
            await expect(workout_link).to_have_count(0)
            await page.get_by_role("link", name="Archived Workouts", exact=True).click()
            await workout_link.click()
            await page.get_by_role("button", name="Restore Workout").click()
            await page.get_by_role("link", name="Archive Test Program").click()
            await expect(workout_link).to_be_visible()

            await page.get_by_role("button", name="Archive Program").click()
            await expect(
                page.get_by_role("link", name="Archive Test Program")
            ).to_have_count(0)
            await page.get_by_role("link", name="Archived Programs", exact=True).click()
            await page.get_by_role("link", name="Archive Test Program").click()
            await page.get_by_role("button", name="Restore Program").click()

            await page.goto(f"{base_url}/programs")
            await expect(
                page.get_by_role("link", name="Archive Test Program")
            ).to_be_visible()
        finally:
            await browser.close()


@pytest.mark.asyncio
async def test_session_page_shows_previous_weight_and_rep_comparisons(browser_app):
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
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
            await expect(page.get_by_text("Playwright Bench Press")).to_be_visible()
            await expect(page.get_by_text("Weight up 2 kg")).to_be_visible()
            await expect(page.get_by_text("Reps up 3")).to_be_visible()
            await expect(page.get_by_text("vs prior")).to_be_visible()
        finally:
            await browser.close()


@pytest.mark.asyncio
async def test_active_workout_logs_set_and_finishes_session(browser_app):
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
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
            squat = page.locator("#exercise-list > div").filter(
                has=page.get_by_role("link", name="Playwright Back Squat")
            )
            squat_weight = squat.locator('input[name="weight_kg"]').first
            squat_reps = squat.locator('input[name="reps_completed"]')
            await expect(squat_weight).to_have_attribute("placeholder", "0.0")
            await expect(squat_reps.first).to_have_attribute("placeholder", "0")
            await expect(squat_reps.nth(1)).to_have_attribute("placeholder", "6")
            await squat.get_by_role("button", name="Complete set 1").click()
            await expect(squat_weight).to_have_value("0")
            await expect(squat_reps.first).to_have_value("0")

            bench = page.locator("#exercise-list > div").filter(
                has=page.get_by_role("link", name="Playwright Bench Press")
            )
            weight = page.locator(f"#weight-{browser_app['active_set_id']}")
            reps = page.locator(f"#reps-{browser_app['active_set_id']}")
            await expect(weight).to_have_attribute("placeholder", "62.0")
            await expect(reps).to_have_attribute("placeholder", "11")
            notes = bench.locator('input[name="notes"]')
            await notes.fill("Working set")
            request_saved = asyncio.Event()
            drop_response = asyncio.Event()

            async def save_then_drop(route):
                saved = await route.fetch()
                assert saved.ok
                request_saved.set()
                await drop_response.wait()
                await route.abort()

            await page.route("**/sets/*/log", save_then_drop, times=1)
            await bench.get_by_role("button", name="Complete set 1").click()
            await asyncio.wait_for(request_saved.wait(), timeout=5)

            status = bench.get_by_role("status")
            try:
                await expect(status).to_have_text("Saving…")
                await expect(weight).to_be_disabled()
                await expect(
                    bench.get_by_role("button", name="Complete set 1")
                ).to_be_disabled()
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
            await expect(page.locator("#exercise-list > div").first).to_contain_text(
                "Playwright Back Squat"
            )
            await expect(bench.get_by_role("button", name="Edit set 1")).to_be_focused()
            await expect(bench.get_by_title("Drag to reorder")).to_have_count(0)
            await expect(squat.get_by_title("Drag to reorder")).to_have_count(1)

            db_engine = create_engine(browser_app["database_url"])
            try:
                with Session(db_engine) as db:
                    logged_set = db.get(SessionSet, browser_app["active_set_id"])
                    assert logged_set is not None
                    assert logged_set.weight_kg == 62
                    assert logged_set.reps_completed == 11
            finally:
                db_engine.dispose()

            await bench.get_by_role("button", name="Edit set 1").click()
            await expect(weight).to_be_enabled()
            await weight.fill("65")
            await reps.fill("9")
            await page.route("**/sets/*/edit", lambda route: route.abort(), times=1)
            await bench.get_by_role("button", name="Save set 1").press("Enter")
            await expect(status).to_contain_text("Could not save")
            await expect(weight).to_be_enabled()
            await expect(weight).to_have_value("65")
            await expect(reps).to_have_value("9")
            retry = bench.get_by_role("button", name="Retry set 1")
            await expect(retry).to_be_focused()
            await page.keyboard.press("Enter")
            await expect(weight).to_be_disabled()
            await expect(weight).to_have_value("65")
            await expect(reps).to_have_value("9")
            await expect(status).to_have_text("Saved.")

            stale_page = await context.new_page()
            await stale_page.goto(page.url)
            stale_weight = stale_page.locator(f"#weight-{browser_app['active_set_id']}")
            stale_reps = stale_page.locator(f"#reps-{browser_app['active_set_id']}")
            stale_bench = stale_page.locator("#exercise-list > div").filter(
                has=stale_page.get_by_role("link", name="Playwright Bench Press")
            )
            await stale_bench.get_by_role("button", name="Edit set 1").click()
            await stale_weight.fill("80")
            await stale_reps.fill("12")
            stale_notes = stale_bench.get_by_role(
                "textbox", name="Notes / RPE for set 1"
            )
            await stale_notes.fill("Unsaved correction")

            await bench.get_by_role("button", name="Edit set 1").click()
            await weight.fill("")
            await reps.fill("")
            await page.get_by_role("button", name="Save set 1").click()
            await expect(status).to_have_text("Saved.")
            for field in (weight, reps):
                await expect(field).to_be_disabled()
                await expect(field).to_have_value("")
                assert await field.get_attribute("placeholder") in (None, "")

            await page.reload()
            await expect(page.locator("#exercise-list > div").first).to_contain_text(
                "Playwright Back Squat"
            )
            await expect(bench.get_by_title("Drag to reorder")).to_have_count(0)
            for field in (weight, reps):
                await expect(field).to_be_disabled()
                await expect(field).to_have_value("")
                assert await field.get_attribute("placeholder") in (None, "")

            mobile_notes = page.locator("textarea[form='finish-form']")
            release_final_log = asyncio.Event()

            async def delay_final_log(route):
                await release_final_log.wait()
                await route.continue_()

            await page.route("**/sets/*/log", delay_final_log, times=1)
            await squat.get_by_role("button", name="Complete set 2").press("Enter")
            try:
                await mobile_notes.fill("Browser test completed")
            finally:
                release_final_log.set()
            await expect(squat.get_by_role("button", name="Edit set 2")).to_be_visible()
            await expect(mobile_notes).to_be_focused()
            await expect(squat_reps.nth(1)).to_have_value("6")
            await expect(squat.locator('input[name="weight_kg"]').nth(1)).to_have_value(
                ""
            )

            notes_area = page.locator("#session-notes")
            assert await notes_area.input_value() == "Browser test completed"
            form_data = await page.locator("#finish-form").evaluate(
                "form => new FormData(form).get('notes')"
            )
            assert form_data == "Browser test completed"

            async def confirm_finish(dialog):
                await dialog.accept()

            page.once("dialog", confirm_finish)
            await page.locator("button[form='finish-form']").click()

            await expect(page.get_by_text("Browser test completed")).to_be_visible()
            await stale_page.get_by_role("button", name="Save set 1").click()
            await expect(stale_bench.get_by_role("status")).to_contain_text(
                "Session finished"
            )
            await expect(stale_notes).to_be_disabled()
            await expect(stale_notes).to_have_value("Working set")
            await expect(
                stale_bench.get_by_role("button", name="Save set 1")
            ).to_have_count(0)
            await expect(
                stale_bench.get_by_role("button", name="Edit set 1")
            ).to_have_count(0)
            for field in (stale_weight, stale_reps):
                await expect(field).to_be_disabled()
                await expect(field).to_have_value("")
                assert await field.get_attribute("placeholder") in (None, "")

            page.once("dialog", lambda dialog: dialog.accept())
            await page.get_by_role("button", name="Delete", exact=True).click()
            await expect(page).to_have_url(f"{browser_app['base_url']}/sessions")
        finally:
            await browser.close()


@pytest.mark.asyncio
async def test_rendered_set_row_saves_retries_and_shows_finish_winner(browser_app):
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
            page = await browser.new_page()
            await page.goto(browser_app["base_url"])
            await page.set_content(
                """
                <p id="elapsed-time" data-started-at="2026-03-08T10:00:00Z"></p>
                <textarea id="mobile-session-notes"></textarea>
                <textarea id="session-notes"></textarea>
                <div id="exercise-list">
                  <section data-exercise-card>
                    <div class="set-row" data-set-url="/sessions/1/sets/2" data-set-number="1">
                      <input name="weight_kg" value="">
                      <input name="reps_completed" value="">
                      <input name="notes" value="">
                      <button type="button" data-set-action aria-label="Complete set 1">✓</button>
                      <p role="status"></p>
                    </div>
                  </section>
                </div>
                """
            )
            await page.evaluate(
                """() => {
                  const replies = [
                    { status: 200, body: { ok: true, completed: true, weight_kg: 50, reps_completed: 8, notes: "" } },
                    { status: 500, body: { detail: "temporary failure" } },
                    { status: 200, body: { ok: true, completed: true, weight_kg: 55, reps_completed: 9, notes: "retry" } },
                    { status: 409, body: { ok: false, completed: true, weight_kg: 55, reps_completed: 9, notes: "retry" } },
                  ];
                  window.fetch = async () => {
                    const reply = replies.shift();
                    return { ok: reply.status >= 200 && reply.status < 300, status: reply.status, json: async () => reply.body };
                  };
                }"""
            )
            await page.add_script_tag(
                content=(ROOT / "app/frontend/static/active-session.js").read_text()
            )

            row = page.locator(".set-row")
            weight = row.locator('input[name="weight_kg"]')
            reps = row.locator('input[name="reps_completed"]')
            notes = row.locator('input[name="notes"]')
            status = row.get_by_role("status")
            action = row.get_by_role("button", name="Complete set 1")

            await weight.fill("50")
            await reps.fill("8")
            await action.click()
            await expect(status).to_have_text("Saved.")
            await expect(row.get_by_role("button", name="Edit set 1")).to_be_visible()

            await row.get_by_role("button", name="Edit set 1").click()
            await weight.fill("55")
            await reps.fill("9")
            await notes.fill("retry")
            await row.get_by_role("button", name="Save set 1").click()
            await expect(status).to_contain_text("Could not save")
            await expect(weight).to_have_value("55")
            await expect(reps).to_have_value("9")
            await expect(notes).to_have_value("retry")
            await row.get_by_role("button", name="Retry set 1").click()
            await expect(status).to_have_text("Saved.")

            await row.get_by_role("button", name="Edit set 1").click()
            await weight.fill("60")
            await reps.fill("10")
            await row.get_by_role("button", name="Save set 1").click()
            await expect(status).to_have_text("Session finished. Showing saved values.")
            await expect(weight).to_have_value("55")
            await expect(reps).to_have_value("9")
            await expect(notes).to_have_value("retry")
            await expect(weight).to_be_disabled()
            await expect(reps).to_be_disabled()
            await expect(notes).to_be_disabled()
            await expect(row.locator("[data-set-action]")).to_be_hidden()
        finally:
            await browser.close()


@pytest.mark.asyncio
async def test_rendered_set_row_ignores_duplicate_click_while_save_is_pending(
    browser_app,
):
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
            page = await browser.new_page()
            await page.goto(browser_app["base_url"])
            await page.set_content(
                """
                <p id="elapsed-time" data-started-at="2026-03-08T10:00:00Z"></p>
                <textarea id="mobile-session-notes"></textarea>
                <textarea id="session-notes"></textarea>
                <div id="exercise-list">
                  <section data-exercise-card>
                    <div class="set-row" data-set-url="/sessions/1/sets/2" data-set-number="1">
                      <input name="weight_kg" value="50">
                      <input name="reps_completed" value="8">
                      <input name="notes" value="">
                      <button type="button" data-set-action aria-label="Complete set 1">✓</button>
                      <p role="status"></p>
                    </div>
                  </section>
                </div>
                """
            )
            await page.evaluate(
                """() => {
                  window.saveRequests = 0;
                  window.fetch = () => {
                    window.saveRequests += 1;
                    return new Promise(resolve => {
                      window.resolveSave = () => resolve({
                        ok: true,
                        status: 200,
                        json: async () => ({ ok: true, completed: true, weight_kg: 50, reps_completed: 8, notes: "" }),
                      });
                    });
                  };
                }"""
            )
            await page.add_script_tag(
                content=(ROOT / "app/frontend/static/active-session.js").read_text()
            )

            row = page.locator(".set-row")
            action = row.get_by_role("button", name="Complete set 1")
            status = row.get_by_role("status")
            await action.click()
            await expect(status).to_have_text("Saving…")
            await action.click(force=True)
            assert await page.evaluate("window.saveRequests") == 1
            await expect(status).to_have_text("Saving…")

            await page.evaluate("window.resolveSave()")
            await expect(status).to_have_text("Saved.")
        finally:
            await browser.close()


@pytest.mark.asyncio
async def test_person_can_create_and_reopen_a_prescribed_workout(browser_app):
    base_url = browser_app["base_url"]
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
            await page.goto(f"{base_url}/programs/new")

            await page.get_by_label("Program Name").fill("Planning Journey")
            await page.get_by_label("Description").fill("A browser planned program")
            await page.get_by_label("Duration (weeks, optional)").fill("8")
            await page.get_by_role("button", name="Create Program").click()
            await expect(
                page.get_by_role("heading", name="Planning Journey")
            ).to_be_visible()

            for name in ("Upper Day", "Lower Day"):
                await page.get_by_role("link", name="Add Workout").first.click()
                await page.get_by_label("Workout Name").fill(name)
                await page.get_by_label("Notes (optional)").fill(f"Notes for {name}")
                await page.get_by_role("button", name="Create Workout").click()
                await page.get_by_role("link", name="Planning Journey").click()

            await expect(page.get_by_role("link", name="1 Upper Day")).to_be_visible()
            await expect(page.get_by_role("link", name="2 Lower Day")).to_be_visible()
            await expect(page.get_by_role("link", name="Upper Day")).to_be_visible()
            await expect(page.get_by_role("link", name="Lower Day")).to_be_visible()
            await page.get_by_role("link", name="Upper Day").click()
            await expect(page.get_by_role("heading", name="Upper Day")).to_be_visible()
            await page.get_by_placeholder("Search exercises...").fill(
                "Playwright Bench"
            )
            result = page.get_by_role("button", name="Playwright Bench Press")
            await expect(result).to_be_visible()
            await result.click()
            await page.locator('input[name="sets"]').fill("4")
            await page.locator('input[name="reps"]').fill("8")
            await page.locator('input[name="rest_seconds"]').fill("75")
            await page.locator('input[name="notes"]').fill("Leave two reps in reserve")
            await page.get_by_role("button", name="Add to Workout").click()

            await expect(page.get_by_text("Playwright Bench Press")).to_be_visible()
            await expect(page.get_by_text("4 sets × 8 reps")).to_be_visible()
            await expect(
                page.get_by_text("Leave two reps in reserve").first
            ).to_be_visible()
            await page.get_by_role("link", name="Planning Journey").click()
            await expect(page.get_by_role("link", name="Upper Day")).to_be_visible()
            await page.get_by_role("link", name="Upper Day").press("Enter")
            await expect(page.get_by_text("Playwright Bench Press")).to_be_visible()
            await page.goto(f"{browser_app['base_url']}/programs")
            await page.get_by_role("link", name="Browser Test Program").click()
            await expect(
                page.get_by_role("link", name="Browser Test Workout")
            ).to_be_visible()
            await expect(
                page.get_by_role("link", name="Browser Test Sibling")
            ).to_be_visible()
            await page.get_by_role("link", name="Browser Test Workout").click()

            await expect(
                page.get_by_role("heading", name="Browser Test Workout")
            ).to_be_visible()
            await expect(
                page.get_by_role("link", name="Playwright Bench Press")
            ).to_be_visible()
            await expect(page.get_by_text("Weight up 2 kg")).to_be_visible()
            await expect(page.get_by_text("Reps up 3")).to_be_visible()
            await expect(page.get_by_role("button", name="▶ Start")).to_be_visible()
            await expect(
                page.get_by_role("link", name="Browser Test Sibling")
            ).to_have_count(0)

            await page.get_by_role("link", name="Browser Test Program").click()
            await page.get_by_role("link", name="Browser Test Sibling").click()
            await page.get_by_role("button", name="Archive Workout").click()
            await page.get_by_role("link", name="Archived Workouts", exact=True).click()
            await page.get_by_role("link", name="Browser Test Sibling").click()
            await expect(
                page.get_by_text("Archived Workout", exact=True)
            ).to_be_visible()
            await expect(page.get_by_role("button", name="▶ Start")).to_have_count(0)
        finally:
            await browser.close()
