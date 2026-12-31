import asyncio
import re
from datetime import timedelta

import pytest
from browser_helpers import (
    confirm_finish,
    discard_workout,
    signed_in_page,
    start_workout,
)
from playwright.async_api import expect
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db.models import Program, Workout, WorkoutExercise
from app.services.timezones import local_today

pytestmark = pytest.mark.asyncio(loop_scope="session")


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
    await confirm_finish(page)
    await expect(page.get_by_role("region", name="Session totals")).to_be_visible()


@pytest.mark.parametrize("width", [390, 1280], ids=["mobile", "desktop"])
async def test_dashboard_trains_across_two_programs(browser, browser_app, width):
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
    page = await signed_in_page(browser, browser_app, width, height=900)
    programs = page.get_by_role("region", name="Followed Programs")
    main = programs.get_by_role("article", name=name)
    other = programs.get_by_role("article", name=other_name)
    active = page.get_by_role("region", name="Active Session")

    async def dashboard():
        await page.goto(base_url)
        await expect(programs).to_be_visible()

    async def other_workouts(card):
        options = card.locator(
            ".feature-controls > summary, .other-training:not([open]) > summary"
        )
        await options.first.click()

    async def finish():
        await finish_workout(page)
        await dashboard()

    await dashboard()
    if await active.count():
        await active.get_by_role("link", name="Resume").click()
        await discard_workout(page)
        await expect(page).to_have_url(f"{base_url}/sessions")
        await dashboard()
    await expect(
        main.get_by_role("button", name="Start next workout: Day A")
    ).to_be_visible()
    await expect(
        other.get_by_role("button", name="Start next workout: Other A")
    ).to_be_visible()
    await expect(programs.get_by_role("link", name="Discover")).to_have_attribute(
        "href", "/discover/programs"
    )
    assert await programs.evaluate(
        "(section) => section.getBoundingClientRect().right <= window.innerWidth && section.scrollWidth <= section.clientWidth"
    )
    start = programs.locator(".training-lead button.btn-primary").first
    await expect(start).to_be_visible()
    for size in (430, 431, width):
        await page.set_viewport_size({"width": size, "height": 900})
        assert await start.locator("svg").is_visible() == (size > 430)
    await other_workouts(main)
    await expect(
        main.get_by_role("listitem").filter(has=page.get_by_role("link", name="Day C"))
    ).to_contain_text("3")
    await main.get_by_role("link", name=name).first.click()
    schedule = page.get_by_role("button", name=re.compile("Assign days|Edit week"))
    await expect(schedule).to_be_visible()
    await expect(schedule.locator("svg[aria-hidden=true]")).to_be_visible()
    await expect(
        page.get_by_role("link", name=re.compile("Day A")).get_by_text(
            "Next", exact=True
        )
    ).to_be_visible()
    await schedule.click()
    weekly_schedule = page.get_by_role("dialog", name="Assign training days")
    days = weekly_schedule.get_by_role("combobox")
    await expect(days).to_have_count(7)
    for day in await days.all():
        await day.select_option(label="Day A")
    await page.get_by_role("button", name="Save schedule").click()
    await expect(schedule).to_be_visible()
    await dashboard()
    day_a = main.get_by_role("listitem").filter(has_text="Day A")
    await expect(day_a).to_contain_text(
        re.compile("Scheduled today|Today & next|Today’s workout")
    )
    await expect(
        day_a.get_by_role("button", name="Start next workout: Day A")
    ).to_be_visible()
    await expect(day_a.get_by_role("button")).to_have_count(1)
    await page.goto(base_url + "/programs")
    await expect(day_a.get_by_role("button")).to_have_count(1)
    await expect(main.get_by_label("Monday, Day A", exact=True)).to_be_visible()
    await main.get_by_role("link", name="Schedule", exact=True).click()
    await expect(
        page.get_by_role("combobox", name="Monday", exact=True)
    ).to_be_visible()
    await dashboard()
    await other_workouts(main)
    await start_workout(main.get_by_role("button", name="Start Day C"))
    await expect(page.get_by_role("heading", name="Day C")).to_be_visible()
    session_url = page.url
    await dashboard()
    await expect(active).to_contain_text("Day C")
    assert (await active.bounding_box())["y"] < (
        await programs.get_by_role("article").first.bounding_box()
    )["y"]
    await expect(programs.get_by_role("article").first).to_have_accessible_name(name)
    await other_workouts(main)
    await main.get_by_role("link", name="Resume session", exact=True).click()
    await expect(page).to_have_url(session_url)
    await dashboard()
    await other_workouts(other)
    await other.get_by_role("button", name="Start Other B").click()
    await expect(
        page.get_by_role("heading", name="Workout in progress")
    ).to_be_visible()
    conflict = page.get_by_role("dialog", name="Workout in progress")
    await expect(conflict).to_be_visible()
    await expect(page).to_have_url(base_url + "/")
    await page.keyboard.press("Escape")
    await expect(conflict).to_have_count(0)
    await expect(other.get_by_role("button", name="Start Other B")).to_be_focused()
    await other.get_by_role("button", name="Start Other B").click()
    await conflict.get_by_role("link", name="Resume Day C").click()
    await expect(page).to_have_url(session_url)
    await finish()
    await expect(
        main.get_by_role("button", name="Start next workout: Day D")
    ).to_be_visible()
    await expect(day_a).to_contain_text(
        re.compile("Scheduled today|Today & next|Today’s workout")
    )
    await main.get_by_role("link", name=name).first.click()
    await expect(
        page.get_by_role("link", name=re.compile("Day D")).get_by_text(
            "Next", exact=True
        )
    ).to_be_visible()
    await schedule.click()
    await expect(page.get_by_label("Monday")).to_have_value(
        await days.nth(3).input_value()
    )
    await page.get_by_role("button", name="Clear schedule").click()
    await expect(schedule).to_be_visible()
    await dashboard()
    await expect(main).not_to_contain_text(
        re.compile("Scheduled today|Today & next|Today’s workout")
    )
    await start_workout(main.get_by_role("button", name="Start next workout: Day D"))
    await expect(page.get_by_role("heading", name="Day D")).to_be_visible()
    await finish()
    await expect(
        main.get_by_role("button", name="Start next workout: Day A")
    ).to_be_visible()
    await other_workouts(other)
    await start_workout(other.get_by_role("button", name="Start Other B"))
    await expect(page.get_by_role("heading", name="Other B")).to_be_visible()
    await discard_workout(page)
    await expect(page).to_have_url(f"{base_url}/sessions")
    await dashboard()
    await expect(active).to_have_count(0)
    await expect(
        other.get_by_role("button", name="Start next workout: Other A")
    ).to_be_visible()
    await expect(programs.get_by_role("article").first).to_have_accessible_name(name)
    await other.get_by_role("link", name=other_name).click()
    await expect(
        page.locator("main > :first-child > .breadcrumbs:first-child")
    ).to_be_visible()
    progression = page.locator("details").get_by_text(
        "Add weight after reaching the target reps."
    )
    await expect(progression).to_be_hidden()
    await page.locator("summary").filter(has_text="Progression").click()
    await expect(progression).to_be_visible()
    sections = [
        page.get_by_role("button", name="Run 1", exact=True),
        page.get_by_text("Alternate upper and lower body training."),
        progression,
        page.get_by_text("Weekly schedule", exact=True),
        page.get_by_text("No rest delay"),
    ]
    positions = [(await section.bounding_box())["y"] for section in sections]
    assert positions == sorted(positions)
    settings = page.get_by_role("region", name="Program settings")
    await expect(settings.locator(".plan-preferences button")).to_have_text(
        [
            "RecoveryNo rest delay",
            "EquipmentAny setup",
            "ProgressionNotes & targets",
        ]
    )
    await expect(settings.get_by_role("button", name="Assign days")).to_be_visible()
    setup = settings.get_by_label("My setup")
    await expect(setup).to_be_hidden()
    equipment = settings.get_by_role("button", name="Equipment")
    await equipment.click()
    sheet = page.get_by_role("dialog", name="Equipment setup")
    await expect(sheet).to_be_visible()
    initial = await setup.input_value()
    await setup.select_option("barbell")
    await page.mouse.click(2, 2)
    await expect(sheet).to_be_hidden()
    await expect(equipment).to_be_focused()
    await equipment.click()
    await expect(setup).to_have_value(initial)
    await setup.select_option("barbell")
    coverage = sheet.get_by_role("status").filter(
        has=page.get_by_role("progressbar", name="Positions covered", exact=True)
    )
    await expect(coverage).to_contain_text("of 2 positions covered")
    await settings.get_by_role("button", name="Save setup").click()
    await expect(settings.get_by_role("button", name="Equipment")).to_contain_text(
        "Barbell"
    )
    await expect(setup).to_be_hidden()
    await page.get_by_role(
        "link",
        name="New workout",
        exact=True,
    ).click()
    breadcrumb = page.get_by_role("navigation", name="Breadcrumb")
    await expect(breadcrumb).to_have_text(
        f"/ Library / Programs / {other_name} / New Workout"
    )
    await page.get_by_label("Workout Name").fill("Extra Day")
    await page.get_by_role("button", name="Create Workout").click()
    await expect(page.get_by_role("heading", name="Extra Day")).to_be_visible()
    await expect(breadcrumb).to_have_text(
        f"/ Library / Programs / {other_name} / Extra Day"
    )
    await breadcrumb.get_by_role("link", name="Programs", exact=True).click()
    await expect(page).to_have_url(f"{base_url}/programs/mine")
    await dashboard()
    await expect(programs.get_by_role("article").first).to_have_accessible_name(name)
    await other_workouts(other)
    await expect(other.get_by_role("button", name="Start Extra Day")).to_have_count(0)
    await start_workout(other.get_by_role("button", name="Start next workout: Other A"))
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
        await page.get_by_text("No rest delay").click()
        await page.get_by_label("Full days off").fill(str(days_off))
        await page.get_by_role("button", name="Save rest days").click()
        await schedule.click()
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
        await expect(card).to_contain_text(target.strftime("Suggested return · %A"))
        await expect(card).to_contain_text("You can start early.")

    if await main.locator(".feature-controls").count():
        await main.locator(".feature-controls > summary").click()
    header = main.locator("header")
    await expect(header.get_by_role("link", name=name)).to_be_visible()
    await expect(header).to_contain_text("Week 1")
    await expect(header.get_by_role("button", name="Pause")).to_be_visible()
    await expect_rest(main, 2)
    await expect_rest(other, 1)
    await expect(day_a).to_contain_text(
        re.compile("Scheduled today|Today & next|Today’s workout")
    )
    await expect(day_a.get_by_role("button")).to_have_count(1)
    await expect(
        other.get_by_role("listitem").filter(has_text="Other A")
    ).to_contain_text(re.compile("Scheduled today|Today & next|Today’s workout"))
    await start_workout(day_a.get_by_role("button"))
    await expect(page.get_by_role("heading", name="Day A")).to_be_visible()
    await dashboard()
    await expect(active).to_contain_text("Day A")
    assert (await active.bounding_box())["y"] < (
        await programs.get_by_role("article").first.bounding_box()
    )["y"]
    shortcut = (
        other.get_by_role("listitem")
        .filter(has_text="Other A")
        .get_by_role("link", name="Resume session · Day A")
    )
    await expect(shortcut).to_have_text("Resume session")
    await expect(shortcut).to_have_attribute("href", re.compile("/sessions/"))
    await shortcut.click()
    await expect(page.get_by_role("heading", name="Day A")).to_be_visible()
    await discard_workout(page)
    await expect(page).to_have_url(f"{base_url}/sessions")
    await dashboard()
    await expect_rest(main, 2)
    program_url = f"{base_url}/programs/{program_id}"
    await page.goto(program_url)
    await page.get_by_role("button", name="Pause", exact=True).click()
    await dashboard()
    await expect(main).to_contain_text("Paused")
    await expect(main).not_to_contain_text("Suggested return")
    await expect(main).not_to_contain_text(
        re.compile("Scheduled today|Today & next|Today’s workout")
    )
    await expect(main.get_by_role("button", name="Start")).to_have_count(0)
    await expect_rest(other, 1)
    await page.goto(program_url)
    await page.get_by_role("button", name="Resume", exact=True).click()
    await dashboard()
    await expect_rest(main, 2)
    for action in ("archive", "restore"):
        response = await page.request.post(f"{program_url}/{action}", max_redirects=0)
        assert response.status == 303
    await dashboard()
    await expect(main).not_to_contain_text("Suggested return")
    await expect(
        day_a.get_by_role("button", name="Start next workout: Day A")
    ).to_be_visible()
    await expect_rest(other, 1)
    for completed_program in (program_id, other_program_id):
        response = await page.request.post(
            f"{base_url}/programs/{completed_program}/archive", max_redirects=0
        )
        assert response.status == 303


