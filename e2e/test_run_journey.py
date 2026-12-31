import re
from datetime import datetime

import pytest
from browser_helpers import confirm_program_action, submit_once
from playwright.async_api import expect
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.db.models import (
    OfficialProgram,
    Program,
    ProgramRun,
    User,
    Workout,
    WorkoutSession,
)

pytestmark = pytest.mark.asyncio(loop_scope="session")


@pytest.mark.parametrize("width", [390, 1280])
async def test_past_programs(browser, browser_app, width):
    url = browser_app["base_url"]
    with Session(create_engine(browser_app["database_url"])) as db:
        owner = db.scalar(select(User.id).where(User.google_id == "playwright-user"))
        sources = list(
            db.scalars(select(OfficialProgram.id).order_by(OfficialProgram.id))
        )
        a, b = sources[:2] if width == 390 else sources[2:4]
        published_name = db.get(OfficialProgram, b).name
        original, stopped, completed, legacy = [
            Program(
                user_id=owner,
                name=f"{title} {width}",
                source_listing_id=source,
                source_revision=1 if source else None,
                is_archived=title == "Legacy",
            )
            for title, source in [
                ("Original", None),
                ("Edited copy", a),
                ("Finished copy", b),
                ("Legacy", None),
            ]
        ]
        run = ProgramRun(program=stopped, started_on=datetime(2026, 1, 1))
        workout = Workout(program=stopped, name=f"Custom day {width}")
        db.add_all([original, stopped, completed, legacy, run, workout])
        db.flush()
        history = WorkoutSession(
            user_id=owner,
            workout_id=workout.id,
            program_run_id=run.id,
            started_at=run.started_on,
            finished_at=datetime(2026, 1, 1, 1),
        )
        db.add(history)
        db.flush()
        paths = [
            f"{url}/programs/{plan.id}"
            for plan in [original, stopped, completed, legacy]
        ]
        prior_run_id = run.id
        session_url = f"{url}/sessions/{history.id}"
        db.commit()

    page = await browser.new_page(viewport={"width": width, "height": 820})
    await page.context.add_cookies(
        [
            {
                "name": "session",
                "value": browser_app["session_cookie"],
                "url": url,
            }
        ]
    )
    for path, action, explainer in zip(
        paths,
        ["Archive program", "Stop following", "Complete run"],
        ["Archiving stops training", "Your copy moves to Archived", "This ends Run 1"],
    ):
        await page.goto(path)
        if action == "Complete run":
            await page.get_by_role("button", name="Run 1", exact=True).click()
        trigger = page.get_by_role("button", name=action, exact=True)
        await trigger.click()
        confirm = page.get_by_role("dialog").filter(has_text=explainer)
        await expect(confirm).to_be_visible()
        await expect(confirm).to_contain_text("history")
        await confirm.get_by_role("button", name="Cancel").click()
        await expect(confirm).to_be_hidden()
        await expect(trigger).to_be_focused()
        await trigger.click()
        await confirm.get_by_role("button", name=action, exact=True).click()
    await page.get_by_role("link", name="Done", exact=True).click()
    await page.get_by_role("link", name="Programs", exact=True).click()
    await page.get_by_role("link", name="Archived", exact=True).click()
    for index, outcome in enumerate(
        ["Stopped early", "Stopped early", "Completed", "Archived"]
    ):
        card = page.locator(f'a[href="{paths[index].removeprefix(url)}"]')
        await expect(card).to_contain_text(outcome)
        heading = "Programs I created" if index in (0, 3) else "Catalog copies"
        await expect(
            card.locator(
                "xpath=preceding::h2[normalize-space(.)='Programs I created' or normalize-space(.)='Catalog copies'][1]"
            )
        ).to_have_text(heading)
    await page.goto(paths[1])
    await page.get_by_role("button", name="Restore Program").click()
    await expect(page.get_by_text("Published changes since revision 1")).to_be_visible()
    await submit_once(page, "Keep my plan")
    await page.get_by_role("button", name="Run 2", exact=True).click()
    runs = page.get_by_role("dialog", name="Program runs")
    await expect(runs.get_by_role("button", name="Stop following")).to_be_visible()
    await expect(runs.get_by_role("link").first).to_contain_text("Run 2 · Current")
    previous = runs.get_by_role("link", name="Run 1 · Stopped")
    await expect(previous).to_contain_text("1 Jan 2026 · 0 sessions")
    await previous.click()
    await page.wait_for_load_state()
    scope = page.get_by_role("combobox", name="Program run", exact=True)
    await expect(scope).to_have_value(prior_run_id)
    await scope.press("Home")
    await expect(page).not_to_have_url(re.compile("run_id="))
    await expect(page.locator("select[name=run_id] option:checked")).to_have_text(
        "All runs"
    )
    toggle = page.get_by_role("button", name="Filter", exact=True)
    if width == 390:
        await expect(toggle).to_be_focused()
        await toggle.click()
    await scope.press("ArrowDown")
    await expect(page).to_have_url(re.compile("run_id="))
    await expect(scope).to_be_focused()
    await page.goto(f"{url}/programs")
    await expect(page.get_by_text(f"Edited copy {width}", exact=True)).to_be_visible()
    await page.goto(session_url)
    await expect(
        page.get_by_text(f"Custom day {width}", exact=True).first
    ).to_be_visible()
    await page.goto(paths[2])
    message = page.get_by_text("Run again keeps your edits")
    bounds = await message.bounding_box()
    for label in ("Find another Program", "Done"):
        action = page.get_by_role("link", name=label, exact=True)
        button = await action.bounding_box()
        assert button["y"] >= bounds["y"] + bounds["height"] + 12
    await page.get_by_role("link", name="Find another Program").click()
    await expect(page).to_have_url(f"{url}/discover/programs")
    await page.goto(paths[2])
    await page.get_by_role("button", name="Run again").click()
    await expect(page.get_by_text("Adopting replaces your entire plan")).to_be_visible()
    await submit_once(page, "Confirm adoption")
    await expect(
        page.get_by_role("heading", name=published_name, exact=True)
    ).to_be_visible()
    await page.get_by_role("button", name="Run 2", exact=True).click()
    await expect(runs.get_by_role("link", name="Run 1 · Completed")).to_be_visible()
    await expect(runs.get_by_role("button", name="Complete run")).to_be_visible()


