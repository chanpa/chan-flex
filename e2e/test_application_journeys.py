import asyncio
import base64
import json
import re
from datetime import datetime, timedelta
from urllib.parse import parse_qs, urlparse

import pytest
from itsdangerous import TimestampSigner
from playwright.async_api import async_playwright, expect
from progress_helpers import assert_tab_spacing, select_exercise_metric
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.db.models import (
    CommunityProgram,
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


async def open_account_theme_switch(page):
    menu = page.locator("details.account-menu")
    if not await menu.evaluate("element => element.open"):
        await menu.locator("summary").click()
    return page.locator("#theme-toggle")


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
            await page.get_by_role("link", name="Programs", exact=True).click()
            await page.get_by_role("link", name="Archived", exact=True).click()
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
async def test_program_progress_shows_weekly_chart_table_and_session_drilldown(
    browser_app,
):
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
            rows = page.get_by_role("table").get_by_role("row")
            await expect(rows.filter(has_text="682.00 kg")).to_have_count(1)
            await expect(rows.filter(has_text="480.00 kg")).to_have_count(1)

            await (
                rows.filter(has_text="480.00 kg")
                .get_by_role("link", name="View sessions")
                .click()
            )
            await expect(page.get_by_text("Browser Test Workout").last).to_be_visible()
            await expect(
                page.get_by_role("heading", name="Sessions ·", exact=False)
            ).to_be_visible()

            await page.get_by_label("Measure").select_option("sessions")
            await expect(page).to_have_url(
                f"{browser_app['base_url']}/progress/programs"
                f"?program_id={browser_app['program_id']}&range=1y&metric=sessions"
            )
            session_rows = page.get_by_role("table").get_by_role("row")
            await expect(session_rows.filter(has_text="1 session")).to_have_count(2)
        finally:
            await browser.close()


@pytest.mark.asyncio
async def test_overview_statistics_compare_custom_period_with_previous_week(
    browser_app,
):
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
        finally:
            await browser.close()


@pytest.mark.asyncio
async def test_exercise_progress_search_filters_metrics_and_drills_into_history(
    browser_app,
):
    base_url = browser_app["base_url"]
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
            context = await browser.new_context(viewport={"width": 390, "height": 844})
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
            response = await page.goto(f"{base_url}/progress/exercises?range=all")
            assert response is not None and response.status == 200

            await page.get_by_role("searchbox", name="Search Exercises by name").fill(
                "Playwright Bench"
            )
            await page.get_by_role("button", name="Search Progress").click()
            await page.get_by_role("link", name="Playwright Bench Press").click()

            await expect(
                page.get_by_role("heading", name="Playwright Bench Press")
            ).to_be_visible()
            await expect(page.get_by_role("table")).to_contain_text(
                "Playwright Bench Press"
            )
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

            program_id = (
                await page.get_by_label("Program")
                .locator('option:has-text("Browser Test Program")')
                .get_attribute("value")
            )
            assert program_id is not None
            await page.get_by_label("Program").select_option(value=program_id)
            await expect(page).to_have_url(re.compile(r"program_id=" + program_id))
            await page.wait_for_load_state("networkidle")
            await expect(page.get_by_label("Program")).to_have_value(program_id)

            workout_id = (
                await page.get_by_label("Workout")
                .locator('option:has-text("Browser Test Workout")')
                .get_attribute("value")
            )
            assert workout_id is not None
            await page.get_by_label("Workout").select_option(value=workout_id)
            await expect(page).to_have_url(re.compile(r"workout_id=" + workout_id))
            await page.wait_for_load_state("networkidle")
            await expect(page.get_by_label("Workout")).to_have_value(workout_id)
            await expect(page.get_by_role("table")).to_contain_text("62")

            await select_exercise_metric(page, "reps", "Most reps chart")
            await expect(page).to_have_url(re.compile(r"metric=reps"))
            await expect(page.locator("#exercise-chart-title")).to_have_text(
                "Most reps for Playwright Bench Press"
            )
            await expect(page).to_have_url(re.compile(r"metric=reps"))

            await (await open_account_theme_switch(page)).click()
            await expect(
                page.get_by_role("heading", name="Playwright Bench Press")
            ).to_be_visible()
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
            cards = page.locator("#exercise-list > div")
            await expect(cards.nth(0)).to_contain_text("Playwright Back Squat")
            await expect(cards.nth(1)).to_contain_text("Playwright Bench Press")
            await expect(squat).to_be_focused()
            await expect(bench.get_by_role("button", name="Edit set 1")).to_be_enabled()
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
            cards = page.locator("#exercise-list > div")
            await expect(cards.nth(0)).to_contain_text("Playwright Back Squat")
            await expect(cards.nth(1)).to_contain_text("Playwright Bench Press")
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

            await page.goto(f"{base_url}/programs")
            await page.get_by_role("link", name="Planning Journey").click()
            await page.get_by_role("link", name="Lower Day").click()
            await page.get_by_role("button", name="Archive Workout").click()
            await page.get_by_role("link", name="Archived Workouts", exact=True).click()
            await page.get_by_role("link", name="Lower Day").click()
            await expect(
                page.get_by_text("Archived Workout", exact=True)
            ).to_be_visible()
            await expect(page.get_by_role("button", name="▶ Start")).to_have_count(0)
        finally:
            await browser.close()


@pytest.mark.asyncio
async def test_plans_two_walks_around_a_lift(browser_app):
    base_url = browser_app["base_url"]
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
            page = await browser.new_page(viewport={"width": 390, "height": 844})
            await page.context.add_cookies(
                [
                    {
                        "name": "session",
                        "value": browser_app["session_cookie"],
                        "url": base_url,
                    }
                ]
            )
            await page.goto(f"{base_url}/programs/new")
            await page.get_by_label("Program Name").fill("Mixed Planning Journey")
            await page.get_by_role("button", name="Create Program").click()
            await page.get_by_role("link", name="Add Workout").first.click()
            await page.get_by_label("Workout Name").fill("Walk Lift Walk")
            await page.get_by_role("button", name="Create Workout").click()

            async def select_exercise(name):
                await page.get_by_placeholder("Search exercises...").fill(name)
                await (
                    page.locator("#exercise-results")
                    .get_by_role("button", name=name)
                    .click(timeout=5000)
                )
                await expect(page.locator("#selected-exercise-name")).to_have_text(name)

            add = page.get_by_role("button", name="Add to Workout")
            await select_exercise("Planning Outdoor Walk")
            await expect(page.get_by_label("Incline (%)")).to_be_hidden()
            await select_exercise("Planning Treadmill Walk")
            await expect(page.locator('input[name="sets"]')).to_be_hidden()
            await expect(page.get_by_label("Average power (W)")).to_be_hidden()
            await page.get_by_label("Duration (hh:mm:ss)").fill("00:10:00")
            await page.get_by_label("Incline (%)").fill("8")
            await page.get_by_label("Notes (optional)").fill("Warm up walk")
            await add.click()

            await select_exercise("Playwright Bench Press")
            await expect(page.get_by_label("Duration (hh:mm:ss)")).to_be_hidden()
            await page.locator('input[name="sets"]').fill("4")
            await page.locator('input[name="reps"]').fill("8")
            await add.click()

            await select_exercise("Planning Treadmill Walk")
            await expect(page.locator('label[for="target-distance"]')).to_have_text(
                "Distance (km)"
            )
            await page.locator("#target-distance").fill("2.5")
            await page.get_by_label("Incline (%)").fill("3")
            await add.click()
            cards = page.locator("[data-workout-exercise-id]")
            await expect(cards).to_have_count(3)
            await page.reload()
            await expect(cards.nth(0)).to_contain_text("10:00")
            await expect(cards.nth(0)).to_contain_text("8%")
            await expect(cards.nth(0)).to_contain_text(
                "WARM UP WALK", use_inner_text=True
            )
            await expect(cards.nth(1)).to_contain_text("Playwright Bench Press")
            await expect(cards.nth(1)).to_contain_text("4 sets × 8 reps")
            await expect(cards.nth(2)).to_contain_text("2.5 km")
            await expect(cards.nth(2)).to_contain_text("3%")
            page.once("dialog", lambda dialog: dialog.accept())
            await (
                cards.nth(0)
                .get_by_role("button", name="Remove Planning Treadmill Walk")
                .click()
            )
            await expect(cards).to_have_count(2)
            await expect(cards.nth(0)).to_contain_text("Playwright Bench Press")
            await expect(cards.nth(1)).to_contain_text("2.5 km")
        finally:
            await browser.close()


@pytest.mark.asyncio
async def test_exercise_filters_persist_across_catalog_pages(browser_app):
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
            await page.goto(f"{browser_app['base_url']}/discover/exercises")

            await page.locator('input[name="search"]').fill("Pagination Match")
            await page.locator('select[name="type"]').select_option("strength")
            await page.locator('select[name="muscle"]').select_option("chest")
            await page.locator('select[name="equipment"]').select_option("barbell")
            await page.get_by_role("button", name="Filter").click()
            await expect(page.get_by_text("1–9 of 11")).to_be_visible()
            await expect(
                page.get_by_role("link", name="Pagination Match 00")
            ).to_be_visible()
            await expect(
                page.get_by_role("link", name="Pagination Match Cardio Treadmill")
            ).to_have_count(0)
            await expect(page.locator('select[name="activity_type"]')).to_have_count(0)

            await page.get_by_role("link", name="Next →").click()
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
            await expect(
                page.get_by_role("link", name="Pagination Match 09")
            ).to_be_visible()
            await expect(
                page.get_by_role("link", name="Pagination Match Strength Dumbbell")
            ).to_have_count(0)
            await expect(page.locator('select[name="type"]')).to_have_value("strength")
            await expect(page.locator('select[name="muscle"]')).to_have_value("chest")
            await expect(page.locator('select[name="equipment"]')).to_have_value(
                "barbell"
            )
            await page.get_by_role("link", name="← Prev").click()
            await expect(page.get_by_text("1–9 of 11")).to_be_visible()

            await page.get_by_role("link", name="Clear").click()
            await page.locator('input[name="search"]').fill("Pagination Match")
            await page.get_by_role("button", name="Filter").click()
            await expect(page.get_by_text("1–9 of 15")).to_be_visible()
            await page.get_by_role("link", name="Next →").click()
            await expect(
                page.get_by_role("link", name="Pagination Match Cardio Treadmill")
            ).to_be_visible()
            await expect(
                page.get_by_role("link", name="Pagination Match Strength Dumbbell")
            ).to_be_visible()

            await page.get_by_role("link", name="Clear").click()
            await page.locator('select[name="muscle"]').select_option("chest")
            await page.get_by_role("button", name="Filter").click()
            await expect(page.get_by_text("1–9 of 12")).to_be_visible()
            await expect(
                page.get_by_role("link", name="Pagination Match 00")
            ).to_be_visible()
            await expect(
                page.get_by_role("link", name="Pagination Match Strength Back")
            ).to_have_count(0)

            await page.get_by_role("link", name="Clear").click()
            await page.locator('select[name="equipment"]').select_option("dumbbell")
            await page.get_by_role("button", name="Filter").click()
            await expect(
                page.get_by_role("link", name="Pagination Match Strength Dumbbell")
            ).to_be_visible()
            await expect(
                page.get_by_role("link", name="Pagination Match 00")
            ).to_have_count(0)

            await page.get_by_role("link", name="Clear").click()
            await page.get_by_label("Type", exact=True).select_option("cardio")
            await page.get_by_role("button", name="Filter").click()
            await expect(
                page.get_by_role("link", name="Pagination Match Cardio Treadmill")
            ).to_be_visible()
            await expect(
                page.get_by_role("link", name="Pagination Match Cardio Walk")
            ).to_be_visible()
            await expect(
                page.get_by_role("link", name="Pagination Match 00")
            ).to_have_count(0)
            await expect(page.locator('select[name="muscle"]')).to_have_count(0)
            await expect(page.locator('select[name="category"]')).to_have_count(0)
            await expect(page.locator('select[name="activity_type"]')).to_be_visible()

            await page.get_by_label("Activity", exact=True).select_option("treadmill")
            await page.get_by_role("button", name="Filter").click()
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
            await page.get_by_role("button", name="Filter").click()
            await expect(page.get_by_text("No exercises found")).to_be_visible()
            await expect(
                page.get_by_role("link", name="+ Add Exercise")
            ).to_be_visible()
            await expect(page.get_by_role("link", name="Clear")).to_be_visible()
        finally:
            await browser.close()


async def assert_exercise_anatomy(page, base_url):
    await page.evaluate("document.fonts.ready")
    card = page.get_by_role("region", name="Muscles worked")
    legend = card.locator(".workout-muscle-map-legend")
    await expect(legend.locator("p")).to_have_text(["Primary", "Secondary", "Tertiary"])
    diagram = card.locator("svg")
    await expect(diagram).to_be_visible()
    for outline in ("outline", "outline_back"):
        await expect(diagram.locator(f'use[href$="#{outline}"]')).to_have_count(1)
    key = await legend.bounding_box()
    image = await diagram.bounding_box()
    bounds = await card.bounding_box()
    assert key["x"] + key["width"] <= image["x"]
    assert image["x"] + image["width"] <= bounds["x"] + bounds["width"]
    workout = await page.context.new_page()
    try:
        await workout.set_viewport_size(page.viewport_size)
        await workout.goto(base_url + "/discover/workouts/beginner-5x5-1")
        await workout.evaluate("document.fonts.ready")
        reference = workout.get_by_role("region", name="Muscles worked")
        for actual, target in ((bounds, reference), (image, reference.locator("svg"))):
            expected = await target.bounding_box()
            for dimension in ("width", "height"):
                assert actual[dimension] == pytest.approx(expected[dimension], abs=1)
    finally:
        await workout.close()
    return card


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("viewport_name", "viewport"),
    [
        ("mobile", {"width": 390, "height": 844}),
        ("desktop", {"width": 1280, "height": 800}),
    ],
)
async def test_exercise_catalog_discovers_cardio_and_strength_on_mobile_and_desktop(
    browser_app, viewport_name, viewport
):
    engine = create_engine(browser_app["database_url"])
    with Session(engine) as db:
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

    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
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
            await page.goto(f"{browser_app['base_url']}/discover/exercises")

            await page.get_by_label("Type", exact=True).select_option("cardio")
            await page.get_by_role("button", name="Filter").click()
            await expect(page.get_by_role("link", name=treadmill_name)).to_be_visible()
            await expect(page.get_by_role("link", name=run_name)).to_be_visible()
            await expect(
                page.get_by_role("link", name="Playwright Bench Press")
            ).to_have_count(0)

            await page.get_by_label("Activity", exact=True).select_option("treadmill")
            await page.get_by_role("button", name="Filter").click()
            await expect(page.get_by_role("link", name=treadmill_name)).to_be_visible()
            await expect(page.get_by_role("link", name=run_name)).to_have_count(0)

            await page.get_by_role("link", name=treadmill_name).click()
            await expect(
                page.get_by_role("heading", name=treadmill_name)
            ).to_be_visible()
            await expect(page.get_by_text("Activity type")).to_be_visible()
            await expect(
                page.get_by_text("Treadmill", exact=True).first
            ).to_be_visible()
            await expect(page.get_by_text("Supported measurements")).to_be_visible()
            await expect(page.get_by_text("Duration (hh:mm:ss)")).to_be_visible()
            await expect(page.get_by_text("Distance (km)")).to_be_visible()
            await expect(page.get_by_text("Incline (%)")).to_be_visible()
            await expect(
                page.get_by_role("link", name="Track personal progress")
            ).to_be_visible()
            await expect(
                page.get_by_role("region", name="Muscles worked")
            ).to_have_count(0)

            await page.goto(
                f"{browser_app['base_url']}/discover/exercises?type=strength&activity_type=walking&search=Playwright"
            )
            await expect(
                page.get_by_role("link", name="Playwright Bench Press")
            ).to_be_visible()
            await expect(page.get_by_role("link", name=treadmill_name)).to_have_count(0)
            await expect(page.locator('select[name="muscle"]')).to_be_visible()
            await expect(page.get_by_label("Activity", exact=True)).to_have_count(0)

            await page.get_by_role("link", name="Playwright Bench Press").click()
            await assert_exercise_anatomy(page, browser_app["base_url"])
            await page.go_back()
            await page.locator('input[name="search"]').fill("Discovery")
            await page.get_by_role("button", name="Filter").click()
            await expect(page.get_by_text("No exercises found")).to_be_visible()

            await page.goto(
                f"{browser_app['base_url']}/discover/exercises?type=cardio&muscle=quads&category=strength&search={treadmill_name}"
            )
            await expect(page.get_by_role("link", name=treadmill_name)).to_be_visible()
        finally:
            await browser.close()


