from pathlib import Path

import pytest
from browser_helpers import signed_in_page
from playwright.async_api import expect

pytestmark = pytest.mark.asyncio(loop_scope="session")

ROOT = Path(__file__).resolve().parents[1]


async def test_rendered_set_row_saves_retries_and_shows_finish_winner(browser):
    page = await browser.new_page()
    await page.set_content(
        """
                <p id="elapsed-time" data-started-at="2026-03-08T10:00:00Z"></p>
                <textarea id="session-notes"></textarea>
                <div id="exercise-list">
                  <section data-exercise-card>
                    <div class="set-row" data-set-url="/sessions/1/sets/2" data-set-number="1">
                      <input name="weight_kg" value="">
                      <input name="reps_completed" value="">
                      <input name="notes" value="">
                      <button type="button" data-set-action aria-label="Complete set 1">✓</button>
                      <p role="status"></p>
                    </div>
                  </section>
                </div>
                """
    )
    await page.evaluate(
        """() => {
                  const replies = [
                    { status: 200, body: { ok: true, completed: true, weight_kg: 50, reps_completed: 8, notes: "" } },
                    { status: 500, body: { detail: "temporary failure" } },
                    { status: 200, body: { ok: true, completed: true, weight_kg: 55, reps_completed: 9, notes: "retry" } },
                    { status: 409, body: { ok: false, completed: true, weight_kg: 55, reps_completed: 9, notes: "retry" } },
                  ];
                  window.fetch = async () => {
                    const reply = replies.shift();
                    return new Response(JSON.stringify(reply.body), { status: reply.status });
                  };
                }"""
    )
    await page.add_script_tag(
        type="module",
        content=(ROOT / "app/frontend/static/active-session.js").read_text(),
    )
    row = page.locator(".set-row")
    weight = row.locator('input[name="weight_kg"]')
    reps = row.locator('input[name="reps_completed"]')
    notes = row.locator('input[name="notes"]')
    status = row.get_by_role("status")
    action = row.get_by_role("button", name="Complete set 1")
    await weight.fill("50")
    await reps.fill("8")
    await action.click()
    await expect(status).to_have_text("Saved.")
    await expect(row.get_by_role("button", name="Edit set 1")).to_be_visible()
    await row.get_by_role("button", name="Edit set 1").click()
    await weight.fill("55")
    await reps.fill("9")
    await notes.fill("retry")
    await row.get_by_role("button", name="Save set 1").click()
    await expect(status).to_contain_text("Could not save")
    await expect(weight).to_have_value("55")
    await expect(reps).to_have_value("9")
    await expect(notes).to_have_value("retry")
    await row.get_by_role("button", name="Retry set 1").click()
    await expect(status).to_have_text("Saved.")
    await row.get_by_role("button", name="Edit set 1").click()
    await weight.fill("60")
    await reps.fill("10")
    await row.get_by_role("button", name="Save set 1").click()
    await expect(status).to_have_text("Session finished. Showing saved values.")
    await expect(weight).to_have_value("55")
    await expect(reps).to_have_value("9")
    await expect(notes).to_have_value("retry")
    await expect(weight).to_be_disabled()
    await expect(reps).to_be_disabled()
    await expect(notes).to_be_disabled()
    await expect(row.locator("[data-set-action]")).to_be_hidden()


async def test_rendered_set_row_ignores_duplicate_click_while_save_is_pending(browser):
    page = await browser.new_page()
    await page.set_content(
        """
                <p id="elapsed-time" data-started-at="2026-03-08T10:00:00Z"></p>
                <textarea id="session-notes"></textarea>
                <div id="exercise-list">
                  <section data-exercise-card>
                    <div class="set-row" data-set-url="/sessions/1/sets/2" data-set-number="1">
                      <input name="weight_kg" value="50">
                      <input name="reps_completed" value="8">
                      <input name="notes" value="">
                      <button type="button" data-set-action aria-label="Complete set 1">✓</button>
                      <p role="status"></p>
                    </div>
                  </section>
                </div>
                """
    )
    await page.evaluate(
        """() => {
                  window.saveRequests = 0;
                  window.fetch = () => {
                    window.saveRequests += 1;
                    return new Promise(resolve => {
                      window.resolveSave = () => resolve(new Response(JSON.stringify({
                        ok: true, completed: true, weight_kg: 50, reps_completed: 8, notes: "",
                      })));
                    });
                  };
                }"""
    )
    await page.add_script_tag(
        type="module",
        content=(ROOT / "app/frontend/static/active-session.js").read_text(),
    )
    row = page.locator(".set-row")
    action = row.get_by_role("button", name="Complete set 1")
    status = row.get_by_role("status")
    await action.click()
    await expect(status).to_have_text("Saving…")
    await action.click(force=True)
    assert await page.evaluate("window.saveRequests") == 1
    await expect(status).to_have_text("Saving…")
    await page.evaluate("window.resolveSave()")
    await expect(status).to_have_text("Saved.")