@pytest.mark.parametrize("width", [390, 1280])
async def test_pause_resume_current_programs(browser, browser_app, width):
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
    page = await signed_in_page(browser, browser_app, width, height=850)
    await page.goto(base)
    active = page.get_by_role("region", name="Active Session")
    if await active.count():
        await active.get_by_role("link", name="Resume").click()
        await discard_workout(page)
        await expect(page).to_have_url(f"{base}/sessions")
    await page.goto(base + "/discover/programs")
    await (
        page.get_by_role("link")
        .filter(has=page.get_by_role("heading", name=catalog, exact=True))
        .click()
    )
    await expect(page.get_by_role("dialog")).to_be_visible()
    preview = page.url
    await page.get_by_role("button", name="Follow Program", exact=True).click()
    await expect(page.get_by_role("button", name="Stop following")).to_be_visible()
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
            totals = current.locator(".training-totals")
            await expect(totals).to_have_text("10 weeks 2 workouts 2 exercises")
            assert await totals.evaluate(
                "el => new Set([...el.children].map(c => c.offsetTop)).size === 1 && el.scrollWidth <= el.clientWidth"
            )
        else:
            guidance = (
                "Beginner 2–3× / week" if width == 390 else "Intermediate 4× / week"
            )
            await expect(current.locator(".training-totals")).to_contain_text(guidance)
        start = suggestion
        await expect(start.locator("..")).to_have_attribute("action", expected_start)
        ready_color = await current.locator(".ready-run").evaluate(
            "el => getComputedStyle(el).color"
        )
        await start_workout(start)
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
                                const lines = [...card.querySelectorAll("h2, .training-totals")]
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
            await page.goto(base + "/programs/mine")
            tile = page.locator(".tile-link").filter(has_text=catalog)
            await expect(tile).to_contain_text(guidance)
            goals = (
                "Strength · General fitness"
                if width == 390
                else "Strength · Muscle growth"
            )
            await expect(tile).to_contain_text(goals)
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


