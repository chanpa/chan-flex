import pytest
from browser_helpers import signed_in_page
from playwright.async_api import expect

pytestmark = pytest.mark.asyncio(loop_scope="session")


@pytest.mark.parametrize("width", [390, 1280])
async def test_edit_program(browser, browser_app, width):
    page = await signed_in_page(browser, browser_app, width)
    response = await page.request.post(
        browser_app["base_url"] + "/programs",
        form={"name": "New cycle", "placements": '[{"name":"Squat"},{"name":"Pull"}]'},
    )
    await page.goto(response.url)
    edit = page.get_by_role("link", name="Edit Program", exact=True)
    await edit.click()
    await page.get_by_label("Program Name").fill("Unsaved")
    await page.get_by_role("link", name="Cancel").click()
    await expect(page.get_by_role("heading", name="New cycle")).to_be_visible()
    await edit.click()
    await page.get_by_label("Program Name").fill("Heavy cycle")
    await page.get_by_role("button", name="Remove", exact=True).first.click()
    await page.get_by_text("Progression, equipment & recovery").click()
    await page.get_by_label("Progression", exact=True).fill("Add one rep")
    await page.get_by_role("button", name="Save changes").click()
    await expect(page).to_have_url(response.url)
    await expect(page.get_by_role("heading", name="Heavy cycle")).to_be_visible()
    await page.locator("summary").filter(has_text="Progression").click()
    await expect(
        page.locator("details").get_by_text("Add one rep", exact=True)
    ).to_be_visible()
    await page.get_by_role("button", name="Edit progression").click()
    dialog = page.get_by_role("dialog")
    await dialog.get_by_role("textbox").fill("Add two reps")
    await dialog.get_by_role("button", name="Save progression").click()
    await expect(page.locator("main")).to_contain_text("Add two reps")
    await page.get_by_text("Recommended rest days: 0").click()
    await dialog.get_by_label("Full days off").fill("2")
    await expect(dialog.get_by_role("status")).to_contain_text("Return")
    await page.keyboard.press("Escape")
    await expect(dialog).to_have_count(0)
    await page.get_by_role("link", name="Archived Workouts").click()
    await expect(page.get_by_role("link", name="Squat")).to_be_visible()
    await expect(page).to_have_url(response.url)
    await page.context.close()
