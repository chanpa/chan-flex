from pathlib import Path
import pytest
from playwright.async_api import async_playwright, expect

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.asyncio
async def test_rendered_set_row_saves_retries_and_shows_finish_winner():
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
            page = await browser.new_page()
            await page.set_content(
                """
                <p id="elapsed-time" data-started-at="2026-03-08T10:00:00Z"></p>
                <textarea id="mobile-session-notes"></textarea>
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
                    return { ok: reply.status >= 200 && reply.status < 300, status: reply.status, json: async () => reply.body };
                  };
                }"""
            )
            await page.add_script_tag(
                content=(ROOT / "app/frontend/static/active-session.js").read_text()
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
        finally:
            await browser.close()


@pytest.mark.asyncio
async def test_rendered_set_row_ignores_duplicate_click_while_save_is_pending():
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
            page = await browser.new_page()
            await page.set_content(
                """
                <p id="elapsed-time" data-started-at="2026-03-08T10:00:00Z"></p>
                <textarea id="mobile-session-notes"></textarea>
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
                      window.resolveSave = () => resolve({
                        ok: true,
                        status: 200,
                        json: async () => ({ ok: true, completed: true, weight_kg: 50, reps_completed: 8, notes: "" }),
                      });
                    });
                  };
                }"""
            )
            await page.add_script_tag(
                content=(ROOT / "app/frontend/static/active-session.js").read_text()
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
        finally:
            await browser.close()
