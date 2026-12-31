import asyncio

import pytest
from browser_helpers import signed_in_page, start_workout
from playwright.async_api import expect
from workout_helpers import prepare_workout

pytestmark = pytest.mark.asyncio(loop_scope="session")


@pytest.mark.parametrize("width", [390, 1280])
async def test_focused_training(browser, browser_app, width):
    page = await signed_in_page(browser, browser_app, width)
    await page.goto(
        f"{browser_app['base_url']}/sessions/{browser_app['active_session_id']}"
    )
    await expect(page.get_by_role("banner")).to_be_hidden()
    await expect(page.get_by_role("spinbutton", name="Weight · kg")).to_have_count(1)
    await expect(page.get_by_role("button", name="Log set 1")).to_be_in_viewport()
    await expect(page.get_by_label("Notes / RPE for set 1").first).to_be_hidden()
    comparison = page.locator(".set-comparison:visible")
    await expect(comparison).to_contain_text("62 kg · 11 reps")
    await expect(comparison).to_contain_text("Target 8 reps")
    await expect(comparison).to_contain_text("Consider a small weight increase")
    await page.get_by_role("button", name="Use last").click()
    await expect(page.get_by_role("spinbutton", name="Weight · kg")).to_have_value("62")
    await expect(page.get_by_role("spinbutton", name="Reps")).to_have_value("11")
    if width == 1280:
        reorder = page.get_by_role("button", name="Reorder", exact=True)
        await reorder.press("Enter")
        dialog = page.get_by_role("dialog", name="Exercise order")
        await expect(
            dialog.get_by_text("Applies to this session only.")
        ).to_be_visible()
        await expect(dialog.get_by_title("Drag to reorder").first).to_be_visible()
        await dialog.get_by_role("button", name="Done", exact=True).press("Enter")
        await expect(dialog).to_be_hidden()
        await expect(reorder).to_be_focused()
    await expect(page.get_by_role("button", name="Order", exact=True)).to_be_visible()
    await page.get_by_role("button", name="Order", exact=True).click()
    await page.get_by_role("link", name="Jump to Playwright Back Squat").click()
    await expect(page.get_by_role("button", name="Go to set 2")).to_be_visible()
    await page.close()


@pytest.mark.parametrize("width", [390, 1280])
async def test_first_workout_weight_suggestions(browser, browser_app, width):
    base = browser_app["base_url"]
    program, workout, cookie = prepare_workout(
        browser_app["database_url"],
        f"First press {width}",
        personal=True,
        positions=[{"Incline Dumbbell Press": dict(sets=3, reps=10, rest_seconds=120)}],
    )
    page = await browser.new_page(viewport={"width": width, "height": 844})
    await page.context.add_cookies([{"name": "session", "value": cookie, "url": base}])
    await page.goto(f"{base}/programs/{program}/workouts/{workout}")
    await start_workout(page.get_by_role("button", name="Start"))
    weight = page.get_by_role("spinbutton", name="Weight · kg")
    await expect(weight).to_have_attribute("placeholder", "—")
    await weight.fill("12.5")
    await page.get_by_role("button", name="Log set 1").click()
    await expect(weight).to_have_attribute("placeholder", "12.5")
    await page.get_by_role("button", name="Increase weight").click()
    await expect(weight).to_have_value("15")
    await page.get_by_role("button", name="Log set 2").click()
    await expect(weight).to_have_attribute("placeholder", "15")
    await weight.fill("20")
    await page.get_by_role("button", name="Undo").click()
    await expect(page.get_by_role("button", name="Log set 2")).to_be_visible()
    third = page.locator('[data-set-number="3"] [name=weight_kg]')
    await expect(third).to_have_attribute("placeholder", "12.5")
    await expect(third).to_have_value("20")
    await weight.fill("0")
    await page.get_by_role("button", name="Log set 2").click()
    await expect(third).to_have_attribute("placeholder", "0")
    await expect(third).to_have_value("20")
    await page.get_by_role("button", name="Go to set 2, completed").click()
    await page.get_by_role("button", name="Edit set 2").click()
    await weight.fill("15")
    await page.get_by_role("button", name="Save set 2").click()
    await expect(third).to_have_attribute("placeholder", "15")
    await expect(third).to_have_value("20")
    await page.reload()
    await expect(weight).to_have_attribute("placeholder", "15")
    await page.get_by_role("button", name="Log set 3").click()
    await expect(third).to_have_value("15")
    await page.close()


