import re
from datetime import date, timedelta
from urllib.parse import parse_qs, urlsplit

import pytest
from browser_helpers import signed_in_page
from playwright.async_api import expect
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db.models import Exercise, SessionSet, WorkoutExercise, WorkoutSession

pytestmark = pytest.mark.asyncio(loop_scope="session")


@pytest.mark.parametrize(("detail", "width"), [("Program", 1280), ("Workout", 390)])
async def test_progress_chart_and_table_keep_the_return_path(
    browser, browser_app, detail, width
):
    base_url = browser_app["base_url"]
    origin = f"/programs/{browser_app['program_id']}"
    if detail == "Workout":
        origin += f"/workouts/{browser_app['workout_id']}"
    page = await browser.new_page(viewport={"width": width, "height": 844})
    await page.context.add_cookies(
        [
            {
                "name": "session",
                "value": browser_app["session_cookie"],
                "url": base_url,
            }
        ]
    )
    await page.goto(base_url + origin)
    await page.get_by_role("link", name=f"View {detail} Progress").click()
    tabs = page.get_by_role("navigation", name="Progress views")
    await tabs.get_by_role("link", name="Overview").click()
    await page.wait_for_load_state()
    await page.get_by_label("Date range").select_option("4w")
    await expect(page).to_have_url(re.compile(r"[?&]range=4w\b"))
    filtered = page.url
    destinations = []
    for index, link in enumerate(
        [
            page.locator(".frequency-chart a").last,
            page.get_by_role("table", name="Training sessions by week")
            .get_by_role("link")
            .last,
        ]
    ):
        if index:
            await page.get_by_role("link", name="Show frequency table").click()
        await link.click()
        address = urlsplit(page.url)
        destinations.append((address.path, parse_qs(address.query)))
        await page.goto(page.url)
        await expect(page.get_by_label("Date range")).to_have_value("4w")
        await expect(page.locator("#focused-sessions a")).to_have_attribute(
            "href", f"/sessions/{browser_app['current_session_id']}"
        )
        back = page.get_by_role("link", name=f"Back to {detail}")
        await expect(back).to_have_attribute("href", origin)
        await back.click()
        await expect(page).to_have_url(base_url + origin)
        await page.goto(filtered)
    assert destinations[0] == destinations[1]