@pytest.mark.parametrize(
    ("width", "browser_app"),
    [(390, "fresh"), (1280, "upgraded")],
    indirect=["browser_app"],
)
async def test_training_options_and_resume(browser, browser_app, width):
    page = await signed_in_page(browser, browser_app, width)
    url = f"{browser_app['base_url']}/sessions/{browser_app['active_session_id']}"
    await page.goto(url)
    if width == 390:
        await expect(page.get_by_role("navigation", name="Main")).to_be_hidden()
    await expect(page.get_by_text("62 kg · 11 reps")).to_be_visible()
    await (
        page.get_by_text("Notes & discomfort", exact=True).filter(visible=True).click()
    )
    notes = page.locator(f"#notes-{browser_app['active_set_id']}")
    await expect(notes).to_have_accessible_name("Notes / RPE for set 1")
    await notes.fill("Warmup")
    await page.get_by_role("button", name="Workout options").click()
    await (
        page.get_by_role("dialog")
        .get_by_role("button", name="Switch to light mode")
        .click()
    )
    await page.keyboard.press("Escape")
    await expect(notes).to_have_value("Warmup")
    await page.get_by_role("button", name="Log set 1", exact=True).click()
    await expect(notes).to_be_disabled()
    await page.get_by_role("link", name="Minimize workout").click()
    await page.get_by_role("link", name="Resume").first.click()
    await page.reload()
    await expect(page).to_have_url(url)
    await expect(page.locator("html")).to_have_class("light")
    await expect(notes).to_have_value("Warmup")
    await expect(notes).to_be_disabled()
    await page.close()


async def test_review_unfinished_exercises_before_finishing(browser, browser_app):
    page = await signed_in_page(browser, browser_app, 390)
    await page.goto(
        f"{browser_app['base_url']}/sessions/{browser_app['active_session_id']}"
    )
    await page.locator("#finish-form button").click()
    dialog = page.get_by_role("dialog", name="Finish early?")
    pending = dialog.locator("[data-skipped]")
    await expect(pending.locator("summary")).to_contain_text(
        "2 exercises unfinished. An empty session won’t count toward your weekly goal."
    )
    await expect(pending.locator("p")).to_be_hidden()
    await pending.locator("summary").press("Enter")
    await expect(pending.locator("p")).to_be_visible()
    await expect(pending.locator("p")).to_contain_text("Playwright Back Squat (2)")
    await dialog.get_by_role("button", name="Keep training").click()
    await expect(page.get_by_role("button", name="Workout options")).to_be_visible()
    await page.close()


async def test_adjust_strength_and_rest(browser, browser_app):
    page = await signed_in_page(browser, browser_app, 390)
    await page.goto(
        f"{browser_app['base_url']}/sessions/{browser_app['active_session_id']}"
    )
    await page.get_by_role("button", name="Workout options").click()
    await page.get_by_role("button", name="Training preferences").click()
    await page.get_by_label("Weight increment").select_option(label="1.25 kg")
    await page.get_by_role("button", name="Save increment").click()
    await expect(page.get_by_text("Increment saved")).to_be_visible()
    await page.keyboard.press("Escape")
    await page.reload()
    weight = page.get_by_label("Weight · kg", exact=True).first
    increase = page.get_by_role("button", name="Increase weight").first
    await increase.click()
    await expect(weight).to_have_value("63.25")
    await weight.fill("22.1")
    await increase.click()
    await expect(weight).to_have_value("23.35")
    await page.get_by_role("button", name="Decrease reps").first.click()
    await expect(page.get_by_label("Reps", exact=True).first).to_have_value("10")
    await page.get_by_role("button", name="Log set 1").click()
    await expect(
        page.get_by_role("link", name="Playwright Back Squat", exact=True)
    ).to_be_in_viewport()
    await page.get_by_role("button", name="+30s").click()
    await page.reload()
    await expect(page.locator("#rest-actions").get_by_text("01:2")).to_be_visible()
    await page.get_by_role("button", name="Skip rest").click()
    await page.reload()
    await expect(page.get_by_role("button", name="Skip rest")).to_be_hidden()
    await page.close()


@pytest.mark.parametrize("browser_app", ["keyboard-order"], indirect=True)
async def test_move_unfinished_by_keyboard(browser, browser_app):
    page = await signed_in_page(browser, browser_app, 390)
    page.set_default_timeout(5000)
    await page.goto(
        f"{browser_app['base_url']}/sessions/{browser_app['active_session_id']}"
    )
    await page.get_by_role("button", name="Order", exact=True).press("Enter")
    await page.get_by_role("button", name="Reorder").press("Enter")
    async with page.expect_response("**/order"):
        await page.get_by_role("button", name="Move Playwright Back Squat up").press(
            "Enter"
        )
    await page.reload()
    await expect(
        page.get_by_role("link", name="Playwright Back Squat", exact=True)
    ).to_be_visible()
    await page.close()