@pytest.mark.asyncio
async def test_create_and_inspect_private_exercise(browser_app):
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
            await page.goto(f"{browser_app['base_url']}/exercises")
            await page.get_by_role("link", name="New Exercise").click()

            roles = page.locator("dl").filter(has_text="Secondary")
            await expect(roles.locator("dt")).to_have_text(
                ["Primary", "Secondary", "Tertiary"]
            )
            await page.evaluate("document.fonts.ready")
            for width in (320, 390, 1024, 1280):
                await page.set_viewport_size({"width": width, "height": 800})
                gaps = await page.evaluate(
                    """() => {
                        const fields = ["strength_unit", "category", "description"]
                            .map(id => document.getElementById(id));
                        return fields.map((field, i) => {
                            const label = field.labels[0].getBoundingClientRect();
                            const previous = i ? fields[i - 1] : document.getElementById("required-equipment");
                            return [label.top - previous.getBoundingClientRect().bottom,
                                    field.getBoundingClientRect().top - label.bottom];
                        });
                    }"""
                )
                assert gaps == [[20, 8]] * 3, (width, gaps)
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

            category = page.get_by_role("combobox", name="Equipment category")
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
            await (
                page.locator(".muscle-row")
                .first.locator('select[name$="[muscle]"]')
                .select_option("chest")
            )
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
            first_row = page.locator(".muscle-row").nth(0)
            await first_row.locator('select[name$="[muscle]"]').select_option("quads")
            await first_row.locator('select[name$="[role]"]').select_option("primary")
            await page.get_by_role("button", name="+ Add").click()
            second_row = page.locator(".muscle-row").nth(1)
            await second_row.locator('select[name$="[muscle]"]').select_option("glutes")
            await second_row.locator('select[name$="[role]"]').select_option(
                "secondary"
            )
            await page.get_by_role("button", name="+ Add").click()
            third_row = page.locator(".muscle-row").nth(2)
            await third_row.locator('select[name$="[muscle]"]').select_option(
                "hamstrings"
            )
            await third_row.locator('select[name$="[role]"]').select_option("tertiary")
            await page.get_by_role("button", name="+ Add").click()
            fourth_row = page.locator(".muscle-row").nth(3)
            await fourth_row.locator('select[name$="[muscle]"]').select_option("chest")
            await fourth_row.get_by_role("button", name="×").click()
            await expect(page.locator(".muscle-row")).to_have_count(3)

            await page.get_by_role("button", name="Create Exercise").click()
            await expect(
                page.get_by_text("'Personal Dumbbell Press' already exists")
            ).to_be_visible()
            await expect(page.locator('textarea[name="description"]')).to_have_value(
                "A duplicate entry that should remain editable."
            )
            await expect(page.locator('select[name="category"]')).to_have_value(
                "hypertrophy"
            )
            await expect(
                page.locator('.muscle-row select[name="muscles[1][muscle]"]')
            ).to_have_value("glutes")
            await expect(
                page.locator('.muscle-row select[name="muscles[2][role]"]')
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
            await first_row.locator('select[name$="[muscle]"]').select_option("quads")
            await first_row.locator('select[name$="[role]"]').select_option("primary")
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
            await expect(
                page.get_by_text("Dumbbells, Adjustable bench")
            ).to_be_visible()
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
                assert await page.evaluate(
                    "document.documentElement.scrollWidth <= innerWidth"
                )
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
                page.get_by_role("paragraph").filter(
                    has_text="Hold one dumbbell at your side"
                )
            ).to_be_visible()
            await expect(
                page.get_by_role("paragraph").filter(
                    has_text="Brace and hinge from the hips"
                )
            ).to_be_visible()
            card = await assert_exercise_anatomy(page, browser_app["base_url"])
            for role, muscle, color in (
                ("Primary", "Quads", "rgb(239, 68, 68)"),
                ("Secondary", "Glutes", "rgb(250, 204, 21)"),
                ("Tertiary", "Hamstrings", "rgb(34, 197, 94)"),
            ):
                await expect(
                    card.locator(f'use[href$="#{muscle.lower()}"]')
                ).to_have_css("fill", color)
                row = page.locator("div.justify-between").filter(
                    has=page.get_by_text(role, exact=True)
                )
                await expect(row.get_by_text(muscle, exact=True)).to_be_visible()
            await expect(
                page.get_by_role("link", name="▶ Watch Demo")
            ).to_have_attribute("href", "https://example.test/single-leg-rdl")

            await page.get_by_text("Edit details").click()
            await page.locator('textarea[name="instructions"]').fill("Slow hinge")
            await page.get_by_role("button", name="Save details").click()
            await expect(
                page.get_by_role("paragraph").filter(has_text="Slow hinge")
            ).to_be_visible()
            await page.get_by_role("button", name="Archive Exercise").click()
            await page.get_by_role("button", name="Restore Exercise").click()
            await expect(
                page.get_by_role("button", name="Archive Exercise")
            ).to_be_visible()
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
            await expect(
                preview_nav.get_by_role("link", name="Exercises")
            ).to_have_attribute("href", "/exercises" + filters)
            await page.get_by_role("link", name="Cancel").click()
            await expect(page).to_have_url(draft + filters)
            await page.get_by_label("Public author name").fill("Coach R")
            await page.get_by_role("button", name="Preview publication").click()
            await page.get_by_role("button", name="Publish Exercise").click()
            listing = page.url
            await expect(
                page.get_by_role("button", name="Save Exercise")
            ).to_have_count(0)
            await expect(
                page.get_by_role("link", name="Open your Exercise")
            ).to_have_attribute("href", urlparse(draft).path)
            program = browser_app["base_url"] + "/programs/" + browser_app["program_id"]
            await page.goto(f"{program}/workouts/{workout_id}")
            await page.get_by_placeholder("Search exercises...").fill("Coach R")
            await page.locator("#exercise-results").get_by_text("By Coach R").click()
            await page.get_by_role("button", name="Add to Workout").click()
            await expect(
                page.get_by_role("link", name="Community Single Leg RDL · By Coach R")
            ).to_be_visible()
            await second_page.goto(listing)
            await expect(
                second_page.get_by_text("By Coach R", exact=False)
            ).to_be_visible()
            await second_page.get_by_role("button", name="Save Exercise").click()
            await second_page.get_by_text("Report Exercise").click()
            await second_page.get_by_label("Reason").fill("Private feedback")
            await second_page.get_by_role(
                "button", name="Submit private report"
            ).click()
            await expect(second_page.get_by_text("Report received")).to_be_visible()
            await page.goto(draft)
            await page.get_by_role("button", name="Withdraw Exercise").click()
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
            await expect(
                preview_nav.get_by_role("link", name="Published")
            ).to_have_attribute("href", "/exercises/published")
            await page.get_by_role("link", name="Cancel").click()
            await expect(page).to_have_url(published_draft)
            await page.get_by_role("button", name="Preview publication").click()
            await page.get_by_role("button", name="Republish Exercise").click()
            await expect(page).to_have_url(listing + "?from_published=true")
            await second_page.reload()
            await second_page.get_by_role("link", name="View Exercise").click()
            await expect(second_page).to_have_url(listing + "?from_saved=true")
            await second_page.get_by_role("button", name="Remove from Saved").click()
            await expect(second_page).to_have_url(
                browser_app["base_url"] + "/exercises/saved"
            )
        finally:
            await browser.close()


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("viewport_name", "viewport"),
    [
        ("mobile", {"width": 390, "height": 844}),
        ("desktop", {"width": 1280, "height": 800}),
    ],
)
async def test_create_and_rediscover_custom_cardio_exercise(
    browser_app, viewport_name, viewport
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

    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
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
            await expect(page.locator(".muscle-row").first).to_be_visible()
            await expect(page.locator('select[name="activity_type"]')).to_be_hidden()

            await page.locator('select[name="exercise_type"]').select_option("cardio")
            await expect(page.locator('select[name="category"]')).to_be_hidden()
            await expect(page.locator(".muscle-row").first).to_be_hidden()
            await expect(page.locator('select[name="activity_type"]')).to_be_visible()
            await expect(
                page.locator('input[name="measurements"][value="distance"]')
            ).to_be_hidden()

            await page.locator('input[name="name"]').fill(exercise_name)
            await page.get_by_role("button", name="Create Exercise").click()
            await expect(
                page.get_by_text("Select an activity type").last
            ).to_be_visible()

            await page.locator('select[name="activity_type"]').select_option("other")
            for measurement in ("distance", "power", "heart_rate"):
                await expect(
                    page.locator(f'input[name="measurements"][value="{measurement}"]')
                ).to_be_visible()
            await page.locator('select[name="equipment"]').select_option("machine")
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

            await page.locator('select[name="exercise_type"]').select_option("strength")
            await expect(page.locator('select[name="category"]')).to_be_visible()
            await expect(page.locator(".muscle-row").first).to_be_visible()
            await expect(page.locator('select[name="activity_type"]')).to_be_hidden()
            await page.locator('select[name="exercise_type"]').select_option("cardio")

            await page.get_by_role("button", name="Create Exercise").click()
            await expect(page).to_have_url(f"{browser_app['base_url']}/exercises")

            await page.goto(f"{browser_app['base_url']}/exercises/new")
            await page.locator('select[name="exercise_type"]').select_option("cardio")
            await page.locator('select[name="activity_type"]').select_option("other")
            await page.locator('input[name="name"]').fill(exercise_name)
            await page.locator('select[name="equipment"]').select_option("machine")
            await page.locator('textarea[name="description"]').fill(
                "A duplicate rower entry that must remain editable."
            )
            await page.locator('textarea[name="instructions"]').fill(
                "Duplicate rower setup"
            )
            await page.locator('input[name="measurements"][value="distance"]').check()
            await page.locator('input[name="measurements"][value="calories"]').check()
            await page.get_by_role("button", name="Create Exercise").click()

            await expect(
                page.get_by_text(f"{exercise_name}' already exists")
            ).to_be_visible()
            await expect(page.locator('select[name="exercise_type"]')).to_have_value(
                "cardio"
            )
            await expect(page.locator('select[name="activity_type"]')).to_have_value(
                "other"
            )
            await expect(page.locator('select[name="equipment"]')).to_have_value(
                "machine"
            )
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
            await page.get_by_label("Exercise Type").select_option("cardio")
            await page.get_by_label("Activity Type").select_option("other")
            await page.get_by_label("Floors climbed").check()
            await page.get_by_label("Activity Type").select_option("walking")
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

            await expect(
                page.get_by_role("heading", name=exercise_name)
            ).to_be_visible()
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
            await expect(
                page.get_by_role("region", name="Muscles worked")
            ).to_have_count(0)
            await expect(
                page.get_by_role("link", name="▶ Watch Demo")
            ).to_have_attribute("href", "https://example.test/custom-rower")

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
            await expect(
                second_page.get_by_role("link", name=exercise_name)
            ).to_have_count(0)
            assert (await second_page.goto(page.url)).status == 404
        finally:
            await browser.close()


@pytest.mark.asyncio
async def test_ui_created_workout_starts_resumes_and_blocks_cross_program_start(
    browser_app,
):
    engine = create_engine(browser_app["database_url"])
    with Session(engine) as db:
        seeded_active = db.get(WorkoutSession, browser_app["active_session_id"])
        if seeded_active is not None:
            db.delete(seeded_active)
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
                        "url": browser_app["base_url"],
                    }
                ]
            )
            page = await context.new_page()

            async def create_program_and_workout(program_name, workout_name):
                await page.goto(f"{browser_app['base_url']}/programs/new")
                await page.get_by_label("Program Name").fill(program_name)
                await page.get_by_role("button", name="Create Program").click()
                await expect(
                    page.get_by_role("heading", name=program_name)
                ).to_be_visible()
                await page.get_by_role("link", name="Add Workout").first.click()
                await page.get_by_label("Workout Name").fill(workout_name)
                await page.get_by_role("button", name="Create Workout").click()
                await page.get_by_role("link", name=program_name).click()
                await page.get_by_role("link", name=workout_name).click()
                await page.get_by_placeholder("Search exercises...").fill(
                    "Playwright Bench"
                )
                exercise = page.get_by_role("button", name="Playwright Bench Press")
                await expect(exercise).to_be_visible()
                await exercise.click()
                await page.locator('input[name="sets"]').fill("2")
                await page.locator('input[name="reps"]').fill("8")
                await page.get_by_role("button", name="Add to Workout").click()
                await expect(page.get_by_text("2 sets × 8 reps")).to_be_visible()
                return page.url

            first_workout_url = await create_program_and_workout(
                "Resume Program", "Resume Day"
            )
            await page.get_by_role("button", name="▶ Start").click()
            session_url = page.url
            await expect(page.get_by_role("heading", name="Resume Day")).to_be_visible()
            rows = page.locator(".set-row")
            await expect(rows).to_have_count(2)
            await expect(rows.nth(0)).to_have_attribute("data-set-number", "1")
            await expect(rows.nth(1)).to_have_attribute("data-set-number", "2")
            await expect(page.locator("#elapsed-time")).not_to_have_text("0:00")

            first_row = rows.nth(0)
            await first_row.locator('input[name="weight_kg"]').fill("42.5")
            await first_row.locator('input[name="reps_completed"]').fill("8")
            await first_row.get_by_role("button", name="Complete set 1").click()
            await expect(first_row.get_by_role("status")).to_have_text("Saved.")
            await expect(first_row.locator('input[name="weight_kg"]')).to_be_disabled()

            await page.goto(first_workout_url)
            await page.get_by_role("button", name="▶ Start").click()
            await expect(page).to_have_url(session_url)
            resumed_first_row = page.locator(".set-row").nth(0)
            await expect(resumed_first_row).to_have_attribute("data-completed", "")
            await expect(
                resumed_first_row.locator('input[name="weight_kg"]')
            ).to_have_value("42.5")
            await expect(
                resumed_first_row.locator('input[name="reps_completed"]')
            ).to_have_value("8")

            await create_program_and_workout("Other Program", "Other Day")
            await page.get_by_role("button", name="▶ Start").click()
            await expect(
                page.get_by_role("heading", name="Resume an Active Session")
            ).to_be_visible()
            await expect(
                page.get_by_text("Finish or abandon your active sessions")
            ).to_be_visible()
            await page.get_by_role("link", name="Resume Resume Day").click()
            await expect(page).to_have_url(session_url)
            await expect(
                page.locator(".set-row").nth(0).locator('input[name="weight_kg"]')
            ).to_have_value("42.5")
        finally:
            await browser.close()


