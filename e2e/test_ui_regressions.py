import asyncio
import os
import re
import shutil
import subprocess
from datetime import datetime, timedelta
from pathlib import Path

import pytest
import pytest_asyncio
from PIL import Image, ImageChops
from playwright.async_api import Page, expect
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

pytestmark = pytest.mark.asyncio(loop_scope="session")

BASELINES = Path(__file__).with_name("screenshots")


VISUAL_TIME = "2026-03-11T12:00:00Z"


@pytest.fixture(scope="module")
def browser_now():
    return datetime.fromisoformat(VISUAL_TIME)


@pytest.fixture
def visual_history(browser_app, browser_now):
    """Use a fixed historical range, independent of the rolling dashboard seed."""
    engine = create_engine(browser_app["database_url"])
    with Session(engine) as db:
        active = db.get(Program, browser_app["program_id"])
        active.name = "Low volume upper and lower body training"
        active.description = "Alternate upper and lower body sessions with two rest days between sessions. Keep each repetition controlled and stop before form breaks down."
        active.created_at = datetime(2024, 1, 3)
        today = browser_now.replace(tzinfo=None)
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


@pytest_asyncio.fixture(loop_scope="session")
async def ui_page(browser, visual_history):
    base = visual_history["base_url"]

    async def local_assets(route):
        if route.request.url.startswith(base):
            await route.continue_()
        else:
            await route.abort()

    page = await browser.new_page(
        base_url=base,
        timezone_id="UTC",
        has_touch=True,
        viewport={"width": 390, "height": 844},
    )
    # Match the Linux runner for the small monospace labels. The app keeps
    # the user's default monospace face outside the screenshot fixture.
    cdp = await page.context.new_cdp_session(page)
    await cdp.send(
        "Page.setFontFamilies", {"fontFamilies": {"fixed": "DejaVu Sans Mono"}}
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


async def compare_image(locator, path):
    page = locator if isinstance(locator, Page) else locator.page
    # On a form redirect the heading can appear before the cover finishes loading.
    await page.wait_for_load_state()
    await page.evaluate("document.fonts.ready")
    # A missing icon key otherwise renders an invisible path, even on a fresh baseline.
    await expect(page.locator('svg.ui-icon path[d=""]')).to_have_count(0)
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


async def test_chart_dates_after_delayed_font_load(ui_page, visual_history):
    page = ui_page
    release = asyncio.Event()

    async def delay(route):
        await release.wait()
        await route.continue_()

    await page.route("**/*.woff2*", delay)
    try:
        await page.goto(
            f"/progress/exercises?exercise_id={visual_history['exercise_id']}&metric=weight&range=custom&start=2024-01-01&end=2024-12-03",
            wait_until="domcontentloaded",
        )
        chart = page.locator(".exercise-chart")
        dates = chart.locator(".chart-date")
        await expect(dates.first).to_have_attribute("transform", re.compile("scale"))
        assert await page.evaluate("document.fonts.status") == "loading"
    finally:
        release.set()
    await page.evaluate("document.fonts.ready")
    visible = "labels => labels.filter(label => getComputedStyle(label).visibility === 'visible').map(label => label.textContent)"
    settled = await dates.evaluate_all(visible)
    assert "2 Dec" in settled
    # A resize measures the loaded font again. Returning to the original
    # width must show exactly the same dates, even on a cold first visit.
    for width in (415, 390):
        previous = await dates.first.get_attribute("transform")
        await page.set_viewport_size({"width": width, "height": 844})
        await expect(dates.first).not_to_have_attribute("transform", previous)
    assert await dates.evaluate_all(visible) == settled


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [390, 1280])
async def test_ui_screenshots(
    ui_page, visual_history, theme, width, tmp_path, browser_now, monkeypatch
):
    monkeypatch.setattr(
        "app.services.dashboard.local_today", lambda zone: browser_now.date()
    )
    page = ui_page
    await page.set_viewport_size({"width": width, "height": 844})
    await page.add_init_script(f"localStorage.setItem('theme', '{theme}')")
    await page.goto("/programs")
    grid = page.locator(".program-grid")
    await expect(grid.locator("article")).to_have_count(3)
    for label in ("Week 1", "Ready to start", "Paused"):
        await expect(grid.get_by_text(label, exact=False).first).to_be_visible()
    # Capture the entire grid without the fixed phone bar obscuring rows.
    await page.add_style_tag(content=".main-nav { visibility: hidden }")
    await compare_image(grid, tmp_path / f"programs-{width}-{theme}.png")
    await page.goto(
        f"/progress/exercises?exercise_id={visual_history['exercise_id']}&metric=weight&range=custom&start=2024-01-01&end=2024-12-03"
    )
    chart = page.locator(".exercise-chart")
    await expect(chart.locator("polygon.record-gold")).to_have_count(4)
    await chart.evaluate("el => el.parentElement.scrollLeft = el.scrollWidth")
    await compare_image(chart.locator(".."), tmp_path / f"records-{width}-{theme}.png")


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [390, 1280])
async def test_ui_screenshots_training(
    ui_page, visual_history, browser_now, theme, width, tmp_path, monkeypatch
):
    # Keep the Dashboard and rolling seed on the same UTC Wednesday.
    monkeypatch.setattr(
        "app.services.dashboard.local_today", lambda zone: browser_now.date()
    )
    monkeypatch.setattr(
        "app.services.progress.local_today", lambda zone: browser_now.date()
    )
    page = ui_page
    await page.set_viewport_size({"width": width, "height": 844})
    await page.add_init_script(f"localStorage.setItem('theme', '{theme}')")
    await page.clock.set_fixed_time(VISUAL_TIME)
    await page.goto("/")
    await expect(page.get_by_text("Wednesday, 11 March", exact=True)).to_be_visible()
    resume = page.get_by_role("link", name="Resume workout", exact=True).first
    await expect(resume.locator("svg.ui-icon")).to_be_visible()
    await compare_image(page, tmp_path / f"dashboard-{width}-{theme}.png")

    await page.goto("/progress")
    await expect(page.get_by_role("heading", name="Training calendar")).to_be_attached()
    await compare_image(page, tmp_path / f"progress-{width}-{theme}.png")

    await page.goto("/discover/programs?source=official&search=Beginner")
    await page.get_by_role("link", name=re.compile("Beginner 5×5")).press("Enter")
    dialog = page.get_by_role("dialog")
    await dialog.get_by_text("Workout 01", exact=True).click()
    await dialog.get_by_text("Show names", exact=True).first.click()
    await expect(dialog.get_by_role("definition").first).to_contain_text("Quads")
    await compare_image(page, tmp_path / f"preview-{width}-{theme}.png")

    await page.goto("/workouts/new")
    await page.get_by_label("Workout Name").fill("Evening training")
    await page.get_by_label("Cover 4").check()
    await page.keyboard.press("Tab")
    await compare_image(page, tmp_path / f"editor-{width}-{theme}.png")

    await page.goto(f"/sessions/{visual_history['active_session_id']}")
    await expect(page.get_by_role("button", name="Log set 1")).to_be_visible()
    await compare_image(page, tmp_path / f"logging-{width}-{theme}.png")


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [390, 1280])
async def test_ui_screenshots_finish(
    ui_page, visual_history, browser_now, theme, width, tmp_path, monkeypatch
):
    end = browser_now + timedelta(minutes=35, seconds=17)

    class WorkoutClock(datetime):
        @classmethod
        def now(cls, tz=None):
            return end.astimezone(tz)

    monkeypatch.setattr("app.services.session_writes.datetime", WorkoutClock)
    page = ui_page
    await page.set_viewport_size({"width": width, "height": 844})
    await page.add_init_script(f"localStorage.setItem('theme', '{theme}')")
    await page.clock.set_fixed_time(end)
    await page.goto(f"/sessions/{visual_history['active_session_id']}")
    for exercise, number, kg in (
        ("Bench Press", 1, 65),
        ("Back Squat", 1, 70),
        ("Back Squat", 2, 70),
    ):
        await expect(
            page.get_by_role("link", name=f"Playwright {exercise}", exact=True)
        ).to_be_visible()
        log = page.get_by_role("button", name=f"Log set {number}")
        await expect(log).to_be_visible()
        await page.get_by_role("spinbutton", name="Weight").fill(str(kg))
        await log.click()
    await expect(
        page.get_by_role("heading", name="All exercises logged")
    ).to_be_visible()
    await expect(page.locator("#all-logged [data-total-sets]")).to_have_text("3")
    await expect(page.locator("#logged-exercises button svg.ui-icon")).to_have_count(4)
    await expect(page.locator("#log-effort svg.ui-icon")).to_be_visible()
    await compare_image(page, tmp_path / f"review-{width}-{theme}.png")
    await page.get_by_role("button", name="Finish workout", exact=True).click()
    dialog = page.get_by_role("dialog", name="Finish workout?")
    await expect(dialog).to_contain_text("3 saved results")
    await expect(
        dialog.get_by_role("button", name="Finish workout").locator("svg.ui-icon")
    ).to_be_visible()
    await compare_image(page, tmp_path / f"finish-{width}-{theme}.png")
    await dialog.get_by_role("button", name="Finish workout").click()
    await expect(page.get_by_text("Workout complete", exact=True)).to_be_visible()
    await expect(page.get_by_role("region", name="Session totals")).to_contain_text(
        "35:17"
    )
    await compare_image(page, tmp_path / f"report-{width}-{theme}.png")