@pytest.mark.parametrize("path", ["/", "/programs"])
async def test_retry_training_start(browser, browser_app, path):
    base = browser_app["base_url"]
    page = await signed_in_page(browser, browser_app, 390)
    assert (
        await page.request.post(
            f"{base}/sessions/{browser_app['active_session_id']}/abandon"
        )
    ).ok
    await page.goto(base + path)
    start = page.get_by_role("button", name="Start next workout: Browser Test Workout")
    release = asyncio.Event()

    async def fail_start(route):
        await release.wait()
        await route.fulfill(status=503, json={"detail": "Please try again"})

    await page.route("**/workouts/*/start", fail_start, times=1)
    try:
        await start.press("Enter")
        await expect(start).to_be_disabled()
        await expect(start).to_have_attribute("aria-busy", "true")
        await expect(
            page.get_by_role("status").filter(has_text="Saving…")
        ).to_have_count(1)
    finally:
        release.set()
    await expect(page.get_by_role("dialog")).to_contain_text("Please try again")
    await page.keyboard.press("Escape")
    await expect(start).to_be_enabled()
    await expect(start).to_be_focused()
    await expect(start).to_have_attribute("aria-busy", "false")
    await expect(page.get_by_text("Saving…")).to_have_count(0)
    await start_workout(start)
    await expect(
        page.get_by_role("heading", name="Browser Test Workout")
    ).to_be_visible()


@pytest.mark.parametrize("path", ["/", "/programs"])
async def test_create_stays_open_when_training_script_arrives(
    browser, browser_app, path
):
    page = await signed_in_page(browser, browser_app, 1280)
    pending = asyncio.Queue()
    await page.route("**/static/training.js?*", pending.put_nowait)
    await page.goto(browser_app["base_url"] + path, wait_until="commit")
    script = await asyncio.wait_for(pending.get(), timeout=10)
    create = page.locator("summary").filter(has_text="Create")
    try:
        await create.click()
        await expect(page.get_by_role("link", name="New Program")).to_be_visible()
    finally:
        await script.continue_()
    dialog = page.get_by_role("dialog", name="Create")
    await expect(dialog).to_be_in_viewport(ratio=1)
    await expect(dialog.get_by_role("link", name="New Program")).to_be_visible()
    await page.keyboard.press("Escape")
    await expect(create).to_be_focused()