async def test_restore_one_recommendation(browser, browser_app):
    url = browser_app["base_url"]
    engine = create_engine(browser_app["database_url"])
    with Session(engine) as db:
        db.add(
            OfficialProgram(
                id="optional-practice",
                name="Optional practice",
                description="Recovery",
                progression="",
                workouts=[
                    {
                        "name": "Practice",
                        "role": "supplementary",
                        "exercises": [],
                        "publication_key": key,
                        "recommendation": {
                            "mode": "days",
                            "every": 3,
                            "placement": "before",
                        },
                    }
                    for key in ("first", "second")
                ],
            )
        )
        db.commit()

    try:
        page = await browser.new_page(viewport={"width": 390, "height": 820})
        await page.context.add_cookies(
            [
                {
                    "name": "session",
                    "value": browser_app["session_cookie"],
                    "url": url,
                }
            ]
        )
        await page.goto(url + "/discover/programs/optional-practice")
        await expect(
            page.get_by_text("Every 3 days · Before Regular Workout")
        ).to_have_count(2)
        await page.get_by_role("button", name="Follow Program").click()
        copy = page.url
        links = page.locator('a[href*="/workouts/"]').filter(has_text="Practice")
        await expect(links).to_have_count(2)
        for i in range(2):
            path = await links.nth(i).get_attribute("href")
            response = await page.request.post(
                url + path + "/reminder",
                form={"mode": "weeks", "every": i + 2, "first": f"2033-01-1{i}"},
            )
            assert response.ok
        with Session(engine) as db:
            publication = db.get(OfficialProgram, "optional-practice")
            publication.revision = 2
            publication.workouts = [
                publication.workouts[0],
                {
                    **publication.workouts[1],
                    "recommendation": {"mode": "days", "every": 5},
                },
            ]
            db.commit()
        await confirm_program_action(page, "Stop following")
        await page.goto(copy)
        await page.get_by_role("button", name="Restore Program").click()
        first = page.get_by_label("Workout 1 · Practice · Restore Every 3 days")
        second = page.get_by_label("Workout 2 · Practice · Restore Every 5 days")
        await expect(first).not_to_be_checked()
        await expect(second).not_to_be_checked()
        await second.check()
        await submit_once(page, "Confirm adoption")
        await expect(page).to_have_url(copy)
        for i, (mode, interval, first_date) in enumerate(
            [("weeks", "2", "2033-01-10"), ("days", "5", "")]
        ):
            await links.nth(i).click()
            await page.get_by_text("My schedule", exact=True).click()
            await expect(page.get_by_label("Reminder cadence")).to_have_value(mode)
            await expect(page.get_by_label("Interval size")).to_have_value(interval)
            await expect(page.get_by_label("First due date")).to_have_value(first_date)
            await page.goto(copy)
    finally:
        engine.dispose()


@pytest.mark.parametrize("width", [320, 1280])
async def test_placement_return_and_week(browser, browser_app, width):
    url = browser_app["base_url"]
    page = await browser.new_page(viewport={"width": width, "height": 568})
    await page.context.add_cookies(
        [{"name": "session", "value": browser_app["session_cookie"], "url": url}]
    )
    library = f"{url}/programs/mine?search=Browser"
    await page.goto(library)
    await page.get_by_role("link", name="Browser Test Program").click()
    await page.locator("main").get_by_role("link", name="Browser Test Workout").click()
    trail = page.get_by_role("navigation", name="Breadcrumb")
    await trail.get_by_role("link", name="Browser Test Program").click()
    await trail.get_by_role("link", name="Programs", exact=True).click()
    await expect(page).to_have_url(f"{library}#item-{browser_app['program_id']}")
    await page.get_by_role("link", name="Browser Test Program").click()
    week = page.get_by_role("group", name="Training days")
    monday = week.get_by_role("button", name="Monday")
    await monday.click()
    field = page.get_by_role("combobox", name="Monday", exact=True)
    await expect(field).to_be_focused()
    await field.select_option(label="Browser Test Workout")
    await page.get_by_role("button", name="Save schedule").click()
    await expect(page).to_have_url(f"{url}/programs/{browser_app['program_id']}")
    await page.reload()
    await expect(monday).to_contain_text("Browser Test Workout")
    await expect(week.get_by_role("button", name="Tuesday")).to_contain_text("Flexible")
    assert await page.evaluate(
        "document.documentElement.scrollWidth <= window.innerWidth"
    )
    await page.close()