async def test_skip_navigation_with_keyboard(ui_page):
    await ui_page.goto("/progress")
    await ui_page.keyboard.press("Tab")
    skip = ui_page.get_by_role("link", name="Skip to content")
    await expect(skip).to_be_focused()
    await expect(skip).to_be_in_viewport()
    await ui_page.keyboard.press("Enter")
    await expect(ui_page.get_by_role("main")).to_be_focused()


async def test_phone_keeps_next_set_reachable(ui_page, visual_history):
    page = ui_page
    await page.goto(f"/sessions/{visual_history['active_session_id']}")
    cards = page.locator("[data-exercise-card]")
    first = cards.first
    action = page.get_by_role("button", name="Log set 1")
    await action.tap()
    await expect(cards.last).to_have_attribute("data-completed", "")
    await expect(first).to_be_focused()
    await expect(action).to_be_in_viewport(ratio=1)
    assert await action.evaluate("""el => {
        const r = el.getBoundingClientRect();
        return el.contains(document.elementFromPoint(r.x+r.width/2, r.y+r.height/2));
    }""")


@pytest.mark.parametrize("scale", [150, 200])
async def test_large_text_navigation(ui_page, scale):
    page = ui_page
    await page.goto("/progress")
    await page.add_style_tag(content=f"html {{ font-size: {scale}% !important }}")
    await page.evaluate("document.fonts.ready")
    nav = page.get_by_role("navigation", name="Main")
    for width in (320, 390, 780, 781, 1050, 1051, 1150, 1151, 1280):
        await page.set_viewport_size({"width": width, "height": 568})
        assert await page.evaluate(
            "document.documentElement.scrollWidth <= innerWidth"
        ), width
        for link in await nav.get_by_role("link").all():
            await expect(link).to_be_in_viewport(ratio=1, timeout=1000)
            assert await link.evaluate("a => a.scrollWidth <= a.clientWidth"), width