async def test_training_controls_load_without_external_scripts(browser, browser_app):
    page = await signed_in_page(browser, browser_app, 320)
    base = browser_app["base_url"]
    external = []

    async def local_only(route):
        if route.request.url.startswith(base + "/"):
            await route.continue_()
        else:
            external.append(route.request.url)
            await route.abort()

    await page.route("**/*", local_only)
    await page.goto(base + "/")
    await expect(
        page.get_by_role("navigation", name="Main").locator("svg").first
    ).to_be_visible()
    await page.goto(base + "/progress")
    assert await page.evaluate("typeof window.htmx?.ajax === 'function'")
    await page.goto(f"{base}/sessions/{browser_app['active_session_id']}")
    await page.get_by_role("button", name="Order", exact=True).click()
    reorder = page.get_by_role("button", name="Reorder", exact=True)
    await expect(reorder).to_have_css("white-space", "nowrap")
    await reorder.press("Enter")
    await expect(page.get_by_title("Drag to reorder").first).to_be_visible()
    assert await page.evaluate(
        "!!window.Sortable?.get(document.querySelector('#session-order'))"
    )
    assert not external
    await page.close()


async def test_correct_selected_set(browser, browser_app):
    page = await signed_in_page(browser, browser_app, 390)
    await page.goto(
        f"{browser_app['base_url']}/sessions/{browser_app['active_session_id']}"
    )
    await page.get_by_role("button", name="Order", exact=True).click()
    await page.get_by_role("link", name="Jump to Playwright Back Squat").click()
    await page.get_by_role("button", name="Go to set 2").click()
    await page.get_by_role("button", name="Log set 2").click()
    await expect(page.get_by_role("button", name="Log set 1")).to_be_visible()
    await page.get_by_role("button", name="Go to set 2, completed").click()
    await page.get_by_role("button", name="Edit set 2").click()
    await page.get_by_role("spinbutton", name="Reps").fill("13")
    await page.get_by_role("button", name="Save set 2").click()
    await expect(page.get_by_role("button", name="Edit set 2")).to_be_visible()
    await expect(page.get_by_role("spinbutton", name="Reps")).to_be_disabled()
    await page.reload()
    await page.get_by_role("button", name="Order", exact=True).click()
    await page.get_by_role("link", name="Jump to Playwright Back Squat").click()
    await page.get_by_role("button", name="Go to set 2, completed").click()
    await expect(page.get_by_role("spinbutton", name="Reps")).to_have_value("13")
    await page.locator("#finish-form button").click()
    partial = page.get_by_role("dialog", name="Finish early?")
    await expect(partial.locator("[data-skipped] summary")).to_contain_text(
        "unfinished. Skipped work stays out of your totals."
    )
    await expect(partial.locator("[data-results]")).to_have_text("1 saved result")
    await page.close()


async def test_retry_after_rejected_log(browser, browser_app):
    page = await signed_in_page(browser, browser_app, 390)
    await page.goto(
        f"{browser_app['base_url']}/sessions/{browser_app['active_session_id']}"
    )
    await page.route("**/log", lambda route: route.fulfill(status=503), times=1)
    await page.get_by_role("button", name="Log set 1").click()
    await expect(
        page.get_by_text("Could not save this set.", exact=False)
    ).to_be_visible()
    await page.get_by_role("button", name="Retry set 1").click()
    await expect(page.get_by_role("link", name="Playwright Back Squat")).to_be_visible()
    await page.close()


