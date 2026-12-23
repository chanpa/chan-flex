from urllib.parse import urlencode

import pytest
from browser_helpers import signed_in_page
from playwright.async_api import expect

pytestmark = pytest.mark.asyncio(loop_scope="session")


async def publish(page, base, collection, name):
    create = f"{base}/{collection}"
    if collection == "exercises":
        await page.request.post(
            create,
            form={
                "name": name,
                "exercise_type": "cardio",
                "activity_type": "swimming",
                "instructions": "Gentle kick",
            },
        )
        [exercise] = await (
            await page.request.get(create + "/search", params={"q": name})
        ).json()
        await page.goto(f"{create}/{exercise['id']}")
    else:
        source = await page.request.post(create, form={"name": name})
        await page.goto(source.url + "/publish")
    await page.get_by_label("Public author name").fill("Test Coach")
    if collection == "programs":
        await page.get_by_label("Strength").check()
        await page.get_by_label("Experience").select_option("beginner")
        await page.get_by_label("Sessions per week").fill("3")
    else:
        await page.get_by_role("button", name="Preview publication").click()
    confirm = "Publish Exercise" if collection == "exercises" else "Confirm publication"
    await page.get_by_role("button", name=confirm).click()


@pytest.mark.parametrize("collection", ["programs", "workouts", "exercises"])
@pytest.mark.parametrize("width", [390, 1280])
async def test_published_card_opens_listing_or_management(
    browser, browser_app, collection, width
):
    page = await signed_in_page(browser, browser_app, width)
    base = browser_app["base_url"]
    name = f"Swim & stretch {width}"
    await publish(page, base, collection, name)
    results = f"{base}/{collection}/published?" + urlencode({"search": name})
    await page.goto(results)
    heading = page.get_by_role("heading", name=name, exact=True)
    row = page.locator(".library-grid > *").filter(has=heading)
    card = row.get_by_role("link").filter(has=heading)
    await expect(card.locator(".tile-launch svg")).to_be_visible(timeout=1500)
    await card.press("Enter")
    preview = page.get_by_role("dialog", name=name)
    await expect(preview.get_by_role("link", name="Open your")).to_be_visible()
    await expect(preview.locator(".progress-heading")).to_have_count(0)
    await page.keyboard.press("Escape")
    await expect(card).to_be_focused()
    await page.get_by_role("button", name="List view").click()
    await card.click()
    await (
        preview.get_by_role("navigation", name="Breadcrumb")
        .get_by_role("link", name="Published")
        .click()
    )
    await expect(page.get_by_role("searchbox")).to_have_value(name)
    await expect(card).to_be_focused()
    await expect(page.get_by_role("button", name="List view")).to_have_attribute(
        "aria-pressed", "true"
    )
    await card.click()
    await expect(preview).to_be_visible()
    await page.reload()
    await expect(page.locator(".progress-heading")).to_have_text("Library")
    await (
        page.get_by_role("navigation", name="Breadcrumb")
        .get_by_role("link", name="Published")
        .click()
    )
    await expect(card).to_be_focused()

    action = "Review and republish"
    if collection == "exercises":
        action = "Manage publication"
        await row.get_by_role("link", name=action).click()
    await page.get_by_role("button", name="Withdraw").click()
    management = row.get_by_role("link", name=action)
    await management.press("Enter")
    await page.go_back()
    await expect(management).to_be_focused()
    await card.press("Enter")
    await page.go_back()
    await expect(card).to_be_focused()
    await page.goto(results)
    href = await management.get_attribute("href")
    await expect(card).to_have_attribute("href", href)
    await expect(card).to_contain_text("Withdrawn")
    await card.press("Enter")
    await expect(page).to_have_url(base + href)
    await (
        page.get_by_role("navigation", name="Breadcrumb")
        .get_by_role("link", name="Published")
        .click()
    )
    await expect(page.get_by_role("searchbox")).to_have_value(name)
    await expect(card).to_be_focused()