async def test_responsive_icon_breakpoints(ui_page):
    page = ui_page
    await page.goto("/discover/programs?q=Beginner")
    await page.evaluate("document.fonts.ready")
    nav = page.get_by_role("navigation", name="Main")
    for width in (780, 781, 1050, 1051, 1151, 1280):
        await page.set_viewport_size({"width": width, "height": 844})
        for link in await nav.get_by_role("link").all():
            await expect(link).to_be_in_viewport(ratio=1)
            assert await link.locator("svg").is_visible() == (
                width <= 780 or width > 1050
            )
        await expect(page.locator("summary .avatar")).to_be_visible()
    await page.get_by_role("link", name=re.compile("Beginner 5×5")).first.click()
    follow = page.get_by_role("dialog").get_by_role("button", name="Follow Program")
    await expect(follow).to_be_visible()
    for width in (591, 590, 390, 1280):
        await page.set_viewport_size({"width": width, "height": 844})
        await expect(follow).to_be_in_viewport(ratio=1)
        assert await follow.locator("svg").is_visible() == (width > 590)


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [390, 1280])
async def test_navigation_foundations(ui_page, theme, width):
    page = ui_page
    await page.set_viewport_size({"width": width, "height": 844})
    await page.emulate_media(reduced_motion="reduce")
    await page.add_init_script(f"localStorage.setItem('theme', '{theme}')")
    await page.goto("/discover/programs")
    await page.keyboard.press("Tab")
    await page.keyboard.press("Tab")
    brand = page.get_by_role("link", name="CHAN FLEX", exact=True)
    await expect(brand).to_be_focused()
    await expect(brand).to_have_css("outline-width", "2px")
    await expect(page.locator(".collection-heading .btn-primary").first).to_have_css(
        "transition-duration", "0s"
    )
    nav = page.get_by_role("navigation", name="Main")
    if width == 390:
        cdp = await page.context.new_cdp_session(page)
        await cdp.send(
            "Emulation.setSafeAreaInsetsOverride",
            {"insets": {"left": 12, "right": 14, "bottom": 20}},
        )
        await expect(nav).to_have_css("padding-left", "12px")
        await expect(nav).to_have_css("padding-right", "14px")
        await expect(nav).to_have_css("padding-bottom", "27px")
        await expect(page.get_by_role("main")).to_have_css("padding-bottom", "126px")
    icons = nav.locator("svg.ui-icon")
    await expect(icons).to_have_count(5)
    for icon in await icons.all():
        await expect(icon).to_have_attribute("aria-hidden", "true")
        await expect(icon).to_have_attribute("width", "20")
    target = "dark" if theme == "light" else "light"
    await expect(page.locator(".theme-switch")).to_have_accessible_name(
        f"Switch to {target} mode"
    )
    # A new action fill must leave readable labels, charts and records alone.
    await page.evaluate("document.documentElement.style.setProperty('--lime', 'red')")
    await expect(page.locator(".nav-link[aria-current]")).to_have_css(
        "color", "rgb(25, 97, 50)" if theme == "light" else "rgb(198, 250, 72)"
    )
    await page.evaluate(
        "document.documentElement.style.setProperty('--accent', 'blue')"
    )
    await expect(brand).to_have_css(
        "outline-color", "rgb(25, 97, 50)" if theme == "light" else "rgb(198, 250, 72)"
    )
    colors = await page.evaluate("""() => {
        const sample = document.createElement('span');
        document.body.append(sample);
        return ['--progress-line', '--record-gold'].map(role => {
            sample.style.color = 'var(' + role + ')';
            return getComputedStyle(sample).color;
        });
    }""")
    assert (
        colors
        == {
            "light": ["rgb(38, 119, 57)", "rgb(134, 80, 0)"],
            "dark": ["rgb(198, 250, 72)", "rgb(255, 204, 114)"],
        }[theme]
    )


