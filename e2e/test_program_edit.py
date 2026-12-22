import json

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
    await expect(page.locator("#placements details[open]")).to_have_count(0)
    await page.get_by_role("button", name="Remove", exact=True).first.click()
    await expect(page.get_by_text("Saving archives removed workouts")).to_be_visible()
    await page.get_by_text("Schedule & recovery", exact=True).click()
    await page.get_by_label("Progression", exact=True).fill("Add one rep")
    await page.get_by_role("button", name="Save changes").click()
    await expect(page).to_have_url(response.url)
    await expect(page.get_by_role("heading", name="Heavy cycle")).to_be_visible()
    await page.locator("summary").filter(has_text="Progression").click()
    await expect(
        page.locator("details").get_by_text("Add one rep", exact=True)
    ).to_be_visible()
    await page.get_by_role("button", name="Progression").click()
    dialog = page.get_by_role("dialog")
    await dialog.get_by_role("textbox").fill("Add two reps")
    await dialog.get_by_role("button", name="Save progression").click()
    await expect(page.locator("main")).to_contain_text("Add two reps")
    await page.get_by_text("No rest delay").click()
    await dialog.get_by_label("Full days off").fill("2")
    await expect(dialog.get_by_role("status")).to_contain_text("Return")
    await page.keyboard.press("Escape")
    await expect(dialog).to_have_count(0)
    await page.get_by_role("link", name="Archived Workouts").click()
    await expect(page.get_by_role("link", name="Squat")).to_be_visible()
    await expect(page).to_have_url(response.url)
    await page.context.close()


@pytest.mark.parametrize("width", [390, 1280])
async def test_program_rotation_and_schedule(browser, browser_app, width):
    page = await signed_in_page(browser, browser_app, width)
    position = [{"exercise_id": browser_app["exercise_id"], "sets": "2", "reps": "8"}]
    placements = [
        {
            "name": "Lift",
            "positions": json.dumps([position, position]),
            "days": ["Monday", "Friday"],
        },
        {"name": "Lift", "positions": json.dumps([position])},
        {"name": "Mobility", "role": "supplementary"},
    ]
    response = await page.request.post(
        browser_app["base_url"] + "/programs",
        form={"name": "Weekly rotation", "placements": json.dumps(placements)},
    )
    await page.goto(response.url + "/edit")
    rows = page.locator("#placements .draft-row")
    await expect(rows.locator("small")).to_have_text(
        ["Regular · 2 exercises", "Regular · 1 exercise", "Supplementary · 0 exercises"]
    )
    await expect(rows.locator("[data-number]")).to_have_text(["01", "02", ""])
    if width == 1280:
        await expect(rows.last.locator(".placement-cover svg")).to_be_visible()
    await page.get_by_text("Schedule & recovery", exact=True).click()
    monday = page.get_by_label("Monday workout")
    friday = page.get_by_label("Friday workout")
    await expect(monday.locator("option")).to_have_text(
        ["Flexible", "1 · Lift", "2 · Lift"]
    )
    await expect(monday.locator("option:checked")).to_have_text("1 · Lift")
    await rows.first.get_by_role("button", name="Move down").press("Enter")
    second = rows.nth(1)
    summary = second.locator("summary")
    await expect(summary).to_be_focused()
    await expect(summary).to_contain_text("Regular · 2 exercises")
    await expect(monday.locator("option:checked")).to_have_text("2 · Lift")
    await second.get_by_role("button", name="Remove").click()
    undo = page.get_by_role("button", name="Undo removal")
    await expect(undo).to_be_focused()
    await expect(friday).to_have_value("")
    await monday.select_option(label="Lift")
    await undo.click()
    await expect(summary).to_be_focused()
    await expect(monday.locator("option:checked")).to_have_text("1 · Lift")
    await expect(friday.locator("option:checked")).to_have_text("2 · Lift")
    await summary.press("Space")
    await second.get_by_label("Program role").select_option("supplementary")
    await expect(summary).to_contain_text("Supplementary · 2 exercises")
    await expect(friday).to_have_value("")
    await expect(monday.locator("option:checked")).to_have_text("Lift")
    await page.get_by_role("button", name="Save changes").click()
    await expect(page).to_have_url(response.url)
    await page.get_by_role("link", name="Edit Program", exact=True).click()
    await expect(rows.locator("small")).to_have_text(
        [
            "Regular · 1 exercise",
            "Supplementary · 2 exercises",
            "Supplementary · 0 exercises",
        ]
    )
    await page.get_by_text("Schedule & recovery", exact=True).click()
    await expect(monday.locator("option:checked")).to_have_text("Lift")
    await expect(friday).to_have_value("")