async def test_review_all_logged(browser, browser_app):
    page = await signed_in_page(browser, browser_app, 390)
    await page.goto(
        f"{browser_app['base_url']}/sessions/{browser_app['active_session_id']}"
    )
    await page.get_by_role("button", name="Log set 1").click()
    await expect(page.get_by_role("link", name="Playwright Back Squat")).to_be_visible()
    await page.get_by_role("button", name="Log set 1").click()
    await page.get_by_role("button", name="Log set 2").click()
    await expect(
        page.get_by_role("heading", name="All exercises logged")
    ).to_be_visible()
    await expect(page.locator("#exercise-list")).to_be_hidden()
    await expect(page.locator(".queue-home")).to_be_hidden()
    await expect(page.locator("#all-logged [data-total-sets]")).to_have_text("3")
    await page.set_viewport_size({"width": 390, "height": 620})
    await expect(page.get_by_role("button", name="Undo")).to_be_in_viewport()
    saved = page.locator("#last-result")
    await expect(saved).to_contain_text("Set 2 saved")
    original = await saved.inner_text()
    await page.get_by_label("Minimize workout").click()
    await page.get_by_role("link", name="Resume workout", exact=True).click()
    await expect(page.locator("#all-logged")).to_be_visible()
    await expect(page.get_by_role("button", name="Undo")).to_be_in_viewport()
    await expect(saved).to_have_text(original)
    await saved.click()
    correction = page.get_by_role("dialog", name="Edit set 2")
    await expect(correction).to_be_visible()
    await correction.get_by_role("spinbutton", name="Reps").fill("99")
    await page.keyboard.press("Escape")
    await expect(page.locator("#all-logged")).to_be_visible()

    review = page.get_by_role("button", name="Review Playwright Back Squat")
    await review.click()
    exercise = page.get_by_role("dialog", name="Playwright Back Squat")
    await expect(exercise.get_by_role("button", name="Edit set 2")).not_to_contain_text(
        "99"
    )
    await exercise.get_by_label("Discomfort · optional").select_option("3")
    await expect(exercise.get_by_text("Rating saved")).to_be_attached()
    await exercise.get_by_role("button", name="Edit set 1").click()
    correction = page.get_by_role("dialog", name="Edit set 1")
    await correction.get_by_role("spinbutton", name="Weight").fill("100")
    await correction.get_by_role("button", name="Increase weight").click()
    await expect(correction.get_by_role("spinbutton", name="Weight")).to_have_value(
        "102.5"
    )
    await correction.get_by_role("spinbutton", name="Reps").fill("7")
    await expect(correction.get_by_label("Discomfort · optional")).to_be_hidden()
    await correction.get_by_text("Notes & discomfort").click()
    await correction.get_by_label("Discomfort · optional").select_option("0")
    await correction.get_by_role("button", name="Save changes").click()
    await expect(correction).to_be_hidden()
    await expect(page.locator("#saved-bar")).to_be_hidden()
    await expect(page.locator("#exercise-list")).to_be_hidden()
    await expect(review).to_be_focused()
    await review.click()
    await expect(exercise.get_by_role("button", name="Edit set 1")).to_contain_text(
        "102.5 kg · 7 reps"
    )
    await expect(exercise.get_by_label("Discomfort · optional")).to_have_value("0")
    await exercise.get_by_role("button", name="Done", exact=True).click()
    volume = await page.locator("#all-logged [data-volume]").inner_text()
    await page.emulate_media(reduced_motion="reduce")
    await page.set_viewport_size({"width": 320, "height": 620})
    finish = page.locator("#log-effort")
    await expect(finish).to_have_text("Finish workout")
    await expect(finish).to_be_in_viewport(ratio=1)
    lines = await finish.evaluate(
        """button => {
            const label = document.createRange();
            label.selectNodeContents(button.lastChild);
            return label.getClientRects().length;
        }"""
    )
    assert lines == 1
    await finish.click()
    await expect(page.locator("#session-end [data-volume]")).to_have_text(volume)
    await expect(page.locator("#session-end")).to_contain_text("3 saved results")
    await expect(page.locator("#session-end [data-unsaved]")).to_be_empty()
    await expect(page.get_by_role("textbox", name="Session notes")).to_be_visible()
    dialog = page.get_by_role("dialog", name="Finish workout?")
    keep = await dialog.get_by_role("button", name="Keep training").bounding_box()
    submit = await dialog.get_by_role("button", name="Finish workout").bounding_box()
    assert keep["y"] + keep["height"] <= submit["y"]
    await page.close()


