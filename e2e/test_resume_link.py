from datetime import timedelta
from urllib.parse import parse_qs, urlsplit

import pytest
from browser_helpers import sign_in_locally, signed_in_page
from playwright.async_api import expect
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db.models import Program, ProgramRun

pytestmark = pytest.mark.asyncio(loop_scope="session")


@pytest.mark.parametrize("width", [390, 1280])
async def test_resume_from_training_pages(browser, browser_app, browser_now, width):
    base = browser_app["base_url"]
    active = f"/sessions/{browser_app['active_session_id']}"
    page = await signed_in_page(browser, browser_app, width)
    await page.clock.set_fixed_time(browser_now + timedelta(seconds=3599))
    region = page.get_by_role("region", name="Active Session")
    link = region.get_by_role("link", name="Resume Browser Test Workout")
    timer = link.locator("time")
    breadcrumb = page.locator("main").get_by_role("navigation", name="Breadcrumb")

    for path, destination in (
        ("/programs/new", breadcrumb.get_by_text("New Program", exact=True)),
        ("/workouts/new", breadcrumb.get_by_text("New Workout", exact=True)),
        ("/exercises/new", page.get_by_role("heading", name="My exercise")),
    ):
        assert (await page.goto(base + path)).ok
        await expect(destination).to_be_visible()
        await expect(region).to_have_count(0)

    await page.goto(base + "/programs")
    await expect(timer).to_have_text("59:59")
    await page.clock.set_fixed_time(browser_now + timedelta(hours=1))
    await expect(timer).to_have_text("01:00:00")
    await expect(region.get_by_role("progressbar")).to_have_count(0)
    for path in (
        "/programs",
        "/programs/mine",
        "/workouts",
        "/exercises",
        "/discover/programs",
        "/sessions",
        "/progress",
    ):
        if path != "/programs":
            await page.goto(base + path)
        await expect(breadcrumb).to_be_visible()
        await expect(link).to_have_attribute("href", active)
        await expect(link).to_be_in_viewport(ratio=1)
        await expect(link).to_have_css("background-color", "rgb(198, 250, 72)")
        await expect(timer).to_have_text("01:00:00")
        await page.evaluate("document.fonts.ready")
        assert await link.evaluate(
            """link => link.scrollWidth <= link.clientWidth &&
                link.offsetHeight === 50 &&
                link.getBoundingClientRect().bottom + 16 === document.querySelector("main .breadcrumbs").getBoundingClientRect().top"""
        )
        if path == "/exercises":
            await page.locator(".theme-switch").click()
            await expect(page.locator("html")).to_have_class("light")

    await link.press("Enter")
    await expect(page).to_have_url(base + active)
    await expect(page.get_by_role("link", name="Minimize workout")).to_be_visible()
    await expect(region).to_have_count(0)
    await page.get_by_role("link", name="Minimize workout").click()
    await expect(region.get_by_role("progressbar")).to_be_visible()
    await expect(region.get_by_role("link", name="Resume workout")).to_be_visible()

    await sign_in_locally(page, base)
    await page.goto(base + "/programs")
    await expect(breadcrumb).to_be_visible()
    await expect(region).to_have_count(0)


@pytest.mark.parametrize("width", [320, 390, 1280])
async def test_active_program_offers_resume_before_changing_availability(
    browser, browser_app, browser_now, width
):
    engine = create_engine(browser_app["database_url"])
    with Session(engine) as db:
        program = db.get(Program, browser_app["program_id"])
        run = program.current_run or ProgramRun(program_id=program.id)
        run.started_on = browser_now.replace(tzinfo=None) - timedelta(days=7)
        db.add(run)
        db.commit()
    engine.dispose()
    page = await signed_in_page(browser, browser_app, width)
    base = browser_app["base_url"]
    plan = f"/programs/{browser_app['program_id']}"
    workout = f"{plan}/workouts/{browser_app['workout_id']}"
    active = f"/sessions/{browser_app['active_session_id']}"
    posts = []
    page.on(
        "request",
        lambda request: posts.append(request.url) if request.method == "POST" else None,
    )
    blocked = page.get_by_role("dialog", name="Session in progress")

    async def verify_guard(trigger):
        before = page.url
        await trigger.press("Enter")
        await expect(blocked).to_be_visible()
        resume = blocked.get_by_role("link", name="Resume workout")
        await expect(resume).to_have_attribute("href", active)
        await expect(resume).to_be_in_viewport(ratio=1)
        assert await resume.evaluate("link => link.offsetHeight") >= 44
        await page.keyboard.press("Escape")
        await expect(trigger).to_be_focused()
        await expect(page).to_have_url(before)

    for path in ("/", "/programs", plan):
        await page.goto(base + path)
        await verify_guard(page.get_by_title("Pause", exact=True))
    await verify_guard(page.get_by_role("button", name="Archive program"))
    await page.locator('[data-run-dialog="program-runs"]').click()
    for name in ("Complete run", "Stop following"):
        await verify_guard(page.get_by_role("button", name=name, exact=True))
    await page.keyboard.press("Escape")
    await page.goto(base + workout)
    for name in ("Remove from Program", "Archive Workout"):
        await verify_guard(page.get_by_role("button", name=name, exact=True))
    assert not posts


@pytest.mark.parametrize("subject", ["exercise", "workout"])
async def test_progress_back_restores_selection_and_keeps_account_controls(
    browser, browser_app, subject
):
    page = await signed_in_page(browser, browser_app, 390)
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    await page.goto(
        f"{browser_app['base_url']}/progress/{subject}s?"
        f"{subject}_id={browser_app[subject + '_id']}&metric=volume&range=all"
    )
    panel = page.locator("#attempt-details")
    await page.locator("[data-trend-panel] svg a").last.press("Enter")
    await expect(panel).to_be_focused()
    selected = page.url
    await page.locator("select[name=metric]").select_option("reps")
    await expect(panel).to_be_hidden()
    await expect(page.locator("select[name=metric]")).to_have_value("reps")
    await page.go_back()
    await expect(page).to_have_url(selected)
    await expect(page.locator("select[name=metric]")).to_have_value("volume")
    await expect(panel).to_be_visible()
    trigger = page.locator(".account-menu summary")
    await trigger.click()
    await (
        page.get_by_role("dialog")
        .get_by_role("link", name="Training preferences")
        .click()
    )
    await expect(
        page.get_by_role("dialog", name="Training preferences")
    ).to_be_visible()
    await page.go_back()
    await expect(
        page.get_by_role("dialog").get_by_role("link", name="Training preferences")
    ).to_be_visible()
    await page.go_back()
    await expect(trigger).to_be_focused()
    await expect(panel).to_be_visible()
    # Firefox can reapply the previous control values even after the visible
    # chart and metric have been restored. Check the actual next request.
    async with page.expect_response(
        lambda response: urlsplit(response.url).path == f"/progress/{subject}s"
    ) as changed:
        await page.get_by_role("button", name="4W", exact=True).click()
    query = parse_qs(urlsplit((await changed.value).url).query)
    assert query["metric"] == ["volume"]
    assert query["range"] == ["4w"]
    # Filter history should never serialize private session notes into a
    # browser-wide HTMX cache shared by accounts on the same device.
    assert await page.evaluate('localStorage.getItem("htmx-history-cache")') is None
    assert not errors
