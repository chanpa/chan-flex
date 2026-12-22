import re
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

import pytest
from browser_helpers import (
    confirm_finish,
    discard_workout,
    jump_to,
    signed_in_page,
    start_workout,
)
from playwright.async_api import expect
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.db.models import Exercise, WorkoutExercise

pytestmark = pytest.mark.asyncio(loop_scope="session")


def bench_hold(page):
    return page.locator('[data-exercise-card][data-name="Bench hold"]')


async def repeat_left_hold(page, advance):
    await page.reload()
    hold = bench_hold(page)
    await jump_to(hold)
    left = hold.locator("[data-set-url]").first
    await left.get_by_role("button", name="Adjust hold preparation").click()
    await left.get_by_label("Preparation (seconds)", exact=True).fill("0")
    await left.get_by_text("Start hold").click()
    await expect(left.get_by_text("Pause hold")).to_be_visible()
    await advance(1)
    await expect(left.get_by_text("Hold · 0:01")).to_be_visible()
    await left.get_by_text("Stop hold").click()
    await expect(left.get_by_text("Stopped · 0:01")).to_be_visible()


def add_timed_exercises(browser_app, *, cardio_first):
    workout = browser_app["workout_id"]
    engine = create_engine(browser_app["database_url"])
    with Session(engine) as db:
        walk = db.scalar(
            select(Exercise).where(Exercise.name == "Planning Outdoor Walk")
        )
        bench = db.scalar(
            select(Exercise).where(Exercise.name == "Playwright Bench Press")
        )
        hold = Exercise(
            name="Bench hold",
            strength_unit="seconds",
            category=bench.category,
            equipment=bench.equipment,
        )
        db.add(hold)
        db.flush()
        db.add_all(
            [
                WorkoutExercise(
                    workout_id=workout,
                    exercise_id=hold.id,
                    position=4 if cardio_first else 3,
                    sets=1,
                    reps=None,
                    seconds=2,
                    side="separate",
                    rest_seconds=30,
                ),
                WorkoutExercise(
                    workout_id=workout,
                    exercise_id=walk.id,
                    position=3 if cardio_first else 4,
                    sets=None,
                    reps=None,
                    targets={"distance": 2},
                ),
            ]
        )
        db.commit()
    engine.dispose()


@pytest.mark.parametrize("browser_app", ["cardio-first"], indirect=True)
async def test_running_timer_keeps_focus_when_later_hold_pauses(browser, browser_app):
    add_timed_exercises(browser_app, cardio_first=True)
    page = await signed_in_page(browser, browser_app, 390)
    base = browser_app["base_url"]
    await page.goto(f"{base}/sessions/{browser_app['active_session_id']}")
    await discard_workout(page)
    await expect(page).to_have_url(f"{base}/sessions")
    await page.goto(
        f"{base}/programs/{browser_app['program_id']}/workouts/{browser_app['workout_id']}"
    )
    await start_workout(page.get_by_role("button", name="Start"))
    hold = bench_hold(page)
    walk = page.locator('[data-exercise-card][data-name="Planning Outdoor Walk"]')
    await jump_to(hold)
    await hold.get_by_role("button", name="Start hold").press("Enter")
    await expect(hold.get_by_role("button", name="Pause hold")).to_be_focused()
    await jump_to(walk)
    await walk.get_by_role("button", name="Start timer").press("Enter")
    await expect(walk.get_by_role("button", name="Pause timer")).to_be_focused()
    await page.reload()
    await expect(walk.get_by_role("button", name="Pause timer")).to_be_visible()
    await jump_to(hold)
    await hold.get_by_role("button", name="Resume hold").press("Enter")
    await expect(hold.get_by_role("button", name="Pause hold")).to_be_focused()
    await page.reload()
    await expect(hold.get_by_role("button", name="Pause hold")).to_be_visible()
    await page.close()