async def test_undo_reopens_final_set_and_keeps_sibling_draft(browser, browser_app):
    page = await signed_in_page(browser, browser_app, 390)
    await page.goto(
        f"{browser_app['base_url']}/sessions/{browser_app['active_session_id']}"
    )
    await page.get_by_role("button", name="Log set 1").click()
    await expect(page.get_by_role("link", name="Playwright Back Squat")).to_be_visible()
    await page.get_by_role("spinbutton", name="Reps").fill("14")
    await page.get_by_role("button", name="Log set 1").click()
    await expect(page.get_by_role("button", name="Log set 2")).to_be_visible()
    await page.get_by_role("spinbutton", name="Reps").fill("11")
    await page.get_by_role("button", name="Undo").click()
    await expect(page.get_by_role("spinbutton", name="Reps")).to_have_value("14")
    await page.get_by_role("button", name="Log set 1").click()
    await expect(page.get_by_role("spinbutton", name="Reps")).to_have_value("11")
    await page.get_by_role("button", name="Log set 2").click()
    await expect(
        page.get_by_role("heading", name="All exercises logged")
    ).to_be_visible()
    await page.reload()
    await expect(page.locator("#last-result")).to_contain_text("11 reps")
    pending = asyncio.Queue()
    await page.route("**/undo", pending.put_nowait, times=1)
    await page.get_by_role("button", name="Undo").click()
    undo = await asyncio.wait_for(pending.get(), timeout=10)
    try:
        await expect(page.locator("#finish-form button")).to_be_disabled()
    finally:
        await undo.continue_()
    await expect(page.get_by_role("button", name="Log set 2")).to_be_visible()
    await expect(page.locator("#finish-form button")).to_be_enabled()
    await expect(page.get_by_role("spinbutton", name="Reps")).to_have_value("11")
    await expect(page.locator("#rest-actions")).to_be_hidden()
    await page.reload()
    await expect(page.get_by_role("button", name="Log set 2")).to_be_visible()
    await expect(
        page.get_by_role("button", name="Go to set 1, completed")
    ).to_be_visible()
    await page.close()


async def test_finish_warns_about_draft_correction(browser, browser_app):
    page = await signed_in_page(browser, browser_app, 390)
    await page.goto(
        f"{browser_app['base_url']}/sessions/{browser_app['active_session_id']}"
    )
    await page.get_by_role("button", name="Log set 1").click()
    await expect(page.get_by_role("link", name="Playwright Back Squat")).to_be_visible()
    await page.get_by_role("button", name="Order", exact=True).click()
    await page.get_by_role("link", name="Jump to Playwright Bench Press").click()
    await page.get_by_role("button", name="Edit set 1").click()
    await page.get_by_role("spinbutton", name="Weight").fill("100")
    await page.locator("#finish-form button").click()
    await expect(page.get_by_role("alert")).to_contain_text("Unsaved values")
    await expect(page.locator("#session-end [data-volume]")).to_have_text("682 kg")
    await page.get_by_role("button", name="Keep training").click()
    await expect(page.get_by_role("spinbutton", name="Weight")).to_have_value("100")
    await page.close()


