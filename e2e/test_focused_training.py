import pytest
from browser_helpers import signed_in_page
from playwright.async_api import expect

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
    await page.get_by_role("button", name="Use last").click()
    await expect(page.get_by_role("spinbutton", name="Weight · kg")).to_have_value("62")
    await expect(page.get_by_role("spinbutton", name="Reps")).to_have_value("11")
    await expect(page.get_by_role("button", name="Order", exact=True)).to_be_visible()
    await page.get_by_role("button", name="Order", exact=True).click()
    await page.get_by_role("link", name="Jump to Playwright Back Squat").click()
    await expect(page.get_by_role("button", name="Go to set 2")).to_be_visible()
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
    await page.close()


@pytest.mark.parametrize("browser_app", ["retry"], indirect=True)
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


@pytest.mark.parametrize("browser_app", ["all-logged"], indirect=True)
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
    await page.get_by_role("button", name="Review and finish").click()
    await expect(page.get_by_role("textbox", name="Session notes")).to_be_visible()
    await page.close()
