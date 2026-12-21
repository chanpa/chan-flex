import pytest
from browser_helpers import signed_in_page
from playwright.async_api import expect

pytestmark = pytest.mark.asyncio(loop_scope="session")


@pytest.mark.parametrize("width", [390, 1280])
@pytest.mark.parametrize("theme", ["light", "dark"])
async def test_weekly_goal_and_day_links(browser, browser_app, width, theme):
    base = browser_app["base_url"]
    page = await signed_in_page(browser, browser_app, width)
    await page.add_init_script(f"localStorage.setItem('theme', '{theme}')")
    program = f"/programs/{browser_app['program_id']}"
    workout = f"{program}/workouts/{browser_app['workout_id']}"
    session = f"/sessions/{browser_app['current_session_id']}"
    weekday = browser_app["current_session_local_label"].split(",")[0]
    saved = await page.request.post(
        base + program + "/schedule", form={weekday: browser_app["workout_id"]}
    )
    assert saved.ok
    await page.goto(base)
    goal = page.get_by_role("region", name="Weekly goal")
    await goal.get_by_title("Change weekly goal").click()
    await page.get_by_label("Weekly goal", exact=True).select_option("1")
    await page.get_by_role("button", name="Save weekly goal").click()
    await expect(goal.get_by_title("Change weekly goal")).to_have_accessible_name(
        "1 of 1 sessions. Change weekly goal"
    )
    today = goal.get_by_role(
        "button",
        name=f"Today, {browser_app['current_session_local_label']}: 1 session, scheduled",
    )
    await expect(today).to_contain_text("✓")
    await today.press("Enter")
    dialog = page.get_by_role("dialog")
    await expect(dialog.get_by_text("Weekly schedule")).to_be_visible()
    await expect(dialog.locator(f'a[href="{workout}"]')).to_be_visible()
    await page.keyboard.press("Escape")
    await expect(today).to_be_focused()
    await expect(today).to_have_attribute("aria-pressed", "true")
    await today.click()
    await dialog.get_by_role("button", name="Close").click()
    await expect(today).to_be_focused()
    await today.click()
    await dialog.locator(f'a[href="{session}"]').click()
    await expect(page).to_have_url(base + session)
    await page.go_back()
    await expect(dialog).to_be_visible()
    await page.go_back()
    await expect(dialog).to_be_hidden()
    await expect(today).to_be_focused()
    weeks = page.get_by_role("region", name="Weekly activity").get_by_role("listitem")
    await weeks.last.get_by_role("link").click()
    await expect(page.locator(f'#focused-sessions a[href="{session}"]')).to_be_visible()
    await page.go_back()
    await weeks.first.get_by_role("link").click()
    await expect(page.locator("#focused-sessions")).to_contain_text(
        "No qualifying sessions"
    )
    await page.close()
