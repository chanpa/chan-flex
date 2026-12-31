import asyncio
from contextlib import asynccontextmanager

import pytest
from browser_helpers import jump_to, reorder_workout, signed_in_page, start_workout
from playwright.async_api import expect
from workout_helpers import expect_prescription, prepare_workout

pytestmark = pytest.mark.asyncio(loop_scope="session")

PRESS, CHOICE = "Barbell Bench Press", "Dumbbell Bench Press"
SQUAT, ROW, DONE = "Goblet Squat", "Barbell Row", "Deadlift"


@asynccontextmanager
async def session_to_reorder(browser, browser_app, name, *, row_sets=1, extra_rows=0):
    base = browser_app["base_url"]
    # Drag and response ordering tests start from the same five prescriptions.
    # The follow journey in test_exercise_alternatives exercises the editor.
    strength = dict(sets=1, reps=5, rest_seconds=90)
    positions = (
        {PRESS: strength, CHOICE: dict(strength, reps=8)},
        {SQUAT: strength},
        {ROW: dict(strength, sets=row_sets)},
        *({"Lat Pulldown": strength} for _ in range(extra_rows)),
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
    await queue.first.get_by_role("link").hover()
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


async def test_keyboard_moves_stay_in_view(browser, browser_app):
    async with session_to_reorder(browser, browser_app, "Long queue", extra_rows=9) as (
        page,
        _,
        orders,
        _,
    ):
        await page.set_viewport_size({"width": 390, "height": 450})
        await reorder_workout(page)
        down = page.get_by_role("button", name=f"Move {SQUAT} down")
        await down.focus()
        for _ in range(6):
            await page.keyboard.press("Enter")
            await resolve_order(page, await asyncio.wait_for(orders.get(), 5), 200)
            await expect(down).to_be_focused()
            await expect(down).to_be_in_viewport(ratio=1)


async def test_drag_unfinished_exercise_shows_drop_position(browser, browser_app):
    async with session_to_reorder(browser, browser_app, "Drag by name") as (
        page,
        cards,
        orders,
        _,
    ):
        await page.get_by_role("button", name="Order", exact=True).click()
        rows = page.locator("#session-order li")
        link = rows.get_by_role("link", name=f"Jump to {ROW}")
        await expect(link).not_to_have_css("cursor", "grab")
        await link.drag_to(rows.first)
        await page.get_by_role("button", name="Reorder").click()
        await expect(link).to_have_css("cursor", "grab")
        await rows.last.get_by_role("link").drag_to(rows.first)
        await expect(rows).to_contain_text(["Choose an exercise", SQUAT, ROW, DONE])
        assert orders.empty()
        accent = await page.locator("#reorder").evaluate(
            "el => getComputedStyle(el).color"
        )
        await rows.get_by_text(ROW).hover()
        await page.mouse.down()
        await rows.nth(1).hover()
        await expect(rows.nth(1)).to_have_css(
            "box-shadow", f"{accent} 0px 2px 0px 0px inset"
        )
        assert orders.empty()
        await page.mouse.up()
        await resolve_order(page, await asyncio.wait_for(orders.get(), 5), 200)
        await expect(rows.nth(1)).to_have_css("box-shadow", "none")
        await expect(rows).to_contain_text(["Choose an exercise", ROW, SQUAT, DONE])
        await page.reload()
        await expect(cards).to_contain_text([PRESS, ROW, SQUAT, DONE])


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
            await reorder_workout(view)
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


@pytest.mark.parametrize("final_status", [200, 409, pytest.param(None, id="cancel")])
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
        if final_status is None:
            await page.keyboard.press("Escape")
            await page.mouse.up()
            await expect(queue).to_contain_text(
                [SQUAT, ROW, "Choose an exercise", DONE]
            )
            assert orders.empty()
        else:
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
        await reorder_workout(page)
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


async def test_choice_during_drag_keeps_order_editable(browser, browser_app):
    async with session_to_reorder(browser, browser_app, "Choice during drag") as (
        page,
        cards,
        orders,
        _,
    ):
        choices = asyncio.Queue()
        await page.route("**/choose", choices.put_nowait)
        option = page.get_by_role("button", name=CHOICE)
        chosen_id = await option.get_attribute("value")
        await option.click()
        choice = await asyncio.wait_for(choices.get(), 5)
        await drag_first_past_third(cards, drop=False)
        await choice.continue_()
        await expect(cards.get_by_role("link", name=CHOICE)).to_have_count(1)
        await page.mouse.up()
        order = await asyncio.wait_for(orders.get(), 5)
        assert order.request.post_data_json["exercise_ids"][2] == chosen_id
        await resolve_order(page, order, 200)
        await expect(cards).to_contain_text([SQUAT, ROW, CHOICE, DONE])
        assert orders.empty()
        await page.get_by_role("button", name=f"Move {CHOICE} up").press("Enter")
        await resolve_order(page, await asyncio.wait_for(orders.get(), 5), 200)
        await page.reload()
        await expect(cards).to_contain_text([SQUAT, CHOICE, ROW, DONE])


async def test_queue_counts_both_sides_as_one_set(browser, browser_app):
    program, workout, cookie = prepare_workout(
        browser_app["database_url"],
        "Both sides",
        personal=True,
        positions=[{CHOICE: dict(sets=1, reps=8, side="separate")}],
    )
    base = browser_app["base_url"]
    page = await browser.new_page(viewport={"width": 390, "height": 844})
    await page.context.add_cookies([{"name": "session", "value": cookie, "url": base}])
    await page.goto(f"{base}/programs/{program}/workouts/{workout}")
    await start_workout(page.get_by_role("button", name="Start"))
    for side, count in (("left", 0), ("right", 1)):
        await page.get_by_role("button", name=f"Log set 1 · {side}").click()
        await expect(page.get_by_label(f"Go to set 1 {side}, completed")).to_have_count(
            1
        )
        for reload in (False, True):
            if reload:
                await page.reload()
            await page.get_by_role("button", name="Order", exact=True).click()
            await expect(page.locator("#session-order")).to_contain_text(
                f"{count} / 1 sets · Each side"
            )
            dialog = page.get_by_role("dialog", name="Exercise order")
            await expect(
                dialog.get_by_text("Select an exercise to jump to it.")
            ).to_be_visible()
            await expect(dialog.get_by_role("heading", name="Completed")).to_have_count(
                count
            )
            await expect(dialog.locator(".queue-complete a span svg")).to_have_count(
                count
            )
            await page.get_by_role("button", name="Close", exact=True).click()


@pytest.mark.parametrize("width", [390, 1280])
async def test_late_log_preserves_focus(browser, browser_app, width):
    page = await signed_in_page(browser, browser_app, width)
    await page.goto(
        f"{browser_app['base_url']}/sessions/{browser_app['active_session_id']}"
    )
    logs = asyncio.Queue()
    await page.route("**/sets/*/log", logs.put_nowait)
    await page.get_by_role("button", name="Log set 1").press("Enter")
    log = await asyncio.wait_for(logs.get(), 5)
    if width == 390:
        await page.get_by_role("button", name="Order", exact=True).click()
        target = page.get_by_role("link", name="Jump to Playwright Back Squat")
    else:
        target = page.get_by_role("button", name="Finish Workout")
    await target.focus()
    if width == 1280:
        await expect(target).to_be_disabled()
        await page.keyboard.press("Enter")
        await expect(page.locator("#session-end")).not_to_be_visible()
    await log.continue_()
    await expect(page.locator("#session-order li").last).to_contain_text("Bench Press")
    await expect(target).to_be_focused()