@pytest.mark.parametrize("width", [390, 1280])
@pytest.mark.parametrize("subject", ["exercise", "workout"])
async def test_progress_steps_through_filtered_attempts(
    browser, browser_app, subject, width
):
    page = await signed_in_page(browser, browser_app, width)
    base = browser_app["base_url"]
    origin = f"/sessions/{browser_app['current_session_id']}"
    end = date.fromisoformat(browser_app["current_session_local_date"])
    start = end - timedelta(days=7)
    path = (
        f"{base}/progress/{subject}s?{subject}_id={browser_app[subject + '_id']}"
        f"&range=custom&start={start}&end={end}&metric=volume&return_to={origin}"
    )
    await page.goto(path)
    panel = page.locator("#attempt-details")
    previous = panel.get_by_role("button", name="Previous attempt")
    following = panel.get_by_role("button", name="Next attempt")
    markers = page.locator("[data-trend-panel] svg a")
    await markers.last.focus()
    await page.keyboard.press("ArrowLeft")
    await expect(markers.first).to_be_focused()
    await expect(markers.first).to_have_css("outline-style", "solid")
    tooltip = page.locator(".progress-tip")
    await expect(tooltip).to_be_visible()
    assert await markers.first.evaluate(
        """point => document.querySelector(".progress-tip").getBoundingClientRect().bottom
                    < point.getBoundingClientRect().top"""
    )
    await expect(markers.first.locator(".selection-mark")).to_be_hidden()
    await page.keyboard.press("Enter")
    await expect(panel).to_be_focused()
    await expect(panel).to_have_css("outline-style", "solid")
    await expect(markers.first).to_have_css("outline-style", "none")
    await expect(markers.first.locator(".selection-mark")).to_be_visible()
    dot = markers.first.locator('circle[r="5"],circle[r="7"]')
    await expect(dot).to_have_css(
        "fill", await dot.evaluate("el => getComputedStyle(el).stroke")
    )
    await expect(panel.get_by_role("heading", level=2)).to_have_text(
        start.strftime("%a, %-d %b %Y")
    )
    await expect(panel.get_by_role("group", name="Training volume")).to_contain_text(
        "Volume · 480 kg"
    )
    await expect(previous).to_be_disabled()
    await following.press("Enter")
    await expect(panel.get_by_role("heading", level=2)).to_have_text(
        end.strftime("%a, %-d %b %Y")
    )
    await expect(panel).to_contain_text("Volume · 682 kg")
    await expect(following).to_be_disabled()
    await expect(markers.last).to_have_attribute("aria-current", "true")
    await expect(markers.first.locator(".selection-mark")).to_be_hidden()
    await expect(markers.last.locator(".selection-mark")).to_be_visible()
    selected = page.url
    assert selected.startswith(path + "#")
    await page.reload()
    await expect(panel).to_be_in_viewport()
    await expect(panel.get_by_role("link")).to_have_attribute("href", origin)
    await panel.get_by_role("link").click()
    await expect(page).to_have_url(base + origin)
    await page.go_back()
    await expect(page).to_have_url(selected)
    await expect(panel).to_be_in_viewport()
    await previous.click()
    await expect(panel).to_contain_text("Volume · 480 kg")
    await panel.get_by_role("button", name="Close selection").click()
    await expect(panel).to_be_hidden()
    await expect(page.locator("[data-trend-panel]")).to_be_focused()
    await page.locator(".history-entry").first.click()
    await expect(page).to_have_url(selected)
    await expect(panel).to_be_in_viewport()
    await page.locator(".history-entry").first.press("Enter")
    await expect(panel).to_be_focused()
    await expect(panel).to_be_in_viewport()
    sessions = page.locator("#recent-sessions").get_by_role("button", name="Sessions")
    await sessions.click()
    await page.keyboard.press("Escape")
    await expect(sessions).to_be_focused()
    await expect(page).to_have_url(selected)
    await expect(
        page.get_by_role("link", name="Back to Finished Session")
    ).to_have_attribute("href", origin)
    assert await page.evaluate("document.body.scrollWidth <= innerWidth")
    await page.close()


async def test_workout_progress_switches_metric_and_links_finished_attempts(
    browser,
    browser_app,
):
    base_url = browser_app["base_url"]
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
    await page.goto(
        f"{base_url}/progress/workouts?workout_id={browser_app['workout_id']}&range=all&metric=volume"
    )
    await expect(
        page.get_by_role("heading", name="Browser Test Workout")
    ).to_be_visible()
    latest = page.locator(".history-entry").first
    await expect(latest).to_contain_text("682 kg")
    await latest.click()
    panel = page.locator("#attempt-details")
    await expect(panel).to_be_focused()
    await expect(panel).to_contain_text("Volume · 682 kg")
    await expect(panel).to_contain_text("Recorded Exercises or set counts changed")
    await expect(panel.get_by_role("link")).to_have_attribute(
        "href", f"/sessions/{browser_app['current_session_id']}"
    )
    await expect(page.get_by_role("table")).to_have_count(0)
    await page.get_by_role("link", name="Show table", exact=True).click()
    await expect(panel).to_be_hidden()
    await expect(page.get_by_role("cell", name="682 kg", exact=True)).to_be_visible()
    await expect(
        page.locator(f'td a[href="/sessions/{browser_app["current_session_id"]}"]')
    ).to_be_visible()
    await expect(
        page.get_by_role("table").get_by_text(
            "Recorded Exercises or set counts changed"
        )
    ).to_be_visible()
    await page.locator('select[name="metric"]').select_option("sets")
    await expect(page).to_have_url(
        f"{base_url}/progress/workouts?workout_id={browser_app['workout_id']}&range=all&metric=sets"
    )
    await page.get_by_role("link", name="Show table", exact=True).click()
    await expect(page.get_by_role("cell", name="3", exact=True).first).to_be_visible()
    await expect(page.locator('select[name="metric"]')).to_have_value("sets")


