import asyncio
from contextlib import asynccontextmanager

import pytest
from browser_helpers import jump_to, reorder_workout, start_workout
from playwright.async_api import expect
from workout_helpers import expect_prescription, prepare_workout

pytestmark = pytest.mark.asyncio(loop_scope="session")

PRESS, CHOICE = "Barbell Bench Press", "Dumbbell Bench Press"
SQUAT, ROW, DONE = "Goblet Squat", "Barbell Row", "Deadlift"


@asynccontextmanager
async def session_to_reorder(browser, browser_app, name, *, row_sets=1):
    base = browser_app["base_url"]
    # Drag and response ordering tests start from the same five prescriptions.
    # The follow journey in test_exercise_alternatives exercises the editor.
    strength = dict(sets=1, reps=5, rest_seconds=90)
    positions = (
        {PRESS: strength, CHOICE: dict(strength, reps=8)},
        {SQUAT: strength},
        {ROW: dict(strength, sets=row_sets)},
        {DONE: strength},
    )
    program, workout, cookie = prepare_workout(
        browser_app["database_url"], name, personal=True, positions=positions
    )
    plan = f"{base}/programs/{program}/workouts/{workout}"
    context = await browser.new_context(viewport={"width": 1280, "height": 2400})
    page = await context.new_page()
    page.set_default_timeout(5000)
    await page.context.add_cookies([{"name": "session", "value": cookie, "url": base}])
    await page.goto(plan)
    for exercise in (PRESS, CHOICE, SQUAT, ROW, DONE):
        await expect_prescription(page, exercise)
    await start_workout(page.get_by_role("button", name="Start"))
    cards = page.locator("[data-exercise-card]")
    await jump_to(cards.last)
    await page.get_by_role("button", name="Log set 1").click()
    await expect(cards.last).to_have_attribute("data-completed", "")
    orders = asyncio.Queue()
    await page.route("**/order", orders.put_nowait)
    yield page, cards, orders, plan


async def drag_first_past_third(cards, *, drop=True):
    if not await cards.page.get_by_role("dialog").is_visible():
        await reorder_workout(cards.page)
    queue = cards.page.locator("#session-order li")
    await expect(queue.first).to_have_css("transform", "none")
    await queue.first.get_by_title("Drag to reorder").hover()
    # The previous source can still be sliding into third place. A stale
    # bounding box would send this drag back onto the first card.
    third = queue.nth(2)
    await expect(third).to_have_css("transform", "none")
    target = await third.bounding_box()
    mouse = cards.page.mouse
    await mouse.down()
    await mouse.move(
        target["x"] + target["width"] / 2, target["y"] + target["height"] - 4
    )
    if drop:
        await mouse.up()


async def resolve_order(page, route, status):
    async with page.expect_response("**/order") as response:
        if status in (200, 422):
            await route.continue_()
        else:
            await route.fulfill(status=status)
    assert (await response.value).status == status


@pytest.mark.parametrize(
    "choice_timing,second_status",
    [("after second drag", 200), (None, 409), ("before second drag", 409)],
)
async def test_active_session_saves_rapid_moves_in_order(
    browser, browser_app, choice_timing, second_status
):
    name = f"Rapid moves {choice_timing} {second_status}"
    async with session_to_reorder(browser, browser_app, name) as (
        page,
        cards,
        orders,
        plan,
    ):
        squat = cards.filter(has_text=SQUAT)
        await jump_to(squat)
        await squat.get_by_text("Notes & discomfort").click()
        notes = squat.get_by_label("Notes / RPE for set 1")
        await notes.fill("Warm up")
        await drag_first_past_third(cards)
        first = await asyncio.wait_for(orders.get(), 5)
        response = await first.fetch()
        assert response.status == 200
        await expect(cards).to_contain_text([SQUAT, ROW, PRESS, DONE])

        async def accept_first():
            async with page.expect_response("**/order"):
                await first.fulfill(response=response)

        async def choose_press():
            await page.get_by_role("link", name="Jump to Choose an exercise").click()
            await page.get_by_role("button", name=CHOICE).click()
            await expect(cards.get_by_role("link", name=CHOICE)).to_have_count(1)

        if choice_timing == "before second drag":
            await choose_press()
            await accept_first()
        await drag_first_past_third(cards)
        await expect(cards).to_contain_text([ROW, CHOICE, SQUAT, DONE])
        if choice_timing != "before second drag":
            if choice_timing == "after second drag":
                await choose_press()
            assert orders.empty()
            await accept_first()

        second = await asyncio.wait_for(orders.get(), 5)
        await jump_to(squat)
        await notes.focus()
        await resolve_order(page, second, second_status)
        if second_status == 200:
            final = [ROW, CHOICE, SQUAT, DONE]
        else:
            await expect(page.locator("#exercise-order-status")).to_contain_text(
                "restored"
            )
            final = [SQUAT, ROW, CHOICE, DONE]

        await expect(notes).to_have_value("Warm up")
        await expect(notes).to_be_focused()
        fresh = await page.context.new_page()
        await fresh.goto(page.url)
        for view in (page, fresh):
            saved = view.locator("[data-exercise-card]")
            await expect(saved).to_have_count(4)
            await expect(saved).to_contain_text(final)
            await expect(saved.last).to_have_attribute("data-completed", "")
            await expect(
                view.locator("#session-order li").last.get_by_title("Drag to reorder")
            ).to_have_count(0)
            if choice_timing is not None:
                await expect(
                    saved.get_by_role("link", include_hidden=True, name=CHOICE)
                ).to_have_count(1)
                await expect(saved.locator("[data-pending-choice]")).to_have_count(0)
            else:
                await expect(
                    saved.get_by_role("button", include_hidden=True, name=PRESS)
                ).to_have_count(1)
                await expect(
                    saved.get_by_role("button", include_hidden=True, name=CHOICE)
                ).to_have_count(1)
        await page.reload()
        await expect(cards).to_contain_text(final)
        await fresh.goto(plan)
        await expect(fresh.locator("[data-workout-exercise-id]")).to_contain_text(
            [PRESS, CHOICE, SQUAT, ROW, DONE]
        )