@pytest.fixture(scope="module")
def narrower_frame(tmp_path_factory):
    return build_probe(
        tmp_path_factory, "--frame-width: min(92%", "--frame-width: min(84%"
    )


@pytest.fixture(scope="module")
def heavier_fields(tmp_path_factory):
    return build_probe(
        tmp_path_factory,
        "border: 1px solid var(--field-edge);",
        "border: 7px solid var(--field-edge);",
    )


def build_probe(tmp_path_factory, original, replacement, stylesheet="base.css"):
    root = Path(__file__).resolve().parents[1]
    build = tmp_path_factory.mktemp("probe")
    shutil.copytree(root / "app/frontend", build / "frontend")
    (build / "node_modules").symlink_to(root / "node_modules", target_is_directory=True)
    source = build / "frontend" / stylesheet
    source.write_text(source.read_text().replace(original, replacement, 1))
    subprocess.run(
        [
            build / "node_modules/.bin/tailwindcss",
            "-i",
            "frontend/input_styles.css",
            "-o",
            "probe.css",
        ],
        cwd=build,
        check=True,
    )
    return build / "probe.css"


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [390, 1280])
async def test_shared_frame_change(ui_page, narrower_frame, theme, width):
    page = ui_page
    await page.set_viewport_size({"width": width, "height": 844})
    await page.add_init_script(f"localStorage.setItem('theme', '{theme}')")
    await page.goto("/discover/programs")
    header = page.locator(".site-header")
    heading = page.locator(".collection-heading")
    action = heading.locator(".btn-primary")
    fill = await action.evaluate("a => getComputedStyle(a).backgroundColor")
    ink = await heading.evaluate("h => getComputedStyle(h).color")

    async def check_frame(fraction):
        available = await page.evaluate("document.body.clientWidth")
        for element in (header, heading):
            box = await element.bounding_box()
            assert box["width"] == pytest.approx(available * fraction, abs=1)
            assert box["x"] == pytest.approx(available * (1 - fraction) / 2, abs=1)
        await expect(action).to_have_css("background-color", fill)
        await expect(heading).to_have_css("color", ink)

    await check_frame(0.92)
    pattern = "**/static/styles.css*"
    await page.route(pattern, lambda route: route.fulfill(path=narrower_frame))
    await page.reload()
    await check_frame(0.84)
    await page.unroute(pattern)
    await page.reload()
    await check_frame(0.92)


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [390, 1280])
async def test_shared_form_controls(ui_page, visual_history, theme, width):
    page = ui_page
    await page.set_viewport_size({"width": width, "height": 844})
    await page.add_init_script(f"localStorage.setItem('theme', '{theme}')")
    await page.goto("/settings")
    zone = page.get_by_role("combobox", name="Time zone")
    await expect(zone).to_have_accessible_description(re.compile("IANA"))
    await zone.evaluate("el => el.add(new Option('Invalid', 'Bad/Zone', true, true))")
    save = page.get_by_role("button", name="Save time zone")
    async with page.expect_navigation():
        await save.press("Enter")
    await expect(zone).to_have_attribute("aria-invalid", "true")
    await save.press("Shift+Tab")
    await expect(zone).to_be_focused()
    await expect(zone).to_have_css("outline-width", "2px")
    await expect(zone).to_have_css("outline-style", "solid")
    await zone.select_option("Asia/Tokyo")
    await zone.press("Tab")
    await expect(save).to_be_focused()
    await expect(save).to_have_css("outline-width", "2px")
    await expect(save).to_have_css("outline-style", "solid")
    async with page.expect_navigation():
        await save.press("Enter")
    await expect(zone).to_have_value("Asia/Tokyo")

    await page.goto("/programs/new")
    name = page.get_by_role("textbox", name="Program name")
    weeks = page.get_by_role("spinbutton", name="Weeks")
    details = page.get_by_role("textbox", name="Description")
    create = page.get_by_role("button", name="Create program")
    await create.click()
    await expect(name).to_be_focused()
    await name.fill("Spring")
    await name.press("Tab")
    await expect(weeks).to_be_focused()
    await expect(weeks).to_have_css("outline-width", "2px")
    await expect(weeks).to_have_css("outline-style", "solid")
    await details.fill("Practice")
    await weeks.fill("53")
    await create.click()
    await expect(weeks).to_be_focused()
    await weeks.fill("4.0")
    await create.click()
    await expect(weeks).to_have_accessible_description(re.compile("whole"))
    await expect(weeks).to_have_attribute("aria-invalid", "true")
    await expect(details).to_have_value("Practice")
    await expect(name).to_have_value("Spring")
    await weeks.fill("4")
    await create.click()
    await page.wait_for_url(re.compile(r"/programs/[a-f0-9-]{36}$"))
    await expect(page.locator(".plan-cover")).to_contain_text("4 weeks")

    parent = "/programs/" + str(visual_history["program_id"])
    await page.goto(parent + "/workouts/new")
    group = page.get_by_role("group", name="Program role")
    await group.get_by_role("radio", name="Regular").press("ArrowRight")
    optional = group.get_by_role("radio", name="Supplementary")
    await expect(optional).to_be_focused()
    await expect(optional).to_be_checked()
    cancel = page.get_by_role("link", name="Cancel")
    await cancel.press("Enter")
    await expect(page).to_have_url(parent)

    await page.goto("/workouts/new")
    await page.get_by_label("Workout name").fill("Archive check")
    async with page.expect_navigation():
        await page.get_by_role("button", name="Create workout").click()
    archive = page.get_by_role("button", name="Archive Workout")
    await archive.press("Enter")
    dialog = page.get_by_role("dialog", name="Archive workout?")
    await dialog.get_by_role("button", name="Cancel").press("Enter")
    await expect(dialog).not_to_be_visible()
    await expect(archive).to_be_focused()
    await archive.press("Enter")
    await expect(
        dialog.get_by_role("button", name="Archive", exact=True)
    ).to_be_enabled()
    await page.keyboard.press("Escape")
    await expect(archive).to_be_focused()

    await archive.press("Enter")
    confirm = dialog.get_by_role("button", name="Archive", exact=True)
    held = asyncio.get_running_loop().create_future()
    await page.route("**/archive", lambda route: held.set_result(route), times=1)
    # Keep the dialog observable while the native POST navigates a child frame.
    await confirm.evaluate("""button => {
        const target = document.createElement("iframe");
        target.hidden = true;
        target.name = button.form.target = "archive-result";
        document.body.append(target);
    }""")
    await confirm.press("Enter")
    route = await asyncio.wait_for(held, timeout=5)
    try:
        assert route.request.method == "POST"
        await expect(confirm).to_be_disabled()
        await expect(confirm).to_have_attribute("aria-busy", "true")
        await expect(confirm).to_have_accessible_name("Archive")
        await expect(dialog.get_by_role("status")).to_have_text("Saving…")
        assert await confirm.evaluate("""button => {
            let prevented = false;
            window.addEventListener("submit", event => {
                prevented = event.defaultPrevented;
            }, { once: true });
            button.form.requestSubmit();
            return prevented;
        }""")
    finally:
        await route.continue_()