@pytest.mark.parametrize("browser_app", ["fresh"], indirect=True)
async def test_repeated_hold_attempt_keeps_positions_sides_and_notes(
    browser, browser_app
):
    engine = create_engine(browser_app["database_url"])
    with Session(engine) as db:
        bench = db.get(Exercise, browser_app["exercise_id"])
        hold = Exercise(
            name="Press Hold",
            strength_unit="seconds",
            equipment=bench.equipment,
            category=bench.category,
        )
        db.add(hold)
        db.flush()
        exercise_id = hold.id
        session = db.get(WorkoutSession, browser_app["current_session_id"])
        positions = [
            WorkoutExercise(
                exercise_id=exercise_id,
                workout_id=session.workout_id,
                position=position,
                sets=1,
                seconds=20,
            )
            for position in (3, 4)
        ]
        db.add_all(positions)
        db.flush()
        session.discomfort = {positions[0].id: 0, positions[1].id: 2}
        for occurrence, side, seconds, note in [
            (positions[0], "left", 25, "Stable <left>"),
            (positions[0], "right", 24, None),
            (positions[1], "together", 20, "Last set"),
        ]:
            db.add(
                SessionSet(
                    session_id=session.id,
                    workout_exercise_id=occurrence.id,
                    set_number=1,
                    side=side,
                    completed=True,
                    duration_seconds=seconds,
                    weight_kg=2.125,
                    notes=note,
                )
            )
        db.commit()
    engine.dispose()
    page = await signed_in_page(browser, browser_app, 390)
    await page.goto(
        f"{browser_app['base_url']}/progress/exercises?exercise_id={exercise_id}&range=all"
    )
    await page.locator(".exercise-chart a").click()
    panel = page.locator("#attempt-details")
    await expect(panel).to_contain_text("Total hold time · 69 seconds")
    await expect(panel.locator(".attempt-position")).to_have_text(
        ["Position 3", "Position 4"]
    )
    await expect(panel.locator(".attempt-lines > li > span")).to_have_text(
        ["Set 1 · Left", "Set 1 · Right", "Set 1"]
    )
    await expect(panel.locator(".attempt-lines b")).to_have_text(
        ["2.125 kg · 25 seconds", "2.125 kg · 24 seconds", "2.125 kg · 20 seconds"]
    )
    await expect(panel.locator(".attempt-note")).to_have_text(
        ["Stable <left>", "Last set"]
    )
    await expect(panel.get_by_text("Discomfort", exact=False)).to_have_text(
        ["Discomfort 0/10", "Discomfort 2/10"]
    )
    await expect(panel.get_by_role("button", name="Previous attempt")).to_be_disabled()
    await expect(panel.get_by_role("button", name="Next attempt")).to_be_disabled()
    await page.get_by_role("link", name="Show table", exact=True).click()
    await expect(page.get_by_role("table")).to_contain_text("Stable <left>")
    await page.close()


async def test_personal_records_agree_across_exercise_overview_and_finished_session(
    browser,
    browser_app,
):
    base_url = browser_app["base_url"]
    session_id = browser_app["current_session_id"]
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
    await page.goto(f"{base_url}/progress")
    await expect(page.get_by_role("heading", name="Recent records")).to_be_visible()
    await expect(page.get_by_text("Playwright Bench Press").first).to_be_visible()
    await page.goto(f"{base_url}/progress?tab=exercises&q=Playwright%20Bench&range=all")
    await page.get_by_role("link", name="Playwright Bench Press").click()
    current_point = page.locator(f'svg a[href="#sets-{session_id}"]')
    await expect(current_point).to_have_attribute(
        "aria-label", re.compile("Personal record")
    )
    await current_point.click()
    panel = page.locator("#attempt-details")
    record = panel.get_by_role("listitem", name="Weight record: 62 kg")
    await expect(record).to_be_visible()
    await expect(record).to_contain_text("Previous 60 kg")
    await expect(record).to_contain_text("+2 kg")
    await panel.locator(f'a[href="/sessions/{session_id}"]').click()
    await expect(page.get_by_text("Personal record", exact=False).first).to_be_visible()
    await expect(page.get_by_text("Training volume", exact=False).first).to_be_visible()