async def test_mobile_hold_and_cardio(browser, browser_app, monkeypatch):
    base = browser_app["base_url"]
    workout = browser_app["workout_id"]
    add_timed_exercises(browser_app, cardio_first=False)
    context = await browser.new_context(
        viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True
    )
    page = await context.new_page()
    # Drive both tabs and the server through the same timer boundaries.
    # Start on a blank page so pausing the clock runs no application timers.
    now = datetime.now(timezone.utc)
    await page.clock.install(time=now - timedelta(minutes=1))
    await page.clock.pause_at(now)
    now_ns = int(now.timestamp() * 1_000_000_000)
    monkeypatch.setattr("app.services.cardio_timers.time_ns", lambda: now_ns)

    async def advance(seconds):
        nonlocal now_ns
        now_ns += seconds * 1_000_000_000
        await page.clock.run_for(seconds * 1000)

    await page.context.add_cookies(
        [dict(name="session", value=browser_app["session_cookie"], url=base)]
    )
    await page.goto(f"{base}/sessions/{browser_app['active_session_id']}")
    await discard_workout(page)
    await expect(page).to_have_url(f"{base}/sessions")
    await page.goto(f"{base}/programs/{browser_app['program_id']}/workouts/{workout}")
    # The session's own start timestamp must match the paused browser clock.
    with patch("app.services.session_writes.datetime") as session_time:
        session_time.now.return_value = now
        await start_workout(page.get_by_role("button", name="Start"))
        await expect(page.locator("#elapsed-time")).to_be_visible()
    hold = bench_hold(page)
    rows = hold.locator("[data-set-url]")
    left, right = rows.first, rows.last
    walk_card = page.locator('[data-exercise-card][data-name="Planning Outdoor Walk"]')
    go_left = hold.get_by_role("button", name="Go to set 1 Left")
    go_right = hold.get_by_role("button", name="Go to set 1 Right")
    await jump_to(hold)
    prep = left.get_by_label("Preparation (seconds)", exact=True)
    await expect(prep).to_be_hidden()
    await expect(left.locator("[data-timer-clock] strong")).to_have_text("00:00")
    await expect(hold.locator(".target-line")).to_contain_text("1 × 2s")
    adjust = left.get_by_role("button", name="Adjust hold preparation")
    await adjust.press("Enter")
    await expect(prep).to_be_focused()
    await expect(prep).to_have_value("3")
    await prep.fill("-1")
    await adjust.click()
    await expect(prep).to_be_focused()
    await page.evaluate("""() => {
              window.cues = [];
              navigator.vibrate = () => window.cues.push("vibrate");
              const play = OscillatorNode.prototype.start;
              OscillatorNode.prototype.start = function(...args) {
                window.cues.push("tone");
                return play.apply(this, args);
              };
            }""")
    elapsed = page.locator("#elapsed-time")
    await expect(elapsed).to_have_text("00:00")
    await prep.fill("0")
    await left.get_by_text("Start hold").click()
    await expect(left.get_by_text("Hold · 0:02")).to_be_visible()
    await advance(3)
    await expect(left.get_by_text("Overtime · +0:01")).to_be_visible()
    await left.get_by_text("Stop hold").click()
    await expect(left.get_by_text("Stopped · 0:03")).to_be_visible()
    assert await page.evaluate("window.cues") == []
    await prep.fill("1")
    options = page.get_by_role("button", name="Workout options")
    await options.click()
    await page.get_by_role("button", name="Training preferences").click()
    cues = page.get_by_label("Sound and vibration cues")
    await expect(cues).not_to_be_checked(timeout=1500)
    await cues.check()
    await page.get_by_label("Default hold preparation").select_option("5")
    await page.get_by_text("Save timer settings").click()
    await expect(page.get_by_text("Timer settings saved")).to_be_visible()
    await page.get_by_role("dialog").get_by_role("button", name="Close").click()
    await expect(prep).to_have_value("1")
    await expect(right.get_by_label("Preparation (seconds)", exact=True)).to_have_value(
        "5"
    )
    await expect(elapsed).to_have_text("00:03")
    await left.get_by_text("Start hold").click()
    await expect(left.get_by_text("Preparing · 0:01")).to_be_visible()
    await advance(1)
    await expect(elapsed).to_have_text("00:04")
    await expect(left.get_by_text("Hold · 0:02")).to_be_visible()
    await options.click()
    await page.get_by_text("Switch to light mode").last.click()
    await page.get_by_role("dialog").get_by_role("button", name="Close").click()
    await advance(3)
    await expect(left.get_by_text("Overtime · +0:01")).to_be_visible()
    assert sorted(await page.evaluate("window.cues")) == [
        "tone",
        "tone",
        "vibrate",
        "vibrate",
    ]
    await left.get_by_text("Pause hold").click()
    clock = left.locator("[data-timer-clock]")
    await expect(clock).to_contain_text("Paused")
    await page.locator("#finish-form button").click()
    await expect(page.locator("#session-end [data-unsaved]")).to_contain_text(
        "paused timers"
    )
    await page.get_by_role("button", name="Keep training").click()
    frozen = await clock.text_content()
    await page.add_init_script(
        "window.AudioContext = undefined; navigator.vibrate = undefined"
    )
    await page.reload()
    await expect(clock).to_have_text(frozen)
    await expect(page.locator("html")).to_have_class(re.compile("light"))
    await expect(elapsed).to_have_text("00:07")
    await expect(right.get_by_label("Preparation (seconds)", exact=True)).to_have_value(
        "5"
    )
    await page.get_by_role("button", name="Show hold").click()
    await expect(left.get_by_text("Resume hold")).to_be_focused()
    await advance(2)
    await expect(elapsed).to_have_text("00:09")
    await expect(clock).to_have_text(frozen)
    stale = await page.context.new_page()
    await stale.goto(page.url)
    await stale.add_init_script(
        "window.AudioContext = undefined; navigator.vibrate = undefined"
    )
    await left.get_by_text("Resume hold").click()
    await expect(left.get_by_text("Pause hold")).to_be_visible()
    await stale.get_by_role("button", name="Resume hold").click()
    await expect(stale.get_by_text("The timer changed.", exact=False)).to_be_visible()
    await jump_to(walk_card)
    await page.get_by_text("Start timer").click()
    await expect(page.get_by_text("Pause timer")).to_be_visible()
    await jump_to(hold)
    await expect(left.get_by_text("Resume hold")).to_be_visible()
    await go_right.click()
    await right.get_by_text("Start hold").click()
    await expect(right.get_by_text("Preparing · 0:05")).to_be_visible()
    await jump_to(walk_card)
    await expect(page.get_by_text("Resume timer")).to_be_visible()
    await page.reload()
    await expect(right.get_by_text("Preparing · 0:05")).to_be_visible()
    await advance(8)
    await expect(right.get_by_text("Overtime · +0:01")).to_be_visible()
    await confirm_finish(page)
    dialog = page.get_by_role("dialog")
    await expect(dialog).to_contain_text("Right")
    await expect(dialog.get_by_text("Record duration and finish")).to_be_hidden()
    await dialog.get_by_role("button", name="Keep training").click()
    await go_left.click()
    resume = page.get_by_role("button", name="Timer running · Bench hold")
    await expect(resume.locator("svg")).to_be_visible()
    await resume.click()
    await expect(right.get_by_text("Overtime · +0:01")).to_be_visible()
    await go_left.click()
    await left.get_by_text("Stop hold").click()
    seconds = left.locator("[name=duration_seconds]")
    await expect(seconds).to_have_value(re.compile("[1-9]\\d*"))
    assert int(await seconds.input_value()) == 3
    await expect(page.locator("#rest-actions b")).to_be_hidden()
    await repeat_left_hold(stale, advance)
    await jump_to(walk_card)
    await page.get_by_text("Resume timer").click()
    await expect(page.get_by_text("Pause timer")).to_be_visible()
    await jump_to(hold)
    await expect(clock).to_have_text("Stopped · 0:01")
    await expect(seconds).to_have_value("1")
    await repeat_left_hold(stale, advance)
    await page.locator("#log-effort").click()
    await expect(left.get_by_role("status")).to_contain_text("Refresh")
    await page.reload()
    await jump_to(hold)
    await expect(seconds).to_have_value("1")
    await expect(left.locator("[data-rest]")).to_be_hidden()
    await seconds.fill("7")
    await jump_to(walk_card)
    await page.get_by_text("Resume timer").click()
    await expect(page.get_by_text("Pause timer")).to_be_visible()
    await jump_to(hold)
    await expect(seconds).to_have_value("7")
    await repeat_left_hold(stale, advance)
    await go_right.click()
    await right.get_by_text("Resume hold").click()
    await expect(right.get_by_text("Pause hold")).to_be_visible()
    await go_left.click()
    await expect(seconds).to_have_value("7")
    page.once("dialog", lambda dialog: dialog.dismiss())
    async with page.expect_event("dialog", timeout=3000) as review:
        await page.locator("#log-effort").click()
    assert "7 seconds" in (await review.value).message
    await expect(seconds).to_be_editable()
    await expect(left.locator("[data-rest]")).to_be_hidden()
    # Rest uses the actual set completion timestamp.
    await page.clock.set_system_time(datetime.now(timezone.utc))
    await page.clock.resume()
    await seconds.fill("8")
    await left.locator("[name=weight_kg]").fill("12")
    await page.locator("#log-effort").dblclick()
    await expect(page.locator("#rest-actions")).to_be_visible()
    await page.reload()
    await expect(page.locator("#rest-actions")).to_be_visible()
    await jump_to(hold)
    await go_left.click()
    await expect(page.locator("#rest-actions b")).to_be_visible()
    await expect(seconds).to_have_value("8")
    await expect(left.locator("[name=weight_kg]")).to_have_value("12")
    await expect(left.get_by_text("Partial")).to_be_visible()
    rest = page.locator("#rest-actions b")
    await expect(rest).to_have_css("font-size", "20px")
    await expect(rest).not_to_have_text("00:30")
    await page.locator("#log-effort").click()
    await seconds.fill("9")
    await page.locator("#log-effort").click()
    await expect(left.get_by_text("Saved.")).to_be_visible()
    await page.reload()
    await jump_to(hold)
    await go_left.click()
    await expect(rest).to_be_visible()
    await expect(rest).not_to_have_text("00:30")
    await expect(seconds).to_have_value("9")
    await page.locator("#finish-form button").click()
    await expect(page.locator("#session-end [data-holds]")).to_have_text("00:09")
    await page.get_by_role("button", name="Keep training").click()
    await confirm_finish(page)
    await dialog.get_by_text("Discard timer and finish").click()
    await expect(
        page.locator(".result-list").get_by_text("9 seconds", exact=False)
    ).to_have_count(1)
    await expect(page.locator(".result-list")).to_contain_text(
        re.compile(r"Left\s+12(?:\.0)?\s*kg\s*·\s*9\s+seconds")
    )
