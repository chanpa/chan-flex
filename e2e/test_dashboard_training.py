from datetime import timedelta

import pytest
from playwright.async_api import async_playwright, expect
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db.models import Program, Workout, WorkoutExercise
from app.services.timezones import local_today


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


async def finish_workout(page):
    page.once("dialog", lambda dialog: dialog.accept())
    await (
        page.locator("#finish-form")
        .get_by_role("button", name="Finish Workout")
        .click()
    )
    await expect(page.get_by_role("region", name="Session totals")).to_be_visible()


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
        other_plan = db.get(Program, other_program_id)
        other_plan.description = "Alternate upper and lower body training."
        other_plan.progression = "Add weight after reaching the target reps."
        db.commit()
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
                await finish_workout(page)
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
            ).to_have_attribute("href", "/discover/programs")
            assert await programs.evaluate(
                "(section) => section.getBoundingClientRect().right <= window.innerWidth && section.scrollWidth <= section.clientWidth"
            )

            await expect(
                main.get_by_role("listitem").filter(
                    has=page.get_by_role("link", name="Day C")
                )
            ).to_contain_text("3")
            await main.get_by_role("link", name=name).click()
            schedule = page.get_by_text("Weekly schedule", exact=True)
            await expect(schedule).to_be_visible()
            await schedule.click()
            weekly_schedule = page.get_by_role("group").filter(has=schedule)
            days = weekly_schedule.get_by_role("combobox")
            await expect(days).to_have_count(7)
            for day in await days.all():
                await day.select_option(label="Day A")
            await page.get_by_role("button", name="Save schedule").click()
            await expect(schedule).to_be_visible()
            await dashboard()
            day_a = main.get_by_role("listitem").filter(has_text="Day A")
            await expect(day_a).to_contain_text("Scheduled today")
            await expect(day_a).to_contain_text("Next Workout")
            await expect(day_a.get_by_role("button")).to_have_count(1)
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
            await expect(day_a).to_contain_text("Scheduled today")
            await main.get_by_role("link", name=name).click()
            await schedule.click()
            await expect(page.get_by_label("Monday")).to_have_value(
                await days.nth(3).input_value()
            )
            await page.get_by_role("button", name="Clear schedule").click()
            await expect(schedule).to_be_visible()
            await dashboard()
            await expect(main).not_to_contain_text("Scheduled today")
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
            await expect(
                page.locator("main > :first-child > .breadcrumbs:first-child")
            ).to_be_visible()
            sections = [
                page.get_by_text("Alternate upper and lower body training."),
                page.get_by_text("Add weight after reaching the target reps."),
                page.get_by_text("Recommended rest days: 0"),
                page.get_by_text("Weekly schedule", exact=True),
                page.get_by_role("button", name="Complete Run"),
            ]
            positions = [(await section.bounding_box())["y"] for section in sections]
            assert positions == sorted(positions)
            settings = page.get_by_role("region", name="Program settings")
            await expect(settings.locator(":scope > details > summary")).to_have_text(
                [
                    "Recommended rest days: 0",
                    "Weekly schedule Flexible",
                    "Equipment setup No preference",
                ]
            )
            setup = settings.get_by_label("Private setup for this Program")
            await expect(setup).to_be_hidden()
            await settings.get_by_text("Equipment setup", exact=True).click()
            await setup.select_option("barbell")
            await settings.get_by_role("button", name="Save setup").click()
            await expect(
                settings.locator(":scope > details > summary").last
            ).to_contain_text("Barbell setup")
            await expect(setup).to_be_hidden()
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

            for card, label, days_off, assignment in (
                (main, name, 2, "Day A"),
                (other, other_name, 1, "Other A"),
            ):
                await card.get_by_role("link", name=label).click()
                await page.get_by_text("Recommended rest days: 0").click()
                await page.get_by_label("Full days off").fill(str(days_off))
                await page.get_by_role("button", name="Save rest days").click()
                await page.get_by_text("Weekly schedule", exact=True).click()
                for day in await days.all():
                    await day.select_option(label=assignment)
                await page.get_by_role("button", name="Save schedule").click()
                await expect(schedule).to_be_visible()
                await dashboard()

            async def expect_rest(card, days_off):
                target = local_today("Europe/Helsinki") + timedelta(days=days_off + 1)
                calendar = card.locator("time[datetime]")
                await expect(calendar).to_have_attribute("datetime", target.isoformat())
                await expect(calendar).to_contain_text(target.strftime("%b"))
                await expect(calendar).to_contain_text(str(target.day))
                await expect(card).to_contain_text(target.strftime("Rest until %A"))
                await expect(card).to_contain_text("You can start early.")

            header = main.locator("header")
            await expect(header.get_by_role("link", name=name)).to_be_visible()
            await expect(header).to_contain_text("In progress")
            await expect(header.get_by_role("button", name="Pause")).to_be_visible()
            await expect_rest(main, 2)
            await expect_rest(other, 1)
            await expect(day_a).to_contain_text("Scheduled today")
            await expect(day_a.get_by_role("button")).to_have_count(1)
            await expect(
                other.get_by_role("listitem").filter(has_text="Other A")
            ).to_contain_text("Scheduled today")
            await day_a.get_by_role("button").click()
            await expect(page.get_by_role("heading", name="Day A")).to_be_visible()
            await dashboard()
            await expect(active).to_contain_text("Day A")
            assert (await active.bounding_box())["y"] < (await programs.bounding_box())[
                "y"
            ]
            await other.get_by_role("button", name="Start Other A").click()
            await expect(
                page.get_by_role("heading", name="Resume an Active Session")
            ).to_be_visible()
            await page.get_by_role("link", name="Resume Day A").click()
            page.once("dialog", lambda dialog: dialog.accept())
            await page.get_by_role("button", name="Abandon").click()
            await expect(page).to_have_url(f"{base_url}/sessions")
            await dashboard()
            await expect_rest(main, 2)

            program_url = f"{base_url}/programs/{program_id}"
            await page.goto(program_url)
            await page.get_by_role("button", name="Pause", exact=True).click()
            await dashboard()
            await expect(main).to_contain_text("Paused")
            await expect(main).not_to_contain_text("Rest until")
            await expect(main).not_to_contain_text("Scheduled today")
            await expect(main.get_by_role("button", name="Start")).to_have_count(0)
            await expect_rest(other, 1)
            await page.goto(program_url)
            await page.get_by_role("button", name="Resume", exact=True).click()
            await dashboard()
            await expect_rest(main, 2)
            for action in ("archive", "restore"):
                response = await context.request.post(
                    f"{program_url}/{action}", max_redirects=0
                )
                assert response.status == 303
            await dashboard()
            await expect(main).not_to_contain_text("Rest until")
            await expect(day_a).to_contain_text("Next Workout")
            await expect_rest(other, 1)

            for completed_program in (program_id, other_program_id):
                response = await context.request.post(
                    f"{base_url}/programs/{completed_program}/archive", max_redirects=0
                )
                assert response.status == 303
        finally:
            await browser.close()