@pytest.mark.asyncio
async def test_removing_prescribed_exercise_keeps_order_and_session_history(
    browser_app,
):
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
            await page.goto(f"{browser_app['base_url']}/programs")
            await page.get_by_role("link", name="Browser Test Program").click()
            await page.get_by_role("link", name="Browser Test Workout").click()

            prescription_links = page.locator("a[href^='/discover/exercises/']")
            await expect(prescription_links).to_have_count(2)
            await expect(prescription_links.nth(0)).to_have_text(
                "Playwright Bench Press"
            )
            await expect(prescription_links.nth(1)).to_have_text(
                "Playwright Back Squat"
            )
            bench_card = page.locator("[data-workout-exercise-id]").filter(
                has=page.get_by_role("link", name="Playwright Bench Press")
            )
            page.once("dialog", lambda dialog: dialog.accept())
            await bench_card.get_by_role(
                "button", name="Remove Playwright Bench Press"
            ).click()

            remaining_links = page.locator("a[href^='/discover/exercises/']")
            await expect(remaining_links).to_have_count(1)
            await expect(remaining_links.first).to_have_text("Playwright Back Squat")
            await expect(page.get_by_text("No exercises yet")).to_have_count(0)

            await page.goto(
                f"{browser_app['base_url']}/sessions/{browser_app['current_session_id']}"
            )
            await expect(
                page.get_by_role("link", name="Playwright Bench Press")
            ).to_be_visible()
            await expect(page.get_by_text("62.0 kg", exact=True)).to_be_visible()
            await expect(page.get_by_text("11 reps", exact=True)).to_be_visible()
        finally:
            await browser.close()