@pytest.mark.parametrize("width", [390, 1280])
async def test_review_next_targets(browser, browser_app, width):
    page = await browser.new_page(viewport={"width": width, "height": 844})
    base = browser_app["base_url"]
    await page.context.add_cookies(
        [{"name": "session", "value": browser_app["session_cookie"], "url": base}]
    )
    await page.goto(f"{base}/sessions/{browser_app['current_session_id']}")
    report_url = page.url
    opener = page.get_by_role("link", name="Next targets")
    await opener.click()
    dialog = page.get_by_role("dialog", name="Next targets")
    await expect(dialog).to_be_visible()
    await expect(page).to_have_url(report_url)
    await expect(dialog.get_by_role("button", name="Review changes")).to_be_disabled()
    await expect(dialog.get_by_text("62 kg · 11 reps")).to_be_visible()
    reps = dialog.get_by_label("Playwright Bench Press Reps")
    weight = dialog.get_by_label("Playwright Bench Press Weight · kg")
    summary = dialog.locator("details[open] summary")
    review = dialog.get_by_role("button", name="Review 1 change", exact=True)
    confirmation = page.get_by_role("dialog", name="Apply next targets?")
    await reps.fill("9")
    await expect(summary).to_contain_text("1 × 9 reps")
    squat = dialog.locator("summary").filter(has_text="Playwright Back Squat")
    squat_reps = dialog.get_by_label("Playwright Back Squat Reps")
    await squat.press("Enter")
    await squat_reps.fill("")
    await squat.press("Enter")
    await dialog.get_by_role("button", name="Review 2 changes").click()
    await expect(squat_reps).to_be_focused()
    await squat_reps.fill("6")
    await review.press("Enter")
    await expect(confirmation).to_be_visible()
    await expect(confirmation).to_contain_text("1 × 8 reps")
    await expect(confirmation).to_contain_text("1 × 9 reps")
    await expect(confirmation).not_to_contain_text("Playwright Back Squat")
    await confirmation.get_by_role("button", name="Back", exact=True).click()
    await expect(reps).to_have_value("9")
    await page.get_by_role("link", name="Cancel").click()
    await expect(opener).to_be_focused()
    await expect(page).to_have_url(report_url)
    await opener.click()
    await expect(reps).to_have_value("8")
    await weight.fill("1.125")
    await dialog.get_by_role("button", name="+2.5 kg").click()
    await expect(summary).to_contain_text("1 × 8 reps · 3.625 kg")
    await review.click()
    await expect(confirmation).to_contain_text("1 × 8 reps · 3.625 kg")
    await confirmation.get_by_role("button", name="Apply changes").click()
    await expect(page.get_by_text("Next targets updated")).to_be_visible()
    await opener.click()
    await expect(weight).to_have_value("3.625")
    await weight.fill("")
    await review.click()
    await confirmation.get_by_role("button", name="Apply changes").click()
    await expect(opener).to_be_visible()
    await expect(page).to_have_url(report_url)
    await (
        page.get_by_role("heading", name="Browser Test Workout")
        .get_by_role("link")
        .click()
    )
    workout_url = page.url
    await opener.click()
    await expect(dialog).to_be_visible()
    await expect(page).to_have_url(workout_url)
    await page.keyboard.press("Escape")
    await expect(opener).to_be_focused()
    await page.close()