@pytest.mark.parametrize(
    "path, action, label",
    [
        ("/settings", "/settings/timezone", "Save time zone"),
        ("/programs/new", "/programs", "Create program"),
    ],
)
async def test_busy_submit_once(ui_page, path, action, label):
    page = ui_page
    await page.goto(path)
    if path == "/programs/new":
        await page.get_by_label("Program name").fill("Try again")
    attempts = []
    release = asyncio.Event()

    async def hold(route):
        attempts.append(route.request.method)
        await release.wait()
        await route.abort()

    if path == "/programs/new":
        await page.route("**" + action, hold)
    save = page.get_by_role("button", name=label)
    # Observe the native submit synchronously before navigation, including
    # a second implicit submission with no submitter.
    result = await save.evaluate("""button => {
        let submissions = 0;
        window.addEventListener("submit", event => {
            if (!event.defaultPrevented) submissions++;
            event.preventDefault();
        });
        button.click();
        button.form.requestSubmit();
        return submissions;
    }""")
    await expect(save).to_be_disabled()
    await expect(save).to_have_attribute("aria-busy", "true")
    await expect(save).to_have_accessible_name(label)
    try:
        await expect(
            page.get_by_role("status").filter(has_text="Saving…")
        ).to_be_visible()
    finally:
        release.set()
    if path == "/settings":
        assert result == 1
    else:
        await expect(page.get_by_role("alert").filter(has_text="retry")).to_be_visible()
        assert attempts == ["POST"]
        await expect(page.get_by_label("Program name")).to_have_value("Try again")
        await page.unroute("**" + action)
        await save.click()
        await page.wait_for_url(re.compile(r"/programs/[a-f0-9-]{36}$"))


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [390, 1280])
async def test_shared_field_change(ui_page, heavier_fields, theme, width):
    page = ui_page
    await page.set_viewport_size({"width": width, "height": 844})
    await page.add_init_script(f"localStorage.setItem('theme', '{theme}')")

    async def check_width(expected):
        for path, label in (
            ("/settings", "Time zone"),
            ("/programs/new", "Program name"),
        ):
            await page.goto(path)
            await expect(page.get_by_label(label, exact=True)).to_have_css(
                "border-left-width", expected
            )
            await expect(
                page.get_by_role("link", name="CHAN FLEX", exact=True)
            ).to_have_css("border-left-width", "0px")

    await check_width("1px")
    pattern = "**/static/styles.css*"
    await page.route(pattern, lambda route: route.fulfill(path=heavier_fields))
    await check_width("7px")
    await page.unroute(pattern)
    await check_width("1px")


