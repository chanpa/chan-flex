"""Starting from scratch removes the Active Session shared by a module's tests."""

import re

import pytest
from browser_helpers import signed_in_page, start_workout
from playwright.async_api import expect
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db.models import WorkoutSession

pytestmark = pytest.mark.asyncio(loop_scope="session")


async def test_ui_created_workout_starts_resumes_and_blocks_cross_program_start(
    browser,
    browser_app,
):
    engine = create_engine(browser_app["database_url"])
    with Session(engine) as db:
        seeded_active = db.get(WorkoutSession, browser_app["active_session_id"])
        if seeded_active is not None:
            db.delete(seeded_active)
            db.commit()
    engine.dispose()

    page = await signed_in_page(browser, browser_app)

    async def create_program_and_workout(program_name, workout_name):
        await page.goto(f"{browser_app['base_url']}/programs/new")
        await page.get_by_label("Program Name").fill(program_name)
        await page.get_by_text("Schedule & recovery", exact=True).click()
        await page.get_by_label("Progression", exact=True).fill(
            "Add two reps each week."
        )
        await page.get_by_role("button", name="Create Program").click()
        await expect(page.get_by_role("heading", name=program_name)).to_be_visible()
        await page.get_by_role("link", name="New workout").first.click()
        await page.get_by_label("Workout Name").fill(workout_name)
        await page.get_by_role("button", name="Create Workout").click()
        await page.wait_for_url(re.compile(r"/workouts/[a-f0-9-]{36}$"))
        await page.get_by_role("link", name=program_name).click()
        await page.get_by_role("link", name=workout_name).click()
        await page.get_by_placeholder("Search exercises...").fill("Playwright Bench")
        exercise = page.get_by_role("button", name="Playwright Bench Press")
        await expect(exercise).to_be_visible()
        await exercise.click()
        await page.locator('input[name="sets"]').fill("2")
        await page.locator('input[name="reps"]').fill("8")
        await page.get_by_role("button", name="Add to Workout").click()
        await expect(page.get_by_text("2 sets × 8 reps")).to_be_visible()
        return page.url

    first_workout_url = await create_program_and_workout("Resume Program", "Resume Day")
    await start_workout(page.get_by_role("button", name="Start workout"))
    await expect(page.get_by_role("heading", name="Resume Day")).to_be_visible()
    await page.get_by_role("button", name="Workout options").click()
    options = page.get_by_role("dialog", name="Workout options")
    await expect(
        options.get_by_role("heading", name="Program progression")
    ).to_be_visible()
    await expect(options.get_by_text("Add two reps each week.")).to_be_visible()
    await options.get_by_role("button", name="Exercise order").click()
    order = page.get_by_role("dialog", name="Exercise order")
    await expect(order.get_by_role("button", name="Done")).to_have_attribute(
        "aria-pressed", "true"
    )
    await expect(order.get_by_text("Applies to this session only.")).to_be_visible()
    await order.get_by_role("button", name="Done").click()
    await expect(order).to_be_hidden()
    await page.get_by_text("Progression", exact=True).click()
    await expect(
        page.locator("#session-lineup").get_by_text("Add two reps each week.")
    ).to_be_visible()
    await expect(page.locator("#elapsed-time")).to_be_visible()
    session_url = page.url
    rows = page.locator(".set-row")
    await expect(rows).to_have_count(2)
    await expect(rows.nth(0)).to_have_attribute("data-set-number", "1")
    await expect(rows.nth(1)).to_have_attribute("data-set-number", "2")
    first_row = rows.nth(0)
    await first_row.locator('input[name="weight_kg"]').fill("42.5")
    await first_row.locator('input[name="reps_completed"]').fill("8")
    await page.get_by_role("button", name="Log set 1").click()
    await expect(first_row.get_by_role("status", include_hidden=True)).to_have_text(
        "Saved."
    )
    await expect(first_row.locator('input[name="weight_kg"]')).to_be_disabled()
    await expect(page.locator("#elapsed-time")).to_have_text(
        re.compile(r"^(?!0:00$)\d+:[0-5]\d$")
    )
    await page.goto(first_workout_url)
    await start_workout(page.get_by_role("button", name="Start workout"))
    await expect(page).to_have_url(session_url)
    resumed_first_row = page.locator(".set-row").nth(0)
    await expect(resumed_first_row).to_have_attribute("data-completed", "")
    await expect(resumed_first_row.locator('input[name="weight_kg"]')).to_have_value(
        "42.5"
    )
    await expect(
        resumed_first_row.locator('input[name="reps_completed"]')
    ).to_have_value("8")
    await create_program_and_workout("Other Program", "Other Day")
    await start_workout(page.get_by_role("button", name="Start workout"))
    await expect(
        page.get_by_role("heading", name="Workout in progress")
    ).to_be_visible()
    await expect(
        page.get_by_role("dialog", name="Workout in progress").get_by_text(
            "Finish or discard Resume Day before starting another workout."
        )
    ).to_be_visible()
    await (
        page.get_by_role("dialog", name="Workout in progress")
        .get_by_role("link", name="Resume Resume Day")
        .click()
    )
    await expect(page).to_have_url(session_url)
    await expect(
        page.locator(".set-row").nth(0).locator('input[name="weight_kg"]')
    ).to_have_value("42.5")
