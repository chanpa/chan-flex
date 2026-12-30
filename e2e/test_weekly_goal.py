import re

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
    preferences = page.get_by_role("dialog", name="Training preferences")
    await preferences.get_by_label("Weekly session goal").select_option("1")
    await preferences.get_by_label("Weight increment").select_option("1250")
    await preferences.get_by_label("Hold countdown").select_option("10")
    await preferences.get_by_label("Sound and vibration cues").check()
    await preferences.get_by_role("button", name="Save preferences").click()
    await expect(page.get_by_text("Preferences updated")).to_be_visible()
    await expect(goal.get_by_title("Change weekly goal")).to_be_focused()
    await page.reload()
    await page.locator(".account-menu summary").click()
    account = page.get_by_role("dialog")
    await expect(account).to_contain_text("1 session per week · 1.25 kg steps")
    await expect(account.get_by_role("link", name="Saved Programs")).to_have_attribute(
        "href", "/programs/saved"
    )
    await account.get_by_text("Training preferences").click()
    await expect(preferences.get_by_label("Hold countdown")).to_have_value("10")
    await expect(preferences.get_by_label("Sound and vibration cues")).to_be_checked()
    await page.go_back()
    await expect(account.get_by_role("link", name="Saved Programs")).to_be_visible()
    await page.keyboard.press("Escape")
    await expect(page.locator(".account-menu summary")).to_be_focused()
    await expect(goal.get_by_title("Change weekly goal")).to_have_accessible_name(
        "1 of 1 sessions. Change weekly goal"
    )
    today = goal.get_by_role(
        "button",
        name=f"Today, {browser_app['current_session_local_label']}: 1 session, scheduled",
    )
    await expect(today.locator("svg.ui-icon")).to_be_visible()
    await today.press("Enter")
    dialog = page.get_by_role("dialog")
    await expect(dialog).to_contain_text("1 completed session")
    finished = dialog.locator(f'a[href="{session}"]')
    await expect(finished.locator(".history-photo")).to_be_visible()
    await expect(finished.locator("time")).to_have_text(re.compile(r"^\d{2}:\d{2}$"))
    await expect(finished.locator(":scope > svg")).to_be_visible()
    await expect(dialog.get_by_text("Weekly schedule")).to_be_visible()
    scheduled = dialog.locator(f'a[href="{workout}"]')
    await expect(scheduled).to_contain_text("Browser Test Program")
    await expect(scheduled.locator("svg")).to_have_count(2)
    await page.keyboard.press("Escape")
    await expect(today).to_be_focused()
    await expect(today).to_have_attribute("aria-pressed", "true")
    await today.click()
    await dialog.get_by_role("button", name="Close").click()
    await expect(today).to_be_focused()
    await today.click()
    await finished.click()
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


async def test_account_preferences_keep_settings_context(browser, browser_app):
    base = browser_app["base_url"]
    page = await signed_in_page(browser, browser_app, 320, height=568)
    await page.goto(base + "/settings")
    zone = page.get_by_label("Time zone")
    await zone.select_option("Asia/Tokyo")
    trigger = page.locator(".account-menu summary")
    await trigger.click()
    dialog = page.get_by_role("dialog")
    await dialog.get_by_role("link", name="Training preferences").click()
    goal = dialog.get_by_label("Weekly session goal")
    await goal.select_option("6")
    await dialog.get_by_label("Weight increment").evaluate(
        "field => field.add(new Option('Invalid', '999', false, true))"
    )
    save = dialog.get_by_role("button", name="Save preferences")
    await save.click()
    await expect(dialog.get_by_role("alert")).to_have_text(
        "Choose a listed weight increment."
    )
    await expect(goal).to_have_value("6")
    await dialog.get_by_label("Weight increment").select_option("500")
    await save.click()
    await expect(trigger).to_be_focused()
    await expect(zone).to_have_value("Asia/Tokyo")
    await expect(page.get_by_label("Weekly goal", exact=True)).to_have_value("6")
    await trigger.click()
    await expect(dialog).to_contain_text("6 sessions per week · 0.5 kg steps")
    await dialog.get_by_role("link", name="Saved Programs").click()
    await expect(page).to_have_url(base + "/programs/saved")
    await page.close()


@pytest.mark.parametrize("width", [390, 1280])
async def test_account_keyboard_and_saved_values(browser, browser_app, width):
    page = await signed_in_page(browser, browser_app, width)
    await page.goto(browser_app["base_url"])
    trigger = page.locator(".account-menu summary")
    dialog = page.get_by_role("dialog")
    edit = dialog.get_by_role("link", name="Training preferences")
    goal = dialog.get_by_label("Weekly session goal")
    save = dialog.get_by_role("button", name="Save preferences")

    await trigger.press("Enter")
    await expect(dialog.get_by_role("button", name="Close")).to_be_focused()
    await edit.press("Enter")
    await goal.select_option("7")
    await page.keyboard.press("Escape")
    await expect(edit).to_be_focused()
    await edit.press("Enter")
    await expect(goal).to_have_value("4")
    await goal.evaluate("field => field.add(new Option('Invalid', '8', false, true))")
    await save.press("Enter")
    await expect(dialog.get_by_role("alert")).to_contain_text("Choose a weekly goal")
    await page.keyboard.press("Escape")
    await expect(edit).to_be_focused()
    await edit.press("Enter")
    await expect(goal).to_have_value("4")

    # Submit different valid data to the real endpoint to distinguish the
    # committed values from the original form payload.
    async def change_submission(route):
        await route.continue_(
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            post_data="goal=6&grams=1250&seconds=10&cues=on",
        )

    await page.route("**/settings/preferences", change_submission, times=1)
    await save.press("Enter")
    await expect(trigger).to_be_focused()
    for reload in (False, True):
        if reload:
            await page.reload()
        await trigger.press("Enter")
        await expect(dialog).to_contain_text("6 sessions per week · 1.25 kg steps")
        await edit.press("Enter")
        await expect(goal).to_have_value("6")
        await expect(dialog.get_by_label("Weight increment")).to_have_value("1250")
        await expect(dialog.get_by_label("Hold countdown")).to_have_value("10")
        await expect(dialog.get_by_label("Sound and vibration cues")).to_be_checked()
        await page.keyboard.press("Escape")
        await expect(edit).to_be_focused()
        await page.keyboard.press("Escape")
        await expect(trigger).to_be_focused()
    await page.close()