@pytest.fixture(scope="module")
def larger_draft_title(tmp_path_factory):
    return build_probe(
        tmp_path_factory,
        ".draft-empty strong { display:block; font-size:18px;",
        ".draft-empty strong { display:block; font-size:26px;",
        "editors.css",
    )


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [390, 1280])
async def test_shared_empty_draft_change(ui_page, larger_draft_title, theme, width):
    page = ui_page
    await page.set_viewport_size({"width": width, "height": 844})
    await page.add_init_script(f"localStorage.setItem('theme', '{theme}')")
    library = page.locator(".library-empty")
    library_url = "/workouts?search=absent-workout"
    await page.goto(library_url)
    await expect(library).to_contain_text("No matches")
    original = await library.screenshot()

    async def check(size):
        for path, title in (
            ("/programs/new", "Build your rotation"),
            ("/workouts/new", "Choose your first exercise"),
        ):
            await page.goto(path)
            prompt = page.locator(".draft-empty")
            await expect(prompt.get_by_text(title, exact=True)).to_be_visible()
            await expect(prompt.locator("strong")).to_have_css("font-size", size)
            await expect(prompt).to_have_css("border-radius", "12px")
        await page.goto(library_url)
        assert await library.screenshot() == original

    await check("18px")
    pattern = "**/static/styles.css*"
    await page.route(pattern, lambda route: route.fulfill(path=larger_draft_title))
    await check("26px")
    await page.unroute(pattern)
    await check("18px")


@pytest.fixture(scope="module")
def wider_draft_focus(tmp_path_factory):
    return build_probe(
        tmp_path_factory,
        ".input-field:focus { outline:2px solid var(--accent); outline-offset:0; }",
        ".input-field:focus { outline:6px solid var(--accent); outline-offset:0; }",
        "editors.css",
    )


async def test_shared_draft_focus(ui_page, wider_draft_focus):
    page = ui_page
    await page.route(
        "**/static/styles.css*", lambda route: route.fulfill(path=wider_draft_focus)
    )
    for section, label, multiline in (
        ("programs", "Program name", "Description"),
        ("workouts", "Workout name", "Notes"),
    ):
        await page.goto(f"/{section}/new")
        await page.keyboard.press("Tab")
        for field in (label, multiline):
            control = page.get_by_label(field).first
            await control.focus()
            await expect(control).to_have_css("outline-width", "6px", timeout=1500)
