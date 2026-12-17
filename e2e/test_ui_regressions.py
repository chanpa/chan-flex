import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from PIL import Image, ImageChops
from playwright.async_api import async_playwright, expect
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db.models import (
    Program,
    ProgramRun,
    SessionSet,
    Workout,
    WorkoutExercise,
    WorkoutSession,
)

ROOT = Path(__file__).resolve().parents[1]
BASELINES = Path(__file__).with_name("screenshots")


@pytest.fixture(scope="module")
def visual_history(browser_app):
    """Use a fixed historical range, independent of the rolling dashboard seed."""
    engine = create_engine(browser_app["database_url"])
    with Session(engine) as db:
        active = db.get(Program, browser_app["program_id"])
        active.name = "Low volume upper and lower body training"
        active.description = "Alternate upper and lower body sessions with two rest days between sessions. Keep each repetition controlled and stop before form breaks down."
        active.created_at = datetime(2024, 1, 3)
        today = datetime.now(timezone.utc).replace(tzinfo=None)
        active.user.timezone = "UTC"
        active.runs.append(ProgramRun(started_on=today))
        ready = Program(
            user_id=active.user_id,
            name="Base strength",
            duration_weeks=10,
            description="Build a solid foundation.",
            created_at=datetime(2024, 1, 2),
        )
        paused = Program(
            user_id=active.user_id, name="Recovery", created_at=datetime(2024, 1, 1)
        )
        paused.runs.append(ProgramRun(started_on=today, paused_on=today.date()))
        db.add_all([ready, paused])
        for plan in (ready, paused):
            workout = Workout(program=plan, name="Full body", day_number=1)
            db.add(workout)
            db.flush()
            db.add(
                WorkoutExercise(
                    workout_id=workout.id,
                    exercise_id=browser_app["exercise_id"],
                    position=1,
                    sets=2,
                    reps=8,
                )
            )
        first = db.get(Workout, browser_app["workout_id"]).exercises[0]
        for offset, weight in enumerate((20, 25, 30, 35, 40, 25)):
            end = datetime(2024, 11, 28, 12) + timedelta(days=offset)
            session = WorkoutSession(
                user_id=active.user_id,
                workout_id=first.workout_id,
                started_at=end - timedelta(hours=1),
                finished_at=end,
            )
            db.add(session)
            db.flush()
            db.add(
                SessionSet(
                    session_id=session.id,
                    workout_exercise_id=first.id,
                    set_number=1,
                    weight_kg=weight,
                    reps_completed=8,
                    completed=True,
                    completed_at=end - timedelta(minutes=1),
                )
            )
        db.commit()
    engine.dispose()
    return browser_app


@pytest.fixture
async def ui_page(visual_history):
    base = visual_history["base_url"]
    fonts = ROOT / "node_modules/@fontsource/barlow/files"
    css = "".join(
        f"@font-face {{font-family:Barlow;font-weight:{w};src:url('{base}/static/barlow-latin-{w}-normal.woff2')}}"
        for w in range(400, 900, 100)
    )

    async def local_assets(route):
        url = route.request.url
        if url.startswith("https://fonts.googleapis.com/"):
            await route.fulfill(
                content_type="text/css",
                body=css,
            )
        elif url.startswith(base + "/static/barlow-"):
            await route.fulfill(path=fonts / url.split("/")[-1])
        elif url.startswith(base):
            await route.continue_()
        else:
            await route.abort()

    async with async_playwright() as playwright:
        # Match the screenshot baselines regardless of host font hinting defaults.
        browser = await playwright.chromium.launch(args=["--font-render-hinting=full"])
        try:
            page = await browser.new_page(
                base_url=base, has_touch=True, viewport={"width": 390, "height": 844}
            )
            await page.route("**/*", local_assets)
            await page.context.add_cookies(
                [
                    {
                        "name": "session",
                        "value": visual_history["session_cookie"],
                        "url": base,
                    }
                ]
            )
            yield page
        finally:
            await browser.close()


async def compare_image(locator, path):
    await locator.page.evaluate("document.fonts.ready")
    await locator.screenshot(path=path, animations="disabled")
    baseline = BASELINES / path.name
    if os.getenv("UPDATE_UI_SCREENSHOTS") == "1":
        BASELINES.mkdir(exist_ok=True)
        baseline.write_bytes(path.read_bytes())
        return
    actual = Image.open(path).convert("RGB")
    expected = Image.open(baseline).convert("RGB")
    assert actual.size == expected.size, path
    diff = ImageChops.difference(actual, expected)
    # Allow small antialiasing differences across Linux Chromium builds.
    red, green, blue = diff.split()
    strongest = ImageChops.lighter(red, ImageChops.lighter(green, blue))
    changed = sum(strongest.histogram()[32:])
    if changed > actual.width * actual.height * 0.001:
        diff.save(path.with_suffix(".diff.png"))
        pytest.fail(f"{changed} changed pixels. Compare {baseline} with {path}")


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [390, 1280])
async def test_ui_screenshots(ui_page, visual_history, theme, width, tmp_path):
    page = ui_page
    await page.set_viewport_size({"width": width, "height": 844})
    await page.add_init_script(f"localStorage.setItem('theme', '{theme}')")
    await page.goto("/programs")
    grid = page.locator(".program-grid")
    await expect(grid.locator("article")).to_have_count(3)
    for label in ("In progress", "Ready to start", "Paused"):
        await expect(grid.get_by_text(label, exact=False).first).to_be_visible()
    await compare_image(grid, tmp_path / f"programs-{width}-{theme}.png")
    await page.goto(
        f"/progress/exercises?exercise_id={visual_history['exercise_id']}&metric=weight&range=custom&start=2024-01-01&end=2024-12-03"
    )
    chart = page.locator(".exercise-chart")
    await expect(chart.locator("polygon.record-gold")).to_have_count(4)
    await chart.evaluate("el => el.parentElement.scrollLeft = el.scrollWidth")
    await compare_image(chart.locator(".."), tmp_path / f"records-{width}-{theme}.png")


async def test_phone_keeps_next_set_reachable(ui_page, visual_history):
    page = ui_page
    await page.goto(f"/sessions/{visual_history['active_session_id']}")
    cards = page.locator("[data-exercise-card]")
    first = cards.first
    await first.get_by_role("button", name="Complete set 1").tap()
    await expect(cards.last).to_have_attribute("data-completed", "")
    await expect(first).to_be_focused()
    action = first.get_by_role("button", name="Complete set 1")
    await expect(action).to_be_in_viewport(ratio=1)
    assert await action.evaluate("""el => {
        const r = el.getBoundingClientRect();
        return el.contains(document.elementFromPoint(r.x+r.width/2, r.y+r.height/2));
    }""")
