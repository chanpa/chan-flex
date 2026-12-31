import pytest
from browser_helpers import confirm_finish, discard_workout, jump_to, start_workout
from playwright.async_api import expect
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from ui_probe import build_probe

from app.db.models import Exercise, WorkoutExercise

pytestmark = pytest.mark.asyncio(loop_scope="session")


@pytest.fixture(scope="module")
def disclosure_style(tmp_path_factory):
    rule = (
        ".training-disclosure summary { display: flex; align-items: center; gap: 4px;"
    )
    return build_probe(
        tmp_path_factory, rule, rule.replace("4px", "13px"), "sessions.css"
    )


async def check_disclosures(page, card, disclosure_style):
    for theme in ("light", "dark"):
        await page.evaluate("theme => localStorage.setItem('theme', theme)", theme)
        for gap in ("4px", "13px", "4px"):
            if gap == "13px":
                await page.route(
                    "**/static/styles.css*",
                    lambda route: route.fulfill(
                        path=disclosure_style, headers={"cache-control": "no-store"}
                    ),
                )
            await page.reload()
            await expect(page.locator("html")).to_have_class(
                "light" if theme == "light" else ""
            )
            await jump_to(card)
            resistance = card.get_by_label("Review resistance", exact=True)
            await expect(resistance).to_have_css("gap", gap)
            await resistance.press("Enter")
            await expect(card.get_by_label("Weight for empty sets")).to_be_visible()
            await resistance.press("Enter")
            await expect(card.get_by_text("Notes & discomfort")).to_have_css(
                "gap", "8px"
            )
            await page.locator("#finish-form button").click()
            skipped = page.get_by_role("dialog").locator("summary")
            await expect(skipped).to_have_css("gap", gap)
            await skipped.press("Enter")
            await expect(page.get_by_role("dialog")).to_contain_text("Press Hold")
            await page.keyboard.press("Escape")
            if gap == "13px":
                await page.unroute("**/static/styles.css*")


@pytest.mark.parametrize("browser_app", ["fresh", "upgrade"], indirect=True)
async def test_confirm_resistance_after_three_holds(
    browser, browser_app, request, disclosure_style
):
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
    await discard_workout(page)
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
        await confirm_finish(page)
        await page.get_by_role("button", name="Show all", exact=True).click()
        await expect(page.get_by_text("Discomfort 0/10")).to_be_visible()
    await check_disclosures(page, card, disclosure_style)
    active = page.url
    await page.goto(f"{base}/progress/exercises")
    await page.get_by_role("button", name="Choose exercise").click()
    await page.get_by_role("dialog").get_by_role("button", name="Press Hold").click()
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
    review = page.get_by_text("Review load", exact=True)
    await expect(review.locator("svg")).to_be_visible()
    await review.click()
    placement = f"/programs/{browser_app['program_id']}/workouts/{workout}"
    await page.locator(f'a[href="{placement}/targets"]').click()
    dialog = page.get_by_role("dialog", name="Next targets")
    await expect(dialog.get_by_label("Press Hold Weight · kg")).to_have_value("4")
    await expect(dialog.get_by_label("Press Hold Seconds")).to_be_in_viewport()
    await expect(dialog.locator("details[open] summary")).to_contain_text("Press Hold")
    await page.go_back()
    await page.get_by_role("button", name="Keep load").click()
    await expect(page.locator("#load-status")).to_have_text(
        "Your current targets are unchanged."
    )
    await page.goto(active)
    await jump_to(card)
    review = card.get_by_label("Review resistance", exact=True)
    await expect(review).to_have_text("Review resistance")
    await expect(review.locator(".resistance-label")).to_have_css(
        "display", "none" if page.viewport_size["width"] == 390 else "inline"
    )
    await review.click()
    weight = card.locator("[name=weight_kg]")
    await expect(weight).to_have_attribute("placeholder", "4")
    await card.get_by_label("Weight for empty sets").fill("5")
    await card.get_by_text("Confirm weight").click()
    await expect(weight).to_have_value("")
    await card.get_by_role("checkbox").check()
    await card.get_by_text("Confirm weight").click()
    await expect(weight).to_have_value("5")
    await page.reload()
    await expect(weight).to_have_value("")
    await expect(weight).to_have_attribute("placeholder", "4")
