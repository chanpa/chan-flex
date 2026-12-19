import re

from playwright.async_api import async_playwright, expect
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.db.models import Exercise, WorkoutExercise


async def repeat_left_hold(page):
    await page.reload()
    left = (
        page.locator("[data-set-url]")
        .filter(has=page.locator("[name=duration_seconds]"))
        .first
    )
    await left.get_by_label("Preparation").fill("0")
    await left.get_by_text("Start hold").click()
    await expect(left.get_by_text("Hold · 0:01")).to_be_visible()
    await left.get_by_text("Stop hold").click()
    await expect(left.get_by_text("Stopped · 0:01")).to_be_visible()


async def test_mobile_hold_and_cardio(browser_app):
    base = browser_app["base_url"]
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
                    position=3,
                    sets=1,
                    reps=None,
                    seconds=2,
                    side="separate",
                    rest_seconds=30,
                ),
                WorkoutExercise(
                    workout_id=workout,
                    exercise_id=walk.id,
                    position=4,
                    sets=None,
                    reps=None,
                    targets={"distance": 2},
                ),
            ]
        )
        db.commit()
    engine.dispose()
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
            context = await browser.new_context(
                viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True
            )
            page = await context.new_page()
            await page.context.add_cookies(
                [dict(name="session", value=browser_app["session_cookie"], url=base)]
            )
            await page.goto(f"{base}/sessions/{browser_app['active_session_id']}")
            page.once("dialog", lambda dialog: dialog.accept())
            await page.get_by_role("button", name="Abandon").click()
            await expect(page).to_have_url(f"{base}/sessions")
            await page.goto(
                f"{base}/programs/{browser_app['program_id']}/workouts/{workout}"
            )
            await page.get_by_role("button", name="Start").click()
            rows = page.locator("[data-set-url]").filter(
                has=page.locator("[name=duration_seconds]")
            )
            left, right = rows.first, rows.last
            prep = left.get_by_label("Preparation")
            await expect(prep).to_have_value("3")
            await page.evaluate("""() => {
              window.cues = [];
              navigator.vibrate = () => window.cues.push("vibrate");
              const play = OscillatorNode.prototype.start;
              OscillatorNode.prototype.start = function(...args) {
                window.cues.push("tone");
                return play.apply(this, args);
              };
            }""")
            await prep.fill("1")
            initial = await page.locator("#elapsed-time").inner_text()
            await left.get_by_text("Start hold").click()
            await expect(left.get_by_text("Preparing · 0:01")).to_be_visible()
            await expect(left.get_by_text("Hold · 0:02")).to_be_visible()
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
            frozen = await clock.text_content()
            await page.reload()
            await expect(clock).to_have_text(frozen)
            await expect(page.locator("#elapsed-time")).not_to_have_text(initial)
            stale = await page.context.new_page()
            await stale.goto(page.url)
            await left.get_by_text("Resume hold").click()
            await expect(left.get_by_text("Pause hold")).to_be_visible()
            await stale.get_by_role("button", name="Resume hold").click()
            await expect(
                stale.get_by_text("The timer changed.", exact=False)
            ).to_be_visible()
            await page.get_by_text("Start timer").click()
            await expect(left.get_by_text("Resume hold")).to_be_visible()
            await right.get_by_text("Start hold").click()
            await expect(page.get_by_text("Resume timer")).to_be_visible()
            await page.get_by_role("button", name="Finish Workout").last.click()
            dialog = page.get_by_role("dialog")
            await expect(dialog).to_contain_text("Right")
            await expect(
                dialog.get_by_text("Record duration and finish")
            ).to_be_hidden()
            await dialog.get_by_role("button", name="Keep training").click()
            await left.get_by_text("Stop hold").click()
            seconds = left.locator("[name=duration_seconds]")
            await expect(seconds).to_have_value(re.compile("[1-9]\\d*"))
            assert int(await seconds.input_value()) >= 3
            await expect(left.get_by_text("Rest ·", exact=False)).to_be_hidden()
            await repeat_left_hold(stale)
            await page.get_by_text("Resume timer").click()
            await expect(clock).to_have_text("Stopped · 0:01")
            await expect(seconds).to_have_value("1")
            await repeat_left_hold(stale)
            await left.locator("[data-set-action]").click()
            await expect(left.get_by_role("status")).to_contain_text("Refresh")
            await page.reload()
            await expect(seconds).to_have_value("1")
            await expect(left.locator("[data-rest]")).to_be_hidden()
            await seconds.fill("7")
            await page.get_by_text("Resume timer").click()
            await expect(page.get_by_text("Pause timer")).to_be_visible()
            await expect(seconds).to_have_value("7")
            await repeat_left_hold(stale)
            await right.get_by_text("Resume hold").click()
            await expect(right.get_by_text("Pause hold")).to_be_visible()
            await expect(seconds).to_have_value("7")
            page.once("dialog", lambda dialog: dialog.dismiss())
            async with page.expect_event("dialog", timeout=3000) as review:
                await left.locator("[data-set-action]").click()
            assert "7 seconds" in (await review.value).message
            await expect(seconds).to_be_editable()
            await expect(left.locator("[data-rest]")).to_be_hidden()
            await seconds.fill("8")
            await left.locator("[name=weight_kg]").fill("12")
            await left.locator("[data-set-action]").dblclick()
            await expect(left.get_by_text("Rest ·", exact=False)).to_be_visible()
            await page.reload()
            await expect(left.get_by_text("Rest ·", exact=False)).to_be_visible()
            await expect(seconds).to_have_value("8")
            await expect(left.locator("[name=weight_kg]")).to_have_value("12.0")
            await expect(left.get_by_text("Partial")).to_be_visible()
            rest = left.locator("[data-rest]")
            await expect(rest).not_to_have_text("Rest · 0:30")
            await left.locator("[data-set-action]").click()
            await seconds.fill("9")
            await left.locator("[data-set-action]").click()
            await expect(left.get_by_text("Saved.")).to_be_visible()
            await page.reload()
            await expect(rest).to_be_visible()
            await expect(rest).not_to_have_text("Rest · 0:30")
            await expect(seconds).to_have_value("9")
            await page.get_by_role("button", name="Finish Workout").last.click()
            await dialog.get_by_text("Discard timer and finish").click()
            await expect(
                page.locator(".card-stack").get_by_text("9 seconds", exact=False)
            ).to_have_count(1)
        finally:
            await browser.close()