@pytest.mark.asyncio
@pytest.mark.parametrize("width", [390, 1280])
async def test_pause_resume_current_programs(browser_app, width):
    base = browser_app["base_url"]
    name = f"My routine {width}"
    catalog = "Full Body A/B" if width == 390 else "Upper / Lower"
    engine = create_engine(browser_app["database_url"])
    with Session(engine) as db:
        owner = db.get(Program, browser_app["program_id"]).user_id
        plan_id = seed_program(
            db, owner, browser_app["exercise_id"], name, ("First", "Second")
        )
        db.get(Program, plan_id).duration_weeks = 10
        db.commit()
    engine.dispose()
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
            page = await browser.new_page(viewport={"width": width, "height": 850})
            await page.context.add_cookies(
                [
                    {
                        "name": "session",
                        "value": browser_app["session_cookie"],
                        "url": base,
                    }
                ]
            )
            await page.goto(base)
            active = page.get_by_role("region", name="Active Session")
            if await active.count():
                await active.get_by_role("link", name="Resume").click()
                page.once("dialog", lambda dialog: dialog.accept())
                await page.get_by_role("button", name="Abandon").click()
                await expect(page).to_have_url(f"{base}/sessions")
            await page.goto(base + "/discover/programs")
            await (
                page.get_by_role("link")
                .filter(has=page.get_by_role("heading", name=catalog, exact=True))
                .click()
            )
            preview = page.url
            await page.get_by_role("button", name="Follow Program", exact=True).click()
            copy = page.url
            for title in (name, catalog):
                card = page.get_by_role("article", name=title, exact=True)
                suggestion = card.locator('button[aria-label^="Start next workout"]')
                await page.goto(base)
                await expect(card).to_contain_text("Ready to start")
                current = page.get_by_role("article").filter(
                    has=page.get_by_role("heading", name=title, exact=True)
                )
                expected_start = await suggestion.locator("..").get_attribute("action")
                await page.goto(base + "/programs")
                if title == name:
                    totals = current.locator("a .border-t")
                    await expect(totals).to_have_text("2 Workouts 2 Exercises 10 Weeks")
                    assert await totals.evaluate(
                        "el => new Set([...el.children].map(c => c.offsetTop)).size === 1 && el.scrollWidth <= el.clientWidth"
                    )
                start = current.get_by_role("button", name="Start", exact=False)
                await expect(start.locator("..")).to_have_attribute(
                    "action", expected_start
                )
                ready_color = await current.locator(".ready-run").evaluate(
                    "el => getComputedStyle(el).color"
                )
                await start.click()
                await finish_workout(page)
                await page.goto(base)
                next_label = await suggestion.get_attribute("aria-label")
                await page.goto(base + "/programs")
                await expect(current).to_contain_text("Week 1")
                await expect(current.locator(".run-status .tag")).not_to_have_css(
                    "color", ready_color
                )
                if width == 1280:
                    aligned = await page.locator(".program-grid article").evaluate_all(
                        """cards => {
                            const rows = new Map();
                            for (const card of cards) {
                                const y = card.getBoundingClientRect().top;
                                const lines = [...card.querySelectorAll("h2, .border-t")]
                                    .map(el => el.getBoundingClientRect().top).join(",");
                                if (rows.has(y) && rows.get(y) !== lines) return false;
                                rows.set(y, lines);
                            }
                            return rows.size < cards.length;
                        }"""
                    )
                    assert aligned
                await current.get_by_role("button", name="Pause").click()
                await expect(current).to_contain_text("Paused")
                await expect(current).to_have_css("border-top-style", "dashed")
                await expect(page.get_by_role("article").last).to_contain_text(title)
                for suffix in ("/saved", "/archived"):
                    await page.goto(base + "/programs" + suffix)
                    await expect(
                        page.get_by_role("heading", name=title, exact=True)
                    ).to_have_count(0)
                if title == catalog:
                    await page.goto(preview)
                    await expect(
                        page.locator(f'a[href="{copy.removeprefix(base)}"]')
                    ).to_be_visible()
                await page.goto(base)
                await expect(card).to_contain_text("Paused")
                await expect(card).to_have_css("border-top-style", "dashed")
                for side in ("left", "right"):
                    corner = f"border-bottom-{side}-radius"
                    await expect(card.locator("header")).to_have_css(corner, "16px")
                await expect(suggestion).to_have_count(0)
                await page.goto(base + "/programs")
                await current.get_by_role("button", name="Resume").click()
                await expect(current).to_contain_text("Week 1")
                await page.goto(base)
                await expect(suggestion).to_have_attribute("aria-label", next_label)
        finally:
            await browser.close()
