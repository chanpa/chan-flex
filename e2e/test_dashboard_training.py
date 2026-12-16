import pytest
from playwright.async_api import async_playwright, expect
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db.models import Program, Workout, WorkoutExercise


def seed_program(db, owner_id, exercise_id, name, sequence):
    program = Program(user_id=owner_id, name=name)
    db.add(program)
    db.flush()
    for day, label in enumerate(sequence, start=1):
        workout = Workout(program_id=program.id, name=label, day_number=day)
        db.add(workout)
        db.flush()
        db.add(
            WorkoutExercise(workout_id=workout.id, exercise_id=exercise_id, position=1)
        )
    db.commit()
    return program.id


@pytest.mark.asyncio
@pytest.mark.parametrize("width", [390, 1280], ids=["mobile", "desktop"])
async def test_dashboard_trains_across_two_programs(browser_app, width):
    name = f"Rotation {width}"
    other_name = f"Second Program {width}"
    engine = create_engine(browser_app["database_url"])
    with Session(engine) as db:
        owner_id = db.get(Program, browser_app["program_id"]).user_id
        program_id = seed_program(
            db,
            owner_id,
            browser_app["exercise_id"],
            name,
            ("Day A", "Day B", "Day C", "Day D"),
        )
        other_program_id = seed_program(
            db, owner_id, browser_app["exercise_id"], other_name, ("Other A", "Other B")
        )
    engine.dispose()

    base_url = browser_app["base_url"]
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
            context = await browser.new_context(
                viewport={"width": width, "height": 900}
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
            programs = page.get_by_role("region", name="Followed Programs")
            main = programs.get_by_role("article", name=name)
            other = programs.get_by_role("article", name=other_name)
            active = page.get_by_role("region", name="Active Session")

            async def dashboard():
                await page.goto(base_url)
                await expect(programs).to_be_visible()

            async def finish():
                page.once("dialog", lambda dialog: dialog.accept())
                await (
                    page.locator("#finish-form")
                    .get_by_role("button", name="Finish Workout")
                    .click()
                )
                await dashboard()

            await dashboard()
            if await active.count():
                await active.get_by_role("link", name="Resume").click()
                page.once("dialog", lambda dialog: dialog.accept())
                await page.get_by_role("button", name="Abandon").click()
                await expect(page).to_have_url(f"{base_url}/sessions")
                await dashboard()

            await expect(
                main.get_by_role("button", name="Start next workout: Day A")
            ).to_be_visible()
            await expect(
                other.get_by_role("button", name="Start next workout: Other A")
            ).to_be_visible()
            await expect(
                programs.get_by_role("link", name="Discover")
            ).to_have_attribute("href", "/programs/discover")
            assert await programs.evaluate(
                "(section) => section.getBoundingClientRect().right <= window.innerWidth && section.scrollWidth <= section.clientWidth"
            )

            await expect(
                main.get_by_role("listitem").filter(
                    has=page.get_by_role("link", name="Day C")
                )
            ).to_contain_text("3")
            await main.get_by_role("button", name="Start Day C").click()
            await expect(page.get_by_role("heading", name="Day C")).to_be_visible()
            session_url = page.url
            await dashboard()
            await expect(active).to_contain_text("Day C")
            assert (await active.bounding_box())["y"] < (await programs.bounding_box())[
                "y"
            ]
            await expect(programs.get_by_role("article").first).to_have_accessible_name(
                name
            )
            await main.get_by_role("button", name="Start Day C").click()
            await expect(page).to_have_url(session_url)
            await dashboard()
            await other.get_by_role("button", name="Start Other B").click()
            await expect(
                page.get_by_role("heading", name="Resume an Active Session")
            ).to_be_visible()
            await page.get_by_role("link", name="Resume Day C").click()
            await expect(page).to_have_url(session_url)

            await finish()
            await expect(
                main.get_by_role("button", name="Start next workout: Day D")
            ).to_be_visible()
            await main.get_by_role("button", name="Start next workout: Day D").click()
            await expect(page.get_by_role("heading", name="Day D")).to_be_visible()
            await finish()
            await expect(
                main.get_by_role("button", name="Start next workout: Day A")
            ).to_be_visible()

            await other.get_by_role("button", name="Start Other B").click()
            await expect(page.get_by_role("heading", name="Other B")).to_be_visible()
            page.once("dialog", lambda dialog: dialog.accept())
            await page.get_by_role("button", name="Abandon").click()
            await expect(page).to_have_url(f"{base_url}/sessions")
            await dashboard()
            await expect(active).to_have_count(0)
            await expect(
                other.get_by_role("button", name="Start next workout: Other A")
            ).to_be_visible()
            await expect(programs.get_by_role("article").first).to_have_accessible_name(
                name
            )

            await other.get_by_role("link", name=other_name).click()
            await page.get_by_role(
                "link",
                name="+ Workout" if width == 390 else "+ Add Workout",
                exact=True,
            ).click()
            await page.get_by_label("Workout Name").fill("Extra Day")
            await page.get_by_role("button", name="Create Workout").click()
            await expect(page.get_by_role("heading", name="Extra Day")).to_be_visible()
            await dashboard()
            await expect(programs.get_by_role("article").first).to_have_accessible_name(
                name
            )
            await expect(
                other.get_by_role("button", name="Start Extra Day")
            ).to_have_count(0)
            await other.get_by_role(
                "button", name="Start next workout: Other A"
            ).click()
            await expect(page.get_by_role("heading", name="Other A")).to_be_visible()
            await finish()
            await expect(programs.get_by_role("article").first).to_have_accessible_name(
                other_name
            )
            await expect(
                other.get_by_role("button", name="Start next workout: Other B")
            ).to_be_visible()
            await expect(
                main.get_by_role("button", name="Start next workout: Day A")
            ).to_be_visible()

            for completed_program in (program_id, other_program_id):
                response = await context.request.post(
                    f"{base_url}/programs/{completed_program}/archive", max_redirects=0
                )
                assert response.status == 303
        finally:
            await browser.close()
