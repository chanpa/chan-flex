from datetime import datetime

import pytest
from playwright.async_api import async_playwright, expect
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


@pytest.mark.parametrize("width", [390, 1280])
async def test_past_programs(browser_app, width):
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
        session_url = f"{url}/sessions/{history.id}"
        db.commit()

    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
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
            for path, action in zip(
                paths, ["Archive Program", "Stop Following", "Complete Run"]
            ):
                await page.goto(path)
                await expect(
                    page.get_by_text("Archiving stops training", exact=False)
                ).to_be_visible()
                await page.get_by_role("button", name=action, exact=True).click()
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
            await expect(
                page.get_by_text("Published changes since revision 1")
            ).to_be_visible()
            await page.get_by_role("button", name="Keep my plan").click()
            await expect(
                page.get_by_role("button", name="Stop Following")
            ).to_be_visible()
            await page.goto(f"{url}/programs")
            await expect(
                page.get_by_text(f"Edited copy {width}", exact=True)
            ).to_be_visible()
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
            await expect(page).to_have_url(f"{url}/programs/discover")
            await page.goto(paths[2])
            await page.get_by_role("button", name="Run again").click()
            await expect(
                page.get_by_text("Adopting replaces your entire plan")
            ).to_be_visible()
            await page.get_by_role("button", name="Confirm adoption").click()
            await expect(
                page.get_by_role("heading", name=published_name, exact=True)
            ).to_be_visible()
            await expect(
                page.get_by_role("button", name="Complete Run")
            ).to_be_visible()
        finally:
            await browser.close()