@pytest.mark.asyncio
async def test_archive_conflict_and_independent_restore_preserve_history(browser_app):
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
            await page.goto(f"{browser_app['base_url']}/programs")
            await page.get_by_role("link", name="Browser Test Program").click()
            program_url = page.url
            await page.get_by_role("link", name="Browser Test Workout").click()
            await page.get_by_role("button", name="▶ Start").click()
            active_session_url = page.url
            await expect(
                page.get_by_role("heading", name="Browser Test Workout")
            ).to_be_visible()

            await page.goto(program_url)
            await page.get_by_role("button", name="Archive Program").click()
            await expect(
                page.get_by_text(
                    "Finish or abandon the Active Session before archiving this plan."
                )
            ).to_be_visible()

            await page.goto(active_session_url)
            page.once("dialog", lambda dialog: dialog.accept())
            await page.get_by_role("button", name="Finish Workout").click()
            await expect(
                page.get_by_role("link", name="Playwright Back Squat")
            ).to_be_visible()

            await page.goto(program_url)
            await page.get_by_role("link", name="Add Workout").first.click()
            await page.get_by_label("Workout Name").fill("Independent Archived Workout")
            await page.get_by_role("button", name="Create Workout").click()
            await page.get_by_role("link", name="Browser Test Program").click()
            await page.get_by_role("link", name="Independent Archived Workout").click()
            await page.get_by_role("button", name="Archive Workout").click()
            await page.get_by_role("link", name="Archived Workouts", exact=True).click()
            await page.get_by_role("link", name="Independent Archived Workout").click()
            await expect(
                page.get_by_text("Archived Workout", exact=True)
            ).to_be_visible()
            await expect(page.get_by_role("button", name="▶ Start")).to_have_count(0)

            await page.goto(program_url)
            await page.get_by_role("button", name="Archive Program").click()
            await page.get_by_role("link", name="Programs", exact=True).click()
            await page.get_by_role("link", name="Archived", exact=True).click()
            await page.get_by_role("link", name="Browser Test Program").click()
            await page.get_by_role("button", name="Restore Program").click()
            await expect(
                page.get_by_role("link", name="Browser Test Workout")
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
                page.get_by_role("link", name="Playwright Bench Press")
            ).to_be_visible()
            await expect(page.get_by_text("62.0 kg", exact=True)).to_be_visible()
        finally:
            await browser.close()


@pytest.mark.asyncio
async def test_set_suggestions_validation_finish_and_abandon_paths(browser_app):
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
            base_url = browser_app["base_url"]
            await page.goto(f"{base_url}/programs/new")
            await page.get_by_label("Program Name").fill("Recording Paths Program")
            await page.get_by_role("button", name="Create Program").click()
            program_url = page.url
            await page.get_by_role("link", name="Add Workout").first.click()
            await page.get_by_label("Workout Name").fill("Recording Paths Day")
            await page.get_by_role("button", name="Create Workout").click()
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
                            reps_completed=8,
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

            await page.get_by_role("button", name="▶ Start").click()
            bench = page.locator("#exercise-list > div").filter(
                has=page.get_by_role("link", name="Playwright Bench Press")
            )
            squat = page.locator("#exercise-list > div").filter(
                has=page.get_by_role("link", name="Playwright Back Squat")
            )
            bench_weight = bench.locator('input[name="weight_kg"]')
            bench_reps = bench.locator('input[name="reps_completed"]')
            await expect(bench_weight.nth(0)).to_have_attribute("placeholder", "60.0")
            await expect(bench_reps.nth(0)).to_have_attribute("placeholder", "8")
            await bench_weight.nth(0).fill("65")
            await bench_reps.nth(0).fill("9")
            await bench.get_by_role("button", name="Complete set 1").click()
            await expect(bench.get_by_role("status").nth(0)).to_have_text("Saved.")
            await expect(bench_weight.nth(0)).to_have_value("65")

            await bench_weight.nth(1).fill("-5")
            await bench_reps.nth(1).fill("8")
            await bench.get_by_role("button", name="Complete set 2").click()
            await expect(bench.get_by_role("status").nth(1)).to_have_text(
                "Could not save this set. Try again."
            )
            await expect(bench_weight.nth(1)).to_be_enabled()
            await bench_weight.nth(1).fill("50")
            await bench.get_by_role("button", name="Retry set 2").click()
            await expect(bench.get_by_role("status").nth(1)).to_have_text("Saved.")
            await expect(bench_weight.nth(1)).to_have_value("50")

            squat_weight = squat.locator('input[name="weight_kg"]')
            squat_reps = squat.locator('input[name="reps_completed"]')
            await expect(squat_weight).to_have_attribute("placeholder", "0.0")
            await expect(squat_reps).to_have_attribute("placeholder", "0")
            await squat.get_by_role("button", name="Complete set 1").click()
            await expect(squat.get_by_role("status")).to_have_text("Saved.")
            await expect(squat_weight).to_have_value("0")
            await expect(squat_reps).to_have_value("0")

            page.once("dialog", lambda dialog: dialog.accept())
            await page.get_by_role("button", name="Finish Workout").click()
            await expect(page.get_by_text("2/3 sets", exact=False)).to_be_visible()
            await expect(page.get_by_text("1/1 sets", exact=False)).to_be_visible()
            await expect(page.get_by_text("50.0 kg", exact=True)).to_be_visible()
            await expect(page.get_by_text("— kg", exact=True)).to_be_visible()
            await expect(page.get_by_text("— reps", exact=True)).to_be_visible()

            await page.goto(program_url)
            await page.get_by_role("link", name="Add Workout").first.click()
            await page.get_by_label("Workout Name").fill("After Abandon Day")
            await page.get_by_role("button", name="Create Workout").click()
            await page.get_by_role("link", name="Recording Paths Program").click()
            await page.get_by_role("link", name="After Abandon Day").click()
            await add_exercise("Playwright Bench Press", 1, 5)
            await page.get_by_role("button", name="▶ Start").click()
            await expect(
                page.get_by_role("heading", name="After Abandon Day")
            ).to_be_visible()
            page.once("dialog", lambda dialog: dialog.accept())
            await page.get_by_role("button", name="Abandon").click()
            await expect(page).to_have_url(f"{base_url}/sessions")

            await page.goto(recording_workout_url)
            await page.get_by_role("button", name="▶ Start").click()
            await expect(
                page.get_by_role("heading", name="Recording Paths Day")
            ).to_be_visible()
        finally:
            await browser.close()


@pytest.mark.asyncio
async def test_session_history_links_summaries_deletion_and_empty_state(browser_app):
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
            base_url = browser_app["base_url"]
            await page.goto(f"{base_url}/programs/new")
            await page.get_by_label("Program Name").fill("History Journey Program")
            await page.get_by_role("button", name="Create Program").click()
            await page.get_by_role("link", name="Add Workout").first.click()
            await page.get_by_label("Workout Name").fill("History Journey Day")
            await page.get_by_role("button", name="Create Workout").click()
            await page.get_by_role("link", name="History Journey Program").click()
            await page.get_by_role("link", name="History Journey Day").click()
            await page.get_by_placeholder("Search exercises...").fill(
                "Playwright Bench Press"
            )
            await page.get_by_role("button", name="Playwright Bench Press").click()
            await page.locator('input[name="sets"]').fill("1")
            await page.locator('input[name="reps"]').fill("8")
            await page.get_by_role("button", name="Add to Workout").click()
            await page.get_by_role("button", name="▶ Start").click()
            active_url = page.url
            active_session_id = active_url.rstrip("/").split("/")[-1]

            await page.goto(f"{base_url}/sessions")
            active_row = page.locator(f'a[href="{active_url.removeprefix(base_url)}"]')
            await expect(
                active_row.get_by_text("In Progress", exact=True)
            ).to_be_visible()
            await active_row.click()
            await expect(
                page.get_by_role("heading", name="History Journey Day")
            ).to_be_visible()
            await expect(page.get_by_role("button", name="Abandon")).to_be_visible()

            weight = page.locator('input[name="weight_kg"]')
            reps = page.locator('input[name="reps_completed"]')
            await weight.fill("50")
            await reps.fill("8")
            await page.get_by_role("button", name="Complete set 1").click()
            await expect(page.get_by_role("status")).to_have_text("Saved.")
            page.once("dialog", lambda dialog: dialog.accept())
            await page.get_by_role("button", name="Finish Workout").click()
            finished_url = page.url
            finished_session_id = finished_url.rstrip("/").split("/")[-1]
            await expect(page.get_by_text("400", exact=True)).to_be_visible()
            await expect(page.get_by_text("Total kg lifted")).to_be_visible()

            await page.goto(f"{base_url}/programs")
            await page.get_by_role("link", name="History Journey Program").click()
            await page.get_by_role("link", name="History Journey Day").click()
            await page.get_by_role("button", name="▶ Start").click()
            second_active_url = page.url
            second_active_id = second_active_url.rstrip("/").split("/")[-1]
            await page.goto(f"{base_url}/sessions")

            active_row = page.locator(f'a[href="/sessions/{second_active_id}"]')
            finished_row = page.locator(f'a[href="/sessions/{finished_session_id}"]')
            await expect(
                active_row.get_by_text("In Progress", exact=True)
            ).to_be_visible()
            await expect(finished_row.get_by_text("Done", exact=True)).to_be_visible()
            await finished_row.click()
            await expect(
                page.get_by_role("heading", name="History Journey Day")
            ).to_be_visible()
            await expect(page.get_by_text("400", exact=True)).to_be_visible()
            await expect(page.get_by_text("8 reps", exact=True)).to_be_visible()

            page.once("dialog", lambda dialog: dialog.accept())
            await page.get_by_role("button", name="Delete", exact=True).click()
            await expect(page).to_have_url(f"{base_url}/sessions")
            await expect(
                page.locator(f'a[href="/sessions/{finished_session_id}"]')
            ).to_have_count(0)
            await expect(
                page.locator(f'a[href="/sessions/{active_session_id}"]')
            ).to_have_count(0)
            missing = await page.request.get(
                f"{base_url}/sessions/{finished_session_id}"
            )
            assert missing.status == 404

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
            await expect(empty_page.get_by_text("No sessions yet")).to_be_visible()
            await expect(
                empty_page.get_by_role("link", name="Go to Library")
            ).to_be_visible()
        finally:
            await browser.close()


