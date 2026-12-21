import pytest
from browser_helpers import jump_to, review_workout, start_workout
from playwright.async_api import expect
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.db.models import Exercise, WorkoutExercise

pytestmark = pytest.mark.asyncio(loop_scope="session")


@pytest.mark.parametrize("browser_app", ["fresh", "upgrade"], indirect=True)
async def test_confirm_resistance_after_three_holds(browser, browser_app, request):
    base = browser_app["base_url"]
    workout = browser_app["workout_id"]
    engine = create_engine(browser_app["database_url"])
    with Session(engine) as db:
        bench = db.scalar(
            select(Exercise).where(Exercise.name == "Playwright Bench Press")
        )
        hold = Exercise(
            name="Press Hold",
            strength_unit="seconds",
            category=bench.category,
            equipment=bench.equipment,
        )
        db.add(hold)
        db.flush()
        db.add(
            WorkoutExercise(
                workout_id=workout,
                exercise_id=hold.id,
                position=3,
                sets=1,
                reps=None,
                seconds=20,
                load_kg=4,
            )
        )
        db.commit()
    engine.dispose()
    page = await browser.new_page(
        viewport={
            "width": 390
            if request.node.callspec.params["browser_app"] == "fresh"
            else 1280,
            "height": 844,
        }
    )
    page.set_default_timeout(4000)
    await page.context.add_cookies(
        [dict(name="session", value=browser_app["session_cookie"], url=base)]
    )
    await page.goto(f"{base}/sessions/{browser_app['active_session_id']}")
    page.on("dialog", lambda dialog: dialog.accept())
    await review_workout(page)
    await page.get_by_role("button", name="Abandon").click()
    await expect(page).to_have_url(f"{base}/sessions")
    card = page.locator("[data-exercise-card]").filter(has_text="Press Hold")
    for attempt in range(4):
        await page.goto(
            f"{base}/programs/{browser_app['program_id']}/workouts/{workout}"
        )
        await start_workout(page.get_by_role("button", name="Start"))
        await jump_to(card)
        await expect(card).to_be_visible()
        if attempt == 3:
            break
        await expect(card.get_by_text("Review resistance")).to_have_count(0)
        await card.locator("[name=duration_seconds]").fill("22")
        await page.locator("#log-effort").click()
        await expect(card).to_have_attribute("data-completed", "")
        await jump_to(card)
        await expect(card.get_by_text("Saved.")).to_be_visible()
        await card.get_by_text("Notes & discomfort").click()
        await card.get_by_label("Private discomfort").select_option("0")
        await card.get_by_text("Save rating").click()
        await expect(card.get_by_text("Rating saved")).to_be_visible()
        await page.get_by_role("button", name="Finish Workout").last.click()
        await expect(page.get_by_text("Discomfort 0/10")).to_be_visible()
    active = page.url
    await page.goto(f"{base}/progress/exercises")
    await page.get_by_role("link", name="Press Hold").click()
    await expect(
        page.get_by_label("Exercise chart metric").locator("option")
    ).to_have_text(
        [
            "Total hold time",
            "Completed sets",
            "Longest hold",
            "Highest weight",
            "Highest weight at target",
        ]
    )
    await page.get_by_text("Review load", exact=True).click()
    placement = f"/programs/{browser_app['program_id']}/workouts/{workout}"
    await page.locator(f'a[href="{placement}/targets"]').click()
    await expect(page.get_by_text("Press Hold", exact=False).first).to_be_visible()
    await page.go_back()
    await page.get_by_role("button", name="Keep load").click()
    await expect(page.get_by_role("status")).to_have_text(
        "Your current targets are unchanged."
    )
    await page.goto(active)
    await jump_to(card)
    await card.get_by_text("Review resistance").click()
    weight = card.locator("[name=weight_kg]")
    await expect(weight).to_have_attribute("placeholder", "4.0")
    await card.get_by_label("Weight for empty sets").fill("5")
    await card.get_by_text("Confirm weight").click()
    await expect(weight).to_have_value("")
    await card.get_by_role("checkbox").check()
    await card.get_by_text("Confirm weight").click()
    await expect(weight).to_have_value("5")
    await page.reload()
    await expect(weight).to_have_value("")
    await expect(weight).to_have_attribute("placeholder", "4.0")