async def test_undo_rejects_late_rating_after_logging_again(browser, browser_app):
    page = await signed_in_page(browser, browser_app, 390)
    await page.goto(
        f"{browser_app['base_url']}/sessions/{browser_app['active_session_id']}"
    )
    await page.get_by_role("button", name="Log set 1").click()
    await expect(page.get_by_role("link", name="Playwright Back Squat")).to_be_visible()
    await page.get_by_role("button", name="Log set 1").click()
    await expect(page.get_by_role("button", name="Log set 2")).to_be_visible()
    notes = page.get_by_text("Notes & discomfort").filter(visible=True)
    await notes.click()
    rating = page.get_by_label("Private discomfort").filter(visible=True)
    await rating.select_option("7")
    pending = asyncio.Queue()
    await page.route("**/discomfort/**", pending.put_nowait, times=1)
    await page.get_by_role("button", name="Save rating").click()
    delayed_rating = await asyncio.wait_for(pending.get(), timeout=10)
    try:
        await expect(page.locator("#finish-form button")).to_be_disabled()
        await page.get_by_role("button", name="Undo").click()
        await page.get_by_role("button", name="Log set 1").click()
        await expect(page.get_by_role("button", name="Log set 2")).to_be_visible()
        await expect(rating).to_have_value("")
    finally:
        async with page.expect_response("**/discomfort/**") as response:
            await delayed_rating.continue_()
    assert (await response.value).status == 409
    await page.reload()
    await notes.click()
    await expect(rating).to_have_value("")
    await page.close()


@pytest.mark.parametrize(
    ("edit", "delay_request"),
    [
        pytest.param(False, False, id="late-result"),
        pytest.param(True, False, id="late-edit"),
        pytest.param(True, True, id="delayed-request"),
    ],
)
async def test_review_waits_for_prior_sets(browser, browser_app, edit, delay_request):
    page = await signed_in_page(browser, browser_app, 390)
    await page.goto(
        f"{browser_app['base_url']}/sessions/{browser_app['active_session_id']}"
    )
    await page.get_by_role("button", name="Log set 1").click()
    await expect(page.get_by_role("link", name="Playwright Back Squat")).to_be_visible()
    if edit:
        await page.get_by_role("button", name="Log set 1").click()
        await page.get_by_role("button", name="Go to set 1, completed").click()
        await page.get_by_role("button", name="Edit set 1").click()
    await page.get_by_role("spinbutton", name="Weight").fill("100")
    await page.get_by_role("spinbutton", name="Reps").fill("10")
    release = asyncio.Event()
    delayed = asyncio.Event()

    async def delay(route):
        if delay_request:
            delayed.set()
            await release.wait()
            await route.continue_()
        else:
            response = await route.fetch()
            delayed.set()
            await release.wait()
            await route.fulfill(response=response)

    await page.route("**/edit" if edit else "**/log", delay, times=1)
    await page.get_by_role("button", name="Save set 1" if edit else "Log set 1").click()
    finish = page.locator("#finish-form button")
    try:
        await asyncio.wait_for(delayed.wait(), timeout=10)
        await expect(finish).to_be_disabled()
        await page.get_by_role("button", name="Go to set 2").click()
        await page.get_by_role("button", name="Log set 2").click()
        await expect(page.locator('[data-set-number="2"]')).to_have_attribute(
            "data-completed", ""
        )
        await expect(page.locator("#all-logged")).to_be_hidden()
        await expect(finish).to_be_disabled()
    finally:
        release.set()
    await expect(page.locator("#all-logged [data-total-sets]")).to_have_text("3")
    await expect(page.locator("#all-logged [data-volume]")).to_have_text("1,682 kg")
    await expect(finish).to_be_enabled()
    await finish.click()
    await expect(page.locator("#session-end")).to_contain_text("3 saved results")
    await page.get_by_role("button", name="Keep training").click()
    if delay_request:
        # The correction reached the server last. It cancels the last log's Undo.
        await expect(page.locator("#saved-bar")).to_be_hidden()
    else:
        await expect(page.locator("#last-result")).to_be_visible()
        await expect(page.locator("#last-result")).to_contain_text("Set 2 saved")
    await page.close()