@pytest.mark.asyncio
async def test_active_session_completions_move_to_bottom_and_preserve_order(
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

    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
            context = await browser.new_context(
                viewport={"width": 1280, "height": 1800}
            )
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
            await page.get_by_role("button", name="▶ Start").click()

            cards = page.locator("#exercise-list > [data-exercise-card]")
            await expect(cards).to_have_count(4)
            await expect(cards.nth(0).get_by_role("link")).to_have_text(
                exercise_names[0]
            )
            completed_card = page.locator(f"#exercise-{workout_exercise_ids[0]}")
            first_set_status = completed_card.locator(
                '[data-set-number="1"] [role="status"]'
            )
            await completed_card.get_by_role("button", name="Complete set 1").click()
            await expect(first_set_status).to_have_text("Saved.")
            await expect(completed_card).not_to_have_attribute("data-completed", "")
            await expect(completed_card.get_by_title("Drag to reorder")).to_have_count(
                1
            )
            assert (
                await cards.evaluate_all(
                    "items => items.map(item => item.dataset.exerciseId)"
                )
                == workout_exercise_ids
            )

            await completed_card.get_by_role("button", name="Complete set 2").click()
            await expect(
                completed_card.locator('[data-set-number="2"] [role="status"]')
            ).to_have_text("Saved.")
            await expect(completed_card).to_have_attribute("data-completed", "")
            await expect(completed_card.get_by_title("Drag to reorder")).to_have_count(
                0
            )
            await expect(cards.first).to_be_focused()
            await expect(cards.first.get_by_role("link")).to_be_in_viewport()
            expected_order = [
                workout_exercise_ids[1],
                workout_exercise_ids[2],
                workout_exercise_ids[3],
                workout_exercise_ids[0],
            ]
            assert (
                await cards.evaluate_all(
                    "items => items.map(item => item.dataset.exerciseId)"
                )
                == expected_order
            )

            source_handle = page.locator(
                f"#exercise-{workout_exercise_ids[1]} .drag-handle"
            )
            target_card = page.locator(f"#exercise-{workout_exercise_ids[3]}")
            target_box = await target_card.bounding_box()
            source_box = await source_handle.bounding_box()
            assert source_box is not None and target_box is not None
            async with page.expect_response(
                lambda response: response.url.endswith("/order")
            ) as order_response:
                await source_handle.drag_to(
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

            second_completed = page.locator(f"#exercise-{workout_exercise_ids[2]}")
            await second_completed.get_by_role("button", name="Complete set 1").click()
            await expect(second_completed.get_by_role("status")).to_have_text("Saved.")
            expected_order = [
                workout_exercise_ids[3],
                workout_exercise_ids[1],
                workout_exercise_ids[0],
                workout_exercise_ids[2],
            ]
            assert (
                await cards.evaluate_all(
                    "items => items.map(item => item.dataset.exerciseId)"
                )
                == expected_order
            )
            await expect(
                second_completed.get_by_title("Drag to reorder")
            ).to_have_count(0)

            await completed_card.get_by_role("button", name="Edit set 1").click()
            completed_first_set = completed_card.locator('[data-set-number="1"]')
            weight = completed_first_set.locator('input[name="weight_kg"]')
            reps = completed_first_set.locator('input[name="reps_completed"]')
            await weight.fill("62")
            await reps.fill("9")
            await completed_card.get_by_role("button", name="Save set 1").click()
            await expect(completed_first_set.get_by_role("status")).to_have_text(
                "Saved."
            )
            assert (
                await cards.evaluate_all(
                    "items => items.map(item => item.dataset.exerciseId)"
                )
                == expected_order
            )

            await page.reload()
            cards = page.locator("#exercise-list > [data-exercise-card]")
            assert (
                await cards.evaluate_all(
                    "items => items.map(item => item.dataset.exerciseId)"
                )
                == expected_order
            )
            session_url = page.url
            await page.goto(
                f"{browser_app['base_url']}/programs/{program_id}/workouts/{workout_id}"
            )
            await page.get_by_role("button", name="▶ Start").click()
            await expect(page).to_have_url(session_url)
            cards = page.locator("#exercise-list > [data-exercise-card]")
            assert (
                await cards.evaluate_all(
                    "items => items.map(item => item.dataset.exerciseId)"
                )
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
                    workout_session = db.get(
                        WorkoutSession, page.url.rsplit("/", 1)[-1]
                    )
                    assert workout_session is not None
                    assert workout_session.exercise_order == expected_order
                    persisted_prescription = db.scalars(
                        select(WorkoutExercise)
                        .where(WorkoutExercise.workout_id == workout_id)
                        .order_by(WorkoutExercise.position)
                    ).all()
                    assert [
                        item.id for item in persisted_prescription
                    ] == workout_exercise_ids
            finally:
                db_engine.dispose()

            page.once("dialog", lambda dialog: dialog.accept())
            await page.get_by_role("button", name="Finish Workout").click()
            assert page.url.endswith(f"/sessions/{session_url.rsplit('/', 1)[-1]}")
            await expect(page.locator("#exercise-list")).to_have_count(0)
            finished_names = page.locator("main a[href^='/discover/exercises/']")
            assert await finished_names.all_text_contents() == [
                exercise_names[index] for index in [3, 1, 0, 2]
            ]
            await expect(page.locator(".drag-handle")).to_have_count(0)
            await expect(page.get_by_role("button", name="Delete")).to_be_visible()

            await page.goto(
                f"{browser_app['base_url']}/programs/{program_id}/workouts/{workout_id}"
            )
            await page.get_by_role("button", name="▶ Start").click()
            second_cards = page.locator("#exercise-list > [data-exercise-card]")
            completion_order = [3, 1, 0, 2]
            for exercise_index in completion_order:
                exercise_id = workout_exercise_ids[exercise_index]
                card = page.locator(f"#exercise-{exercise_id}")
                set_count = 2 if exercise_index == 0 else 1
                for set_number in range(1, set_count + 1):
                    await card.get_by_role(
                        "button", name=f"Complete set {set_number}"
                    ).click()
                    await expect(
                        card.locator(
                            f'[data-set-number="{set_number}"] [role="status"]'
                        )
                    ).to_have_text("Saved.")
            assert await second_cards.evaluate_all(
                "items => items.map(item => item.dataset.exerciseId)"
            ) == [workout_exercise_ids[index] for index in completion_order]
            page.once("dialog", lambda dialog: dialog.accept())
            await page.get_by_role("button", name="Finish Workout").click()
            finished_names = page.locator("main a[href^='/discover/exercises/']")
            assert await finished_names.all_text_contents() == [
                exercise_names[index] for index in completion_order
            ]
            await expect(page.locator(".drag-handle")).to_have_count(0)
        finally:
            await browser.close()


async def open_section(page, width, name):
    if width == 390:
        await page.get_by_role("button", name="Navigation menu").click()
    await page.locator("header").get_by_role("link", name=name, exact=True).click()


async def check_collection_tabs(tabs, width):
    active = tabs.locator('[aria-current="page"]')
    await expect(active).to_be_in_viewport(ratio=1)
    await expect(active).to_have_css("border-bottom-width", "2px")
    await expect(active).to_have_css("background-color", "rgba(0, 0, 0, 0)")
    assert await active.evaluate(
        "link => getComputedStyle(link).borderBottomColor === getComputedStyle(link).color"
    )
    await assert_tab_spacing(tabs.page, width)


async def test_official_program_discovery_from_programs(browser_app):
    base_url = browser_app["base_url"]
    names = (
        "Mentzer-Inspired Low Volume",
        "Full Body A/B",
        "Upper / Lower",
        "Push / Pull / Legs",
        "Everyday Strength",
        "Walk and Build",
        "Core and Balance",
        "Beginner 5×5",
        "Classic Body-Part Split",
        "Power / Hypertrophy Upper / Lower",
        "Tendon Health",
    )
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
            for account in ("existing", "new"):
                context = await browser.new_context()
                page = await context.new_page()
                if account == "existing":
                    await context.add_cookies(
                        [
                            {
                                "name": "session",
                                "value": browser_app["session_cookie"],
                                "url": base_url,
                            }
                        ]
                    )
                    await page.goto(base_url)
                else:
                    await page.goto(base_url)
                    await page.get_by_role("link", name="Sign in with Google").click()
                    await expect(
                        page.get_by_role("heading", name="Local")
                    ).to_be_visible()

                for width in (390, 1280):
                    await page.set_viewport_size({"width": width, "height": 800})
                    await open_section(page, width, "Library")
                    destinations = page.get_by_role(
                        "navigation", name="Library destinations"
                    )
                    await expect(
                        destinations.locator('[aria-current="page"]')
                    ).to_have_text("Current")
                    await page.get_by_text("Create", exact=True).click()
                    links = page.locator("main details[open]").get_by_role("link")
                    await expect(links).to_have_text(
                        ["New Program", "New Workout", "New Exercise"]
                    )
                    for link in await links.all():
                        await expect(link).to_have_css("text-align", "left")
                        await expect(link).to_have_css("border-width", "0px")
                    await expect(links.nth(1)).to_have_attribute(
                        "href", "/workouts/new"
                    )
                    await expect(
                        page.get_by_role("link", name="New Exercise")
                    ).to_have_attribute("href", "/exercises/new")
                    await page.get_by_role("link", name="New Program").click()
                    await expect(page).to_have_url(f"{base_url}/programs/new")
                    await page.go_back()
                    await page.reload()
                    labels = [
                        "Current",
                        "Programs",
                        "Workouts",
                        "Exercises",
                    ]
                    for label in labels:
                        await destinations.get_by_role(
                            "link", name=label, exact=True
                        ).click()
                        await page.reload()
                        await expect(destinations.get_by_role("link")).to_have_text(
                            labels
                        )
                        await expect(
                            destinations.locator('[aria-current="page"]')
                        ).to_have_text(label)
                        breadcrumb = page.get_by_role("navigation", name="Breadcrumb")
                        await expect(
                            breadcrumb.get_by_role("link", name="Library", exact=True)
                        ).to_be_visible()
                        await expect(
                            breadcrumb.locator('[aria-current="page"]')
                        ).to_have_text(label)
                        await page.evaluate("document.fonts.ready")
                        await check_collection_tabs(destinations, width)
                        if label in ("Programs", "Workouts", "Exercises"):
                            await expect(
                                page.get_by_role(
                                    "link", name=f"+ New {label[:-1]}", exact=True
                                )
                            ).to_have_attribute("href", f"/{label.lower()}/new")
                            views = page.get_by_role(
                                "navigation", name=f"{label[:-1]} filter"
                            )
                            await expect(views.get_by_role("link")).to_have_text(
                                ["Unarchived", "Archived", "Saved", "Published"]
                            )
                            for view in (
                                "Unarchived",
                                "Archived",
                                "Saved",
                                "Published",
                            ):
                                if view != "Unarchived":
                                    await views.get_by_role(
                                        "link", name=view, exact=True
                                    ).click()
                                selected = views.locator('[aria-current="page"]')
                                await expect(selected).to_have_text(view)
                                await expect(selected).to_be_in_viewport(ratio=1)
                                await expect(selected).to_have_css(
                                    "border-bottom-width", "0px"
                                )
                                await expect(selected).to_have_css("font-weight", "600")
                                assert await selected.evaluate(
                                    """link => {
                                        const track = getComputedStyle(link.parentElement);
                                        const fill = getComputedStyle(link).backgroundColor;
                                        return fill !== track.backgroundColor &&
                                            fill !== 'rgba(0, 0, 0, 0)';
                                    }"""
                                )
                                await expect(
                                    destinations.locator('[aria-current="page"]')
                                ).to_have_text(label)
                                await expect(
                                    breadcrumb.locator('[aria-current="page"]')
                                ).to_have_text(label)
                                if view in ("Archived", "Saved", "Published"):
                                    await expect(page).to_have_url(
                                        f"{base_url}/{label.lower()}/{view.lower()}"
                                    )
                                if label == "Exercises":
                                    await expect(
                                        page.locator("#filter-form")
                                    ).to_have_count(0)
                                    await expect(
                                        page.get_by_text("Private to you")
                                    ).to_have_count(0)
                                if account == "new":
                                    message = page.get_by_text(
                                        f"No {view.lower()} {label} yet.", exact=True
                                    )
                                    discover = page.get_by_role(
                                        "link", name=f"Discover {label}", exact=True
                                    )
                                    await expect(message).to_be_visible()
                                    await expect(discover).to_have_attribute(
                                        "href", f"/discover/{label.lower()}"
                                    )
                                    text_box = await message.bounding_box()
                                    link_box = await discover.bounding_box()
                                    assert (
                                        link_box["y"]
                                        >= text_box["y"] + text_box["height"] + 16
                                    )
                    await page.go_back()
                    await expect(
                        destinations.locator('[aria-current="page"]')
                    ).to_have_text("Exercises")
                    await expect(page).to_have_url(f"{base_url}/exercises/saved")
                    await destinations.get_by_role(
                        "link", name="Current", exact=True
                    ).click()

                    if account == "existing":
                        await expect(
                            page.get_by_role("heading", name="Browser Test Program")
                        ).to_be_visible()
                        await destinations.get_by_role("link", name="Programs").click()
                        await page.get_by_role(
                            "link", name="Archived", exact=True
                        ).click()
                        await expect(page).to_have_url(f"{base_url}/programs/archived")
                        await expect(
                            destinations.locator('[aria-current="page"]')
                        ).to_have_text("Programs")
                    else:
                        await expect(
                            page.get_by_text("No programs yet")
                        ).to_be_visible()

                    await open_section(page, width, "Discover")
                    await expect(page).to_have_url(f"{base_url}/discover/programs")
                    catalogs = page.get_by_role(
                        "navigation", name="Discover destinations"
                    )
                    await expect(catalogs.get_by_role("link")).to_have_text(
                        ["Programs", "Workouts", "Exercises"]
                    )
                    await expect(
                        catalogs.locator('[aria-current="page"]')
                    ).to_have_text("Programs")
                    breadcrumb = page.get_by_role("navigation", name="Breadcrumb")
                    for label in ("Workouts", "Exercises", "Programs"):
                        await breadcrumb.get_by_role("link", name="Discover").click()
                        await expect(page).to_have_url(f"{base_url}/discover")
                        await expect(catalogs.get_by_role("link")).to_have_count(3)
                        assert await page.evaluate(
                            "document.documentElement.scrollWidth <= window.innerWidth"
                        )
                        await catalogs.get_by_role(
                            "link", name=label, exact=True
                        ).click()
                        await expect(page).to_have_url(
                            f"{base_url}/discover/{label.lower()}"
                        )
                    tab_positions = []
                    for entity in ("Program", "Workout", "Exercise"):
                        await catalogs.get_by_role("link", name=f"{entity}s").click()
                        await expect(
                            catalogs.locator('[aria-current="page"]')
                        ).to_have_text(f"{entity}s")
                        action = page.get_by_role(
                            "link", name=f"+ New {entity}", exact=True
                        )
                        await expect(action).to_be_visible()
                        await expect(action).to_have_attribute(
                            "href", f"/{entity.lower()}s/new"
                        )
                        await page.evaluate("document.fonts.ready")
                        await check_collection_tabs(catalogs, width)
                        tab_positions.append(
                            await catalogs.get_by_role("link").evaluate_all(
                                "links => links.map(link => [link.offsetLeft, link.offsetTop])"
                            )
                        )
                    assert tab_positions[0] == tab_positions[1] == tab_positions[2]
                    await catalogs.get_by_role("link", name="Programs").click()
                    await expect(
                        page.get_by_role("link").get_by_text("Official", exact=True)
                    ).to_have_count(len(names))

                    for name in names:
                        await (
                            page.get_by_role("link")
                            .filter(
                                has=page.get_by_role("heading", name=name, exact=True)
                            )
                            .click()
                        )
                        await expect(
                            page.get_by_role("heading", level=1, name=name)
                        ).to_be_visible()
                        await expect(
                            page.get_by_role("navigation", name="Breadcrumb")
                        ).to_have_text(f"/ Discover / Programs / {name}")
                        await expect(
                            page.get_by_text("Chan Flex", exact=True)
                        ).to_be_visible()
                        await expect(
                            page.get_by_role(
                                "list",
                                name="Supplementary Workouts"
                                if name == "Tendon Health"
                                else "Workout sequence",
                            )
                        ).to_be_visible()
                        assert await page.evaluate(
                            "document.documentElement.scrollWidth <= window.innerWidth"
                        )
                        await (
                            page.get_by_role("navigation", name="Breadcrumb")
                            .get_by_role("link", name="Programs", exact=True)
                            .click()
                        )

                    search = page.get_by_role("searchbox", name="Search Programs")
                    weekly_frequency = page.get_by_label("Sessions per week")
                    await search.fill("  cHaN fLeX  ")
                    await weekly_frequency.select_option("4")
                    await page.get_by_role("button", name="Apply filters").click()
                    await expect(
                        page.get_by_role("link").get_by_text("Official", exact=True)
                    ).to_have_count(2)
                    assert await page.evaluate(
                        "document.documentElement.scrollWidth <= window.innerWidth"
                    )
                    await (
                        page.get_by_role("link")
                        .filter(
                            has=page.get_by_role(
                                "heading", name="Upper / Lower", exact=True
                            )
                        )
                        .click()
                    )
                    await expect(
                        page.get_by_role("list", name="Workout sequence").locator(
                            ":scope > li > details > summary"
                        )
                    ).to_have_count(2)
                    await page.get_by_role("button", name="Save Program").click()
                    await expect(
                        page.get_by_role("button", name="Remove from Saved")
                    ).to_be_visible()
                    await (
                        page.get_by_role("navigation", name="Breadcrumb")
                        .get_by_role("link", name="Programs")
                        .click()
                    )
                    await expect(search).to_have_value("cHaN fLeX")
                    await expect(weekly_frequency).to_have_value("4")
                    await expect(
                        page.get_by_role("link").get_by_text("Official", exact=True)
                    ).to_have_count(2)
                    await search.fill("no such program")
                    await page.get_by_role("button", name="Apply filters").click()
                    await expect(
                        page.get_by_text("No Programs match your filters.")
                    ).to_be_visible()
                    await page.get_by_role("link", name="Clear filters").click()
                    await expect(search).to_have_value("")
                    await expect(weekly_frequency).to_have_value("")
                    await expect(
                        page.get_by_role("link").get_by_text("Official", exact=True)
                    ).to_have_count(len(names))

                    await open_section(page, width, "Library")
                    await expect(page).to_have_url(f"{base_url}/programs")
                    await destinations.get_by_role(
                        "link", name="Programs", exact=True
                    ).click()
                    await page.get_by_role("link", name="Saved", exact=True).click()
                    await page.get_by_role("link", name="Upper / Lower").click()
                    await expect(
                        page.get_by_role("navigation", name="Breadcrumb")
                    ).to_have_text("/ Library / Saved / Upper / Lower")
                    await expect(
                        page.get_by_role("heading", level=1, name="Upper / Lower")
                    ).to_be_visible()
                    await page.get_by_role("button", name="Remove from Saved").click()
                    await expect(
                        page.get_by_role("button", name="Save Program")
                    ).to_be_visible()
                    await page.get_by_role("link", name="Saved", exact=True).click()
                    await expect(
                        page.get_by_text("No saved Programs yet.")
                    ).to_be_visible()
                    await page.get_by_role("link", name="Discover Programs").click()
                    await expect(page.get_by_role("searchbox")).to_be_visible()
                    await page.goto(f"{base_url}/programs")
                    if account == "new":
                        await expect(
                            page.get_by_text("No programs yet")
                        ).to_be_visible()
                        response = await page.goto(
                            f"{base_url}/programs/{browser_app['program_id']}"
                        )
                        assert response is not None and response.status == 404
                await context.close()
        finally:
            await browser.close()


async def assert_preview_actions_share_row(page, primary_action):
    save = page.get_by_role("button", name="Save Program", exact=True)
    await expect(save).to_be_visible()
    await expect(primary_action).to_be_visible()
    save_box = await save.bounding_box()
    primary_box = await primary_action.bounding_box()
    assert save_box is not None and primary_box is not None
    assert save_box["x"] + save_box["width"] < primary_box["x"]
    assert (
        abs(
            save_box["y"]
            + save_box["height"] / 2
            - primary_box["y"]
            - primary_box["height"] / 2
        )
        <= 1
    )


async def test_follow_restore_and_start_a_catalog_program_on_mobile_and_desktop(
    browser_app,
):
    base_url = browser_app["base_url"]
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
            for width, name, workout in (
                (390, "Full Body A/B", "Full Body A · Squat and Bench"),
                (1280, "Upper / Lower", "Upper · Bench and Row"),
            ):
                context = await browser.new_context(
                    viewport={"width": width, "height": 800}
                )
                page = await context.new_page()
                await page.goto(base_url)
                await page.get_by_role("link", name="Sign in with Google").click()
                await page.goto(f"{base_url}/programs")
                await expect(
                    page.get_by_role("navigation", name="Breadcrumb").get_by_text(
                        "Current", exact=True
                    )
                ).to_be_visible()
                await open_section(page, width, "Discover")
                await (
                    page.get_by_role("link")
                    .filter(has=page.get_by_role("heading", name=name, exact=True))
                    .click()
                )
                preview = page.url
                follow = page.get_by_role("button", name="Follow Program", exact=True)
                await assert_preview_actions_share_row(page, follow)
                await page.get_by_text("Workout 01", exact=True).click()
                await expect(
                    page.get_by_role("heading", name="Dumbbell Bench Press", exact=True)
                ).to_be_visible()
                await follow.click()
                personal_copy = page.url
                await expect(
                    page.get_by_role("heading", level=1, name=name)
                ).to_be_visible()
                await page.get_by_role(
                    "button", name="Stop Following", exact=True
                ).click()
                await page.goto(preview)
                await expect(
                    page.get_by_role("button", name="Start fresh", exact=True)
                ).to_be_in_viewport()
                await page.get_by_role(
                    "button", name="Restore copy 1", exact=True
                ).click()
                await expect(page).to_have_url(personal_copy)

                await page.goto(preview)
                open_copy = page.get_by_role(
                    "link", name="Already following · Open your Program"
                )
                await expect(open_copy).to_be_in_viewport()
                assert await page.evaluate(
                    "document.documentElement.scrollWidth <= window.innerWidth"
                )
                await open_copy.click()
                await expect(page).to_have_url(personal_copy)
                await page.get_by_role(
                    "button", name=f"Start {workout}", exact=True
                ).click()
                await expect(page).to_have_url(re.compile(r"/sessions/[a-f0-9-]+$"))
                await page.get_by_role(
                    "button", name="Dumbbell Bench Press", exact=True
                ).click()
                await expect(
                    page.get_by_role("link", name="Dumbbell Bench Press", exact=True)
                ).to_be_visible()
                page.once("dialog", lambda dialog: dialog.accept())
                finish = page.locator(
                    "button[form='finish-form']"
                    if width < 640
                    else "#finish-form button[type='submit']"
                )
                await finish.click()
                await expect(finish).to_have_count(0)
                await context.close()
        finally:
            await browser.close()


async def test_publish_preview_journey_on_phone_and_desktop(browser_app):
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
            for width in (390, 1280):
                context = await browser.new_context(
                    viewport={"width": width, "height": 844}
                )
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
                await page.goto(browser_app["base_url"] + "/programs/new")
                await page.get_by_label("Program Name").fill(
                    f"Community Journey {width}"
                )
                await page.get_by_role("button", name="Create Program").click()
                await page.get_by_text("Recommended rest days: 0").click()
                await page.get_by_label("Full days off").fill("0")
                await page.get_by_role("button", name="Save rest days").click()
                await page.get_by_role("link", name="Publish").click()
                await expect(
                    page.get_by_role("heading", name="Preview shared snapshot")
                ).to_be_visible()
                await expect(
                    page.get_by_text("Recommended rest days: 0", exact=True)
                ).to_be_visible()
                await page.get_by_label("Public author name").fill("Browser Author")
                frequency = page.get_by_label("Sessions per week")
                layout = page.locator(".publication-review")
                summary = await layout.locator(":scope > div").bounding_box()
                form = await layout.locator(":scope > form").bounding_box()
                if width == 390:
                    assert form["y"] >= summary["y"] + summary["height"] + 16
                else:
                    assert form["x"] >= summary["x"] + summary["width"] + 16
                assert await frequency.evaluate(
                    """input => input.offsetWidth >= 120 &&
                        parseFloat(getComputedStyle(input).borderWidth) > 0 &&
                        document.documentElement.scrollWidth <= window.innerWidth"""
                )
                await page.get_by_label("Experience").select_option("intermediate")
                await frequency.fill("3")
                confirm = page.get_by_role("button", name="Confirm publication")
                await confirm.click()
                await expect(
                    page.get_by_text("Choose at least one training goal")
                ).to_be_visible()
                await expect(frequency).to_have_value("3")
                await expect(page.get_by_label("Experience")).to_have_value(
                    "intermediate"
                )
                await page.get_by_label("Strength").check()
                await confirm.click()
                await expect(
                    page.get_by_text("By Browser Author · Revision 1").first
                ).to_be_visible()
                await context.close()
        finally:
            await browser.close()


@pytest.mark.asyncio
async def test_update_withdraw_and_republish_community_listing_on_phone_and_desktop(
    browser_app,
):
    """Exercise the author lifecycle at phone and desktop widths."""
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
            for width in (390, 1280):
                context = await browser.new_context(
                    viewport={"width": width, "height": 844}
                )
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
                await page.goto(browser_app["base_url"] + "/programs/new")
                name = f"Lifecycle Listing {width}"
                await page.get_by_label("Program Name").fill(name)
                await page.get_by_role("button", name="Create Program").click()
                program_url = page.url
                await page.get_by_role("link", name="Publish").click()
                await page.get_by_label("Public author name").fill("Lifecycle Author")
                await page.get_by_label("Strength").check()
                await page.get_by_label("Experience").select_option("beginner")
                await page.get_by_label("Sessions per week").fill("3")
                await page.get_by_role("button", name="Confirm publication").click()
                await page.goto(browser_app["base_url"] + "/programs/published")
                await expect(page.get_by_text("Revision 1").first).to_be_visible()
                listing_card = page.locator("article").filter(has_text=name)
                await expect(
                    listing_card.get_by_text("0 saves · 0 current followers")
                ).to_be_visible()
                await expect(
                    listing_card.get_by_text("Published", exact=True)
                ).to_be_visible()
                assert await listing_card.evaluate(
                    """card => {
                        const [update, preview, withdraw] = Array.from(
                            card.querySelectorAll('a, button'), el => el.getBoundingClientRect()
                        );
                        const separated = (a, b) => b.top >= a.bottom + 8 || b.left >= a.right + 8;
                        return separated(update, preview) && separated(preview, withdraw)
                            && document.documentElement.scrollWidth <= window.innerWidth;
                    }"""
                )
                listing_url = await listing_card.get_by_role(
                    "link", name="View public listing"
                ).get_attribute("href")
                await listing_card.get_by_role(
                    "link", name="View public listing"
                ).click()
                await expect(
                    page.get_by_role("heading", level=1, name=name)
                ).to_be_visible()
                published_crumb = page.get_by_role(
                    "navigation", name="Breadcrumb"
                ).get_by_role("link", name="Published", exact=True)
                open_original = page.get_by_role("link", name="Open your Program")
                await assert_preview_actions_share_row(page, open_original)
                await expect(
                    page.get_by_role("button", name="Follow Program", exact=True)
                ).to_have_count(0)
                await open_original.click()
                await expect(page).to_have_url(program_url)
                await page.goto(browser_app["base_url"] + "/programs")
                originals = page.get_by_role("heading", name=name, exact=True)
                await expect(originals).to_have_count(1)
                await page.goto(browser_app["base_url"] + "/programs/published")
                await listing_card.get_by_role("link", name="Preview update").click()
                await published_crumb.click()
                other_tab = await context.new_page()
                await other_tab.goto(page.url)
                other_card = other_tab.locator("article").filter(has_text=name)
                await listing_card.get_by_role("link", name="Preview update").click()
                await expect(
                    page.get_by_role("heading", name="Preview Program update")
                ).to_be_visible()
                await page.get_by_label("Sessions per week").fill("4")
                await page.get_by_role("button", name="Confirm update").click()
                await expect(page.get_by_text("Revision 2").first).to_be_visible()
                await other_card.get_by_role("button", name="Withdraw").click()
                await other_tab.get_by_role(
                    "link", name="Review Published programs"
                ).click()
                await expect(other_card.get_by_text("Revision 2")).to_be_visible()
                await other_card.get_by_role("link", name="Preview update").click()
                await listing_card.get_by_role("button", name="Withdraw").click()
                await expect(page.get_by_text("Withdrawn").first).to_be_visible()
                await other_tab.get_by_role("button", name="Confirm update").click()
                await other_tab.get_by_role(
                    "link", name="Review a fresh preview"
                ).click()
                await expect(
                    other_tab.get_by_role("button", name="Republish Program")
                ).to_be_visible()
                await other_tab.close()
                await expect(
                    listing_card.get_by_role("link", name="View public listing")
                ).to_have_count(0)
                await listing_card.get_by_role(
                    "link", name="Review and republish"
                ).click()
                await expect(
                    page.get_by_role("heading", name="Review before republishing")
                ).to_be_visible()
                await expect(
                    page.get_by_text("Republishing returns this Program to Discover.")
                ).to_be_visible()
                await page.get_by_role("button", name="Republish Program").click()
                await expect(page.get_by_text("Revision 3").first).to_be_visible()
                await expect(page.get_by_text("Withdrawn")).to_have_count(0)
                await expect(
                    listing_card.get_by_role("link", name="View public listing")
                ).to_have_attribute("href", listing_url)
                await context.close()
        finally:
            await browser.close()


@pytest.mark.asyncio
async def test_community_revision_withdraw_and_republish_on_phone_and_desktop(
    browser_app,
):
    engine = create_engine(browser_app["database_url"])
    with Session(engine) as db:
        viewer = User(
            google_id="community-revision-viewer",
            email="community-revision-viewer@example.test",
            email_verified=True,
            name="Revision Viewer",
        )
        db.add(viewer)
        db.commit()
        viewer_id = viewer.id
    engine.dispose()
    viewer_cookie = (
        TimestampSigner("playwright-test-secret")
        .sign(base64.b64encode(json.dumps({"user_id": viewer_id}).encode()))
        .decode()
    )
    base_url = browser_app["base_url"]

    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
            for width in (390, 1280):
                author_context = await browser.new_context(
                    viewport={"width": width, "height": 844}
                )
                await author_context.add_cookies(
                    [
                        {
                            "name": "session",
                            "value": browser_app["session_cookie"],
                            "url": base_url,
                        }
                    ]
                )
                author_page = await author_context.new_page()
                await author_page.goto(base_url + "/programs/new")
                name = f"Revision Journey {width}"
                await author_page.get_by_label("Program Name").fill(name)
                await author_page.get_by_role("button", name="Create Program").click()
                program_id = author_page.url.rstrip("/").split("/")[-1]
                await author_page.get_by_role(
                    "link", name=re.compile("Add.*Workout")
                ).first.click()
                await author_page.get_by_label("Workout Name").fill("Day One")
                await author_page.get_by_label("Notes").fill("Version one notes")
                await author_page.get_by_role("button", name="Create Workout").click()
                await author_page.goto(f"{base_url}/programs/{program_id}")
                await author_page.get_by_role("link", name="Publish").click()
                await author_page.get_by_label("Public author name").fill(
                    "Browser Author"
                )
                await author_page.get_by_label("Strength").check()
                await author_page.get_by_label("Experience").select_option("beginner")
                await author_page.get_by_label("Sessions per week").fill("3")
                await author_page.get_by_role(
                    "button", name="Confirm publication"
                ).click()
                await expect(
                    author_page.get_by_text("By Browser Author · Revision 1").first
                ).to_be_visible()

                engine = create_engine(browser_app["database_url"])
                with Session(engine) as db:
                    listing = (
                        db.query(CommunityProgram)
                        .filter_by(source_program_id=program_id)
                        .one()
                    )
                    listing_id = listing.id
                engine.dispose()

                viewer_context = await browser.new_context(
                    viewport={"width": width, "height": 844}
                )
                await viewer_context.add_cookies(
                    [
                        {
                            "name": "session",
                            "value": viewer_cookie,
                            "url": base_url,
                        }
                    ]
                )
                viewer_page = await viewer_context.new_page()
                await viewer_page.goto(
                    f"{base_url}/discover/programs/{listing_id}?source=community"
                )
                trail = viewer_page.get_by_role("navigation", name="Breadcrumb")
                await expect(
                    trail.get_by_role("link", name="Discover")
                ).to_have_attribute("href", "/discover")
                await expect(
                    trail.get_by_role("link", name="Programs")
                ).to_have_attribute("href", "/discover/programs?source=community")
                await viewer_page.get_by_role("button", name="Save Program").click()
                await viewer_page.get_by_role("button", name="Follow Program").click()
                copy_id = viewer_page.url.rstrip("/").split("/")[-1]

                preview = f"{base_url}/discover/programs/{listing_id}"
                stop = viewer_page.get_by_role(
                    "button", name="Stop Following", exact=True
                )
                await stop.click()
                await viewer_page.goto(preview)
                await viewer_page.get_by_role("button", name="Start fresh").click()
                assert viewer_page.url != f"{base_url}/programs/{copy_id}"
                await stop.click()
                await viewer_page.goto(preview)
                restores = viewer_page.get_by_role("button", name="Restore copy")
                await expect(restores).to_have_count(2)
                assert await viewer_page.evaluate(
                    "document.documentElement.scrollWidth <= window.innerWidth"
                )
                original_copy = viewer_page.get_by_role("listitem").filter(
                    has=viewer_page.locator(f'a[href="/programs/{copy_id}"]')
                )
                await original_copy.get_by_role("button", name="Restore copy").click()
                await expect(viewer_page).to_have_url(f"{base_url}/programs/{copy_id}")

                # The current plan UI has no edit control for a followed copy.
                # Seed a private workout-note edit without touching its source revision.
                engine = create_engine(browser_app["database_url"])
                with Session(engine) as db:
                    copy = db.get(Program, copy_id)
                    copy.name = "My Personalized Copy"
                    copy.workouts[0].notes = "Personal tempo"
                    db.commit()
                engine.dispose()

                # Change the source Workout note between explicit publication previews.
                engine = create_engine(browser_app["database_url"])
                with Session(engine) as db:
                    source = db.get(Program, program_id)
                    source.workouts[0].notes = "Version two notes"
                    db.commit()
                engine.dispose()
                await author_page.goto(base_url + "/programs/published")
                await (
                    author_page.locator("article")
                    .filter(has_text=name)
                    .get_by_role("link", name="Preview update")
                    .click()
                )
                await expect(
                    author_page.get_by_text("Version two notes")
                ).to_be_visible()
                await author_page.get_by_role("button", name="Confirm update").click()

                # Skip revision two and publish revision three after another source edit.
                engine = create_engine(browser_app["database_url"])
                with Session(engine) as db:
                    db.get(Program, program_id).workouts[
                        0
                    ].notes = "Version three notes"
                    db.commit()
                engine.dispose()
                await author_page.goto(base_url + "/programs/published")
                await (
                    author_page.locator("article")
                    .filter(has_text=name)
                    .get_by_role("link", name="Preview update")
                    .click()
                )
                await author_page.get_by_role("button", name="Confirm update").click()
                await viewer_page.goto(f"{base_url}/discover/programs/{listing_id}")
                await expect(
                    viewer_page.get_by_role(
                        "heading", name="Update available: revision 1 to 3"
                    )
                ).to_be_visible()
                changes = viewer_page.get_by_role("region", name="Publication changes")
                await expect(changes.get_by_role("listitem")).to_have_text(
                    [
                        "Removed: Workout 1 · Day One · Notes: Version one notes",
                        "Added: Workout 1 · Day One · Notes: Version three notes",
                    ]
                )
                await expect(viewer_page.get_by_text("Personal tempo")).to_have_count(0)
                assert await viewer_page.evaluate(
                    "document.documentElement.scrollWidth <= window.innerWidth"
                )

                await author_page.goto(base_url + "/programs/published")
                await (
                    author_page.locator("article")
                    .filter(has_text=name)
                    .get_by_role("button", name="Withdraw")
                    .click()
                )
                response = await viewer_page.goto(
                    f"{base_url}/discover/programs/{listing_id}"
                )
                assert response is not None and response.status == 404
                await viewer_page.goto(base_url + "/programs/saved")
                await expect(
                    viewer_page.get_by_role("heading", name="Unavailable")
                ).to_be_visible()
                await expect(
                    viewer_page.get_by_text("Version three notes")
                ).to_have_count(0)
                await expect(
                    viewer_page.get_by_role("button", name="Remove")
                ).to_be_visible()
                await viewer_page.goto(f"{base_url}/programs/{copy_id}")
                await expect(
                    viewer_page.get_by_role("heading", name="My Personalized Copy")
                ).to_be_visible()

                await author_page.goto(base_url + "/programs/published")
                await author_page.get_by_role(
                    "link", name="Review and republish"
                ).click()
                await author_page.get_by_role(
                    "button", name="Republish Program"
                ).click()
                await viewer_page.goto(base_url + "/programs/saved")
                await expect(viewer_page.get_by_text("Unavailable")).to_have_count(0)
                await viewer_page.goto(f"{base_url}/discover/programs/{listing_id}")
                await expect(viewer_page.get_by_text("Revision 4")).to_be_visible()
                await expect(
                    viewer_page.get_by_role("link", name="Already following")
                ).to_be_visible()
                await viewer_page.goto(f"{base_url}/programs/{copy_id}")
                await expect(
                    viewer_page.get_by_role("heading", name="My Personalized Copy")
                ).to_be_visible()

                async def choose(label):
                    await viewer_page.get_by_role(
                        "button", name=label, exact=True
                    ).click()

                await viewer_page.get_by_text("Weekly schedule", exact=True).click()
                monday = viewer_page.locator('select[name="Monday"]')
                selection = await monday.select_option(index=1)
                await choose("Save schedule")
                await choose("Complete Run")
                await choose("Run again")
                await expect(
                    viewer_page.get_by_text("Adopting clears your private schedule")
                ).to_be_visible()
                await expect(
                    viewer_page.get_by_text("Your private edits")
                ).to_be_visible()
                await expect(
                    viewer_page.get_by_text(
                        "Added: Workout 1 · Day One · Notes: Personal tempo", exact=True
                    )
                ).to_be_visible()
                await expect(
                    viewer_page.get_by_text(
                        "Added: Name: My Personalized Copy", exact=True
                    )
                ).to_be_visible()
                await expect(
                    viewer_page.get_by_text("Version three notes", exact=False).first
                ).to_be_visible()
                await viewer_page.get_by_role("link", name="Cancel").click()
                await choose("Run again")
                await expect(
                    viewer_page.get_by_text("Adopting clears your private schedule")
                ).to_be_visible()
                await choose("Keep my plan")
                await expect(monday).to_have_value(selection[0])
                await expect(
                    viewer_page.get_by_role("heading", name="My Personalized Copy")
                ).to_be_visible()
                await choose("Stop Following")
                await viewer_page.goto(f"{base_url}/programs/{copy_id}")
                await choose("Restore Program")
                await expect(
                    viewer_page.get_by_text("Published changes since revision 1")
                ).to_be_visible()
                await choose("Confirm adoption")
                await expect(monday).to_have_value("")
                await expect(viewer_page).to_have_url(f"{base_url}/programs/{copy_id}")
                await expect(
                    viewer_page.get_by_role("heading", name=name)
                ).to_be_visible()
                await viewer_page.goto(f"{base_url}/discover/programs/{listing_id}")
                await expect(
                    viewer_page.get_by_text("Update available", exact=False)
                ).to_have_count(0)
                await viewer_context.close()
                await author_context.close()
        finally:
            await browser.close()


@pytest.mark.parametrize("width", [390, 1280])
async def test_exercise_bookmark_and_filtered_return(browser_app, width):
    base = browser_app["base_url"]
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
            page = await browser.new_page(viewport={"width": width, "height": 800})
            detail = f"{base}/discover/exercises/{browser_app['exercise_id']}"
            assert (await page.goto(detail)).status == 403
            await page.goto(base)
            await page.get_by_role("link", name="Sign in with Google").click()
            await page.goto(detail)
            breadcrumb = page.get_by_role("navigation", name="Breadcrumb")
            await expect(
                breadcrumb.get_by_role("link", name="Discover")
            ).to_have_attribute("href", "/discover")
            await breadcrumb.get_by_role("link", name="Exercises").click()
            await expect(page).to_have_url(f"{base}/discover/exercises")
            catalogs = page.get_by_role("navigation", name="Discover destinations")
            await catalogs.get_by_role("link", name="Programs").click()
            await expect(page).to_have_url(f"{base}/discover/programs")
            await catalogs.get_by_role("link", name="Exercises").click()
            await expect(
                page.get_by_role("link", name="New Exercise")
            ).to_have_attribute("href", "/exercises/new")
            filtered = f"{base}/discover/exercises?search=Playwright+Bench&type=strength&limit=1"
            await page.goto(filtered)
            await page.get_by_role("link", name="New Exercise").click()
            await expect(breadcrumb).to_contain_text("Library")
            await breadcrumb.get_by_role("link", name="Exercises").click()
            await expect(page).to_have_url(
                filtered.replace("/discover/exercises?", "/exercises?")
            )
            await page.goto(filtered)
            await page.get_by_role("link", name="Playwright Bench Press").click()
            await expect(breadcrumb).to_contain_text("Discover")
            filtered_detail = detail + "?" + filtered.split("?", 1)[1]
            await expect(page).to_have_url(filtered_detail)
            await page.get_by_role("button", name="Save Exercise").click()
            await page.get_by_role("button", name="Remove from Saved").click()
            await expect(page).to_have_url(filtered_detail)
            await expect(breadcrumb).to_contain_text("Discover")
            await breadcrumb.get_by_role("link", name="Exercises").click()
            await expect(page).to_have_url(filtered)
            await expect(page.locator("#filter-type")).to_have_value("strength")
            await expect(page.locator('input[name="search"]')).to_have_value(
                "Playwright Bench"
            )
            assert await page.evaluate(
                "document.documentElement.scrollWidth <= window.innerWidth"
            )
        finally:
            await browser.close()


async def test_program_exercise_approval(browser_app):
    base = browser_app["base_url"]
    program = base + "/programs/" + browser_app["program_id"]
    workout = program + "/workouts/" + browser_app["workout_id"]
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
            context = await browser.new_context(viewport={"width": 390, "height": 844})
            await context.add_cookies(
                [
                    {
                        "name": "session",
                        "value": browser_app["session_cookie"],
                        "url": base,
                    }
                ]
            )
            page = await context.new_page()
            await page.goto(workout)
            anchor = await page.locator(
                "[data-workout-exercise-id]"
            ).first.get_attribute("data-workout-exercise-id")
            for name in ("Pool swim", "Lake swim"):
                await page.request.post(
                    base + "/exercises",
                    form={
                        "name": name,
                        "exercise_type": "cardio",
                        "activity_type": "swimming",
                        "instructions": "Gentle kick",
                    },
                )
                [private] = await (
                    await page.request.get(base + "/exercises/search?q=" + name)
                ).json()
                assert (
                    await page.request.post(
                        workout + "/exercises",
                        form={
                            "exercise_id": private["id"],
                            "duration": "00:10:00",
                            "alternative_to": anchor,
                        },
                    )
                ).ok
            await page.goto(program + "/publish")
            await page.get_by_label("Public author name").fill("Swim coach")
            await page.get_by_label("Publish Pool swim").check()
            preview = page.get_by_role("button", name="Preview all publications")
            await preview.click()
            await expect(page.get_by_label("Publish Lake swim")).to_be_focused()
            await page.get_by_label("Publish Lake swim").check()
            await preview.click()
            await expect(
                page.get_by_role("heading", name="Publish Pool swim By Swim coach")
            ).to_be_visible()
            await page.get_by_role("link", name="Cancel").click()
            assert all(
                item["private"]
                for item in await (
                    await page.request.get(base + "/exercises/search?q=swim")
                ).json()
            )
            await page.goto(program + "/publish")
            await page.get_by_role("link", name="Replace Lake swim").click()
            await expect(
                page.get_by_role("heading", name="Edit Exercise")
            ).to_be_visible()
            await page.goto(program + "/publish")
            await page.get_by_label("Public author name").fill("Swim coach")
            await page.get_by_label("Publish Pool swim").check()
            await page.get_by_label("Publish Lake swim").check()
            await preview.click()
            await page.get_by_label("Strength").check()
            await page.get_by_label("Experience").select_option("intermediate")
            await page.get_by_label("Sessions per week").fill("3")
            await page.get_by_role("button", name="Confirm publication").click()
            await (
                page.get_by_role("navigation", name="Library destinations")
                .get_by_role("link", name="Exercises")
                .click()
            )
            await page.get_by_role("link", name="Published", exact=True).click()
            for name in ("Pool swim", "Lake swim"):
                await expect(
                    page.get_by_role("listitem")
                    .filter(has_text=name)
                    .get_by_role("link", name="Manage publication")
                ).to_be_visible()
            await page.get_by_role("link", name="Manage publication").first.click()
            published = page.get_by_role("navigation", name="Breadcrumb").get_by_role(
                "link", name="Published Exercises"
            )
            await expect(published).to_be_visible()
            await page.get_by_role("link", name="View listing").click()
            await published.click()
            await expect(page).to_have_url(base + "/exercises/published")
        finally:
            await browser.close()