@pytest.mark.parametrize("final_status", [200, 409])
async def test_rejection_during_drag_keeps_preview_until_drop(
    browser, browser_app, final_status
):
    name = f"Rejection during drag {final_status}"
    async with session_to_reorder(browser, browser_app, name) as (
        page,
        cards,
        orders,
        _,
    ):
        await drag_first_past_third(cards)
        first = await asyncio.wait_for(orders.get(), 5)
        await resolve_order(page, first, 200)
        confirmed = [SQUAT, ROW, PRESS, DONE]
        await expect(cards).to_contain_text(confirmed)

        await drag_first_past_third(cards)
        second = await asyncio.wait_for(orders.get(), 5)
        await expect(cards).to_contain_text([ROW, PRESS, SQUAT, DONE])

        await drag_first_past_third(cards, drop=False)
        queue = page.locator("#session-order li")
        preview = ["Choose an exercise", SQUAT, ROW, DONE]
        await expect(queue).to_contain_text(preview)
        await resolve_order(page, second, 409)
        await expect(queue.first).to_have_css("transform", "none")
        await expect(queue).to_contain_text(preview)
        await page.mouse.up()

        latest = await asyncio.wait_for(orders.get(), 5)
        await expect(queue).to_contain_text(preview)
        await resolve_order(page, latest, final_status)
        if final_status == 200:
            final = [PRESS, SQUAT, ROW, DONE]
        else:
            await expect(page.locator("#exercise-order-status")).to_contain_text(
                "restored"
            )
            final = confirmed
        await expect(cards).to_contain_text(final)
        await page.reload()
        await expect(cards).to_contain_text(final)


@pytest.mark.parametrize("stale", [False, True])
async def test_choice_and_completion_while_drag_and_first_set_replies_wait(
    browser, browser_app, stale
):
    async with session_to_reorder(
        browser, browser_app, f"Late replies {stale}", row_sets=2
    ) as (
        page,
        cards,
        orders,
        plan,
    ):
        squat = cards.filter(has_text=SQUAT)
        await jump_to(squat)
        await squat.get_by_text("Notes & discomfort").click()
        notes = squat.get_by_label("Notes / RPE for set 1")
        await notes.fill("Warm up")
        await drag_first_past_third(cards)
        drag = await asyncio.wait_for(orders.get(), 5)
        if not stale:
            accepted = await drag.fetch()
            assert accepted.status == 200
        await page.get_by_role("link", name="Jump to Choose an exercise").click()
        await page.get_by_role("button", name=CHOICE).click()
        await expect(cards.get_by_role("link", name=CHOICE)).to_have_count(1)
        row = cards.filter(has_text=ROW)
        logs = asyncio.Queue()
        await page.route("**/sets/*/log", logs.put_nowait, times=1)
        await jump_to(row)
        await page.get_by_role("button", name="Log set 1").click()
        first = await asyncio.wait_for(logs.get(), 5)
        saved = await first.fetch()
        assert saved.status == 200
        await page.get_by_role("button", name="Go to set 2").click()
        await page.get_by_role("button", name="Log set 2").click()
        await expect(row.get_by_label("Go to set 2, completed")).to_have_count(1)
        await expect(cards).to_contain_text([SQUAT, CHOICE, DONE, ROW])
        await expect(
            page.locator("#session-order li").last.get_by_title("Drag to reorder")
        ).to_have_count(0)
        await jump_to(squat)
        await notes.focus()
        if stale:
            await resolve_order(page, drag, 422)
        else:
            async with page.expect_response("**/order"):
                await drag.fulfill(response=accepted)
        await first.fulfill(response=saved)
        await expect(row.get_by_label("Go to set 1, completed")).to_have_count(1)
        final = [CHOICE, SQUAT, DONE, ROW] if stale else [SQUAT, CHOICE, DONE, ROW]
        await expect(cards).to_have_count(4)
        await expect(cards).to_contain_text(final)
        await expect(notes).to_be_focused()
        await expect(notes).to_have_value("Warm up")
        await expect(cards.locator("[data-pending-choice]")).to_have_count(0)
        await page.reload()
        await expect(cards).to_have_count(4)
        await expect(cards).to_contain_text(final)
        await page.goto(plan)
        await expect(page.locator("[data-workout-exercise-id]")).to_contain_text(
            [PRESS, CHOICE, SQUAT, ROW, DONE]
        )