@pytest.mark.parametrize(
    ("action", "endpoint", "count"),
    [("Log set 1", "log", "2 saved results"), ("Undo", "undo", "1 saved result")],
)
async def test_discard_waits_for_saved_count(
    browser, browser_app, action, endpoint, count
):
    page = await signed_in_page(browser, browser_app, 390)
    await page.goto(
        f"{browser_app['base_url']}/sessions/{browser_app['active_session_id']}"
    )
    await page.get_by_role("button", name="Log set 1").click()
    await expect(page.get_by_role("link", name="Playwright Back Squat")).to_be_visible()
    if action == "Undo":
        await page.get_by_role("button", name="Log set 1").click()
        await expect(page.get_by_role("button", name="Log set 2")).to_be_visible()

    pending = asyncio.Queue()
    await page.route(f"**/{endpoint}", pending.put_nowait, times=1)
    await page.get_by_role("button", name=action).click()
    route = await asyncio.wait_for(pending.get(), timeout=10)
    response = await route.fetch()
    dialog = page.get_by_role("dialog")
    discard = dialog.get_by_role("button", name="Discard workout")
    try:
        assert response.ok
        await page.get_by_role("button", name="Workout options").click()
        await expect(discard).to_be_disabled()
    finally:
        await route.fulfill(response=response)
    await discard.click()
    await expect(dialog).to_contain_text(count)
    await dialog.get_by_role("button", name="Keep training").click()
    await page.close()


async def test_finished_session_replaces_stale_correction(browser, browser_app):
    page = await signed_in_page(browser, browser_app, 390)
    await page.goto(
        f"{browser_app['base_url']}/sessions/{browser_app['active_session_id']}"
    )
    await page.get_by_role("button", name="Log set 1").click()
    await expect(page.get_by_role("link", name="Playwright Back Squat")).to_be_visible()
    await page.get_by_text("Notes & discomfort").filter(visible=True).click()
    await (
        page.get_by_label("Private discomfort").filter(visible=True).select_option("8")
    )
    await page.get_by_role("button", name="Log set 1").click()
    await page.get_by_role("button", name="Log set 2").click()
    await page.get_by_role("button", name="Review Playwright Back Squat").click()
    review = page.locator("#result-review")
    await expect(review.get_by_role("button", name="Save rating")).to_be_visible()
    await review.get_by_role("button", name="Edit set 2").click()
    await expect(review.get_by_label("Discomfort · optional")).to_be_visible()
    await expect(review.get_by_role("alert")).to_contain_text("draft discomfort rating")
    await review.get_by_role("button", name="Save changes").click()
    await expect(review).to_be_hidden()
    await page.reload()
    await page.get_by_role("button", name="Review Playwright Back Squat").click()
    await expect(review.get_by_label("Discomfort · optional")).to_have_value("8")
    await review.get_by_role("button", name="Edit set 2").click()
    await review.get_by_role("spinbutton", name="Reps").fill("99")
    assert (await page.request.post(page.url + "/finish")).ok
    await review.get_by_role("button", name="Save changes").click()
    await expect(page.get_by_role("region", name="Session totals")).to_be_visible()
    await expect(page.locator(".report-exercise").last).to_contain_text("6 reps")
    await expect(page.locator(".report-exercise").last).not_to_contain_text("99 reps")
    await expect(page.locator("#correct-result")).to_have_count(0)

    await page.close()


async def test_review_rating_keyboard_and_retry(browser, browser_app):
    page = await signed_in_page(browser, browser_app, 390)
    await page.goto(
        f"{browser_app['base_url']}/sessions/{browser_app['active_session_id']}"
    )
    await page.get_by_role("button", name="Log set 1").click()
    await expect(page.get_by_role("link", name="Playwright Back Squat")).to_be_visible()
    await page.get_by_text("Notes & discomfort").filter(visible=True).click()
    await (
        page.get_by_label("Private discomfort").filter(visible=True).select_option("8")
    )
    await page.get_by_role("button", name="Log set 1").click()
    await page.get_by_role("button", name="Log set 2").click()
    opener = page.get_by_role("button", name="Review Playwright Back Squat")
    await opener.click()
    review = page.locator("#result-review")
    picker = review.get_by_label("Discomfort · optional")
    await expect(picker).to_have_value("8")
    await picker.select_option("")
    await expect(review.get_by_role("button", name="Save rating")).to_be_hidden()
    await page.keyboard.press("Escape")
    await page.keyboard.press("Enter")
    await expect(picker).to_have_value("")
    await picker.focus()
    for value in ("0", "1"):
        await page.keyboard.press("ArrowDown")
        await expect(picker).to_be_enabled()
        await expect(picker).to_have_value(value)
        await expect(picker).to_be_focused()

    await review.get_by_role("button", name="Edit set 2").click()
    await review.get_by_role("spinbutton", name="Reps").fill("9")
    await review.get_by_text("Notes & discomfort").click()
    await picker.select_option("7")
    await review.get_by_text("Notes & discomfort").click()
    await page.route(
        "**/discomfort/**", lambda route: route.fulfill(status=503), times=1
    )
    await review.get_by_role("button", name="Save changes").click()
    await expect(review.get_by_role("alert")).to_contain_text(
        "Result saved. Could not save rating"
    )
    await expect(picker).to_be_visible()
    await expect(review.get_by_role("spinbutton", name="Reps")).to_be_disabled()
    await picker.select_option("5")
    await page.route("**/edit", lambda route: route.fulfill(status=503))
    await review.get_by_role("button", name="Retry rating").click()
    await expect(review).to_be_hidden()
    await page.reload()
    await opener.click()
    await expect(review.get_by_role("button", name="Edit set 2")).to_contain_text(
        "9 reps"
    )
    await expect(picker).to_have_value("5")
    await page.close()


async def test_retry_last_result_correction(browser, browser_app):
    page = await signed_in_page(browser, browser_app, 390)
    await page.goto(
        f"{browser_app['base_url']}/sessions/{browser_app['active_session_id']}"
    )
    await page.get_by_role("button", name="Log set 1").click()
    await page.get_by_title("Edit last result").click()
    dialog = page.get_by_role("dialog", name="Edit set 1")
    await dialog.get_by_text("Notes & discomfort").click()
    fields = [
        ("Weight · kg", "70"),
        ("Reps", "9"),
        ("Notes / RPE for set 1", "Slow descent"),
    ]
    for label, value in fields:
        await dialog.get_by_label(label, exact=True).fill(value)
    await page.route("**/sets/*/edit", lambda route: route.abort(), times=1)
    await dialog.get_by_role("button", name="Save changes").press("Enter")
    await expect(dialog.get_by_role("alert")).to_contain_text("Could not save")
    for label, value in fields:
        field = dialog.get_by_label(label, exact=True)
        await expect(field).to_be_editable()
        await expect(field).to_have_value(value)
    await expect(dialog.get_by_role("button", name="Retry changes")).to_be_focused()
    await page.keyboard.press("Enter")
    await expect(dialog).to_be_hidden()
    await page.reload()
    await page.get_by_role("button", name="Order", exact=True).click()
    await page.get_by_role("link", name="Jump to Playwright Bench Press").click()
    await page.get_by_text("Notes & discomfort").filter(visible=True).click()
    for label, value in fields:
        await expect(
            page.get_by_label(label, exact=True).filter(visible=True)
        ).to_have_value(value)
    await page.close()
