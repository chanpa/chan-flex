import pytest
from browser_helpers import jump_to, sign_in_locally, start_workout
from playwright.async_api import expect

pytestmark = pytest.mark.asyncio(loop_scope="session")


@pytest.mark.parametrize(
    "browser_app", ["fresh", "upgrade"], indirect=True, scope="module"
)
@pytest.mark.parametrize("width", [390, 1280])
@pytest.mark.parametrize(
    "setup,other", [("barbell", "dumbbell"), ("dumbbell", "barbell")]
)
async def test_discover_and_train_with_setup(browser, browser_app, width, setup, other):
    page = await browser.new_page(viewport={"width": width, "height": 800})
    page.set_default_timeout(5000)
    base = browser_app["base_url"]
    await sign_in_locally(page, base)
    await page.goto(base + "/discover/programs")
    await page.get_by_label("Search Programs").fill("Full Body A/B")
    await page.get_by_role("button", name="Filters", exact=True).click()
    selector = page.locator('select[name="setup"]')
    await selector.select_option(setup)
    await page.get_by_role("button", name="Apply filters").click()
    filtered = page.url
    await page.get_by_role("link", name="Clear filters").click()
    await expect(selector).to_have_value("")
    await page.goto(filtered)
    await page.get_by_role("heading", name="Full Body A/B", exact=True).click()
    await expect(page.get_by_label("Private setup")).to_have_value(setup)
    await (
        page.get_by_role("button", name="Follow Program", exact=True)
        .or_(page.get_by_role("button", name="Start fresh", exact=True))
        .click()
    )
    copy = page.url
    await expect(selector).to_have_value(setup)
    await page.get_by_role("link", name="Full Body A · Squat and Bench").click()
    await expect(
        page.get_by_text(f"Preferred choice · {setup.capitalize()} Bench Press")
    ).to_be_visible()
    await (
        page.get_by_role("navigation", name="Breadcrumb")
        .get_by_role("link", name="Full Body A/B")
        .click()
    )
    await start_workout(
        page.get_by_role(
            "button", name="Start Full Body A · Squat and Bench", exact=True
        )
    )

    def bench(key):
        return page.get_by_role(
            "link", name=key.capitalize() + " Bench Press", exact=True
        )

    cards = page.locator("[data-exercise-card]")
    press = cards.filter(has_text="Bench Press")
    await jump_to(press)
    await expect(bench(setup)).to_be_visible()
    before = await cards.evaluate_all("cards => cards.map(card => card.id)")
    assert await page.evaluate(
        "document.documentElement.scrollWidth <= window.innerWidth"
    )
    await press.locator(".switch-choice summary").filter(visible=True).click()
    await page.get_by_role(
        "button", name=other.capitalize() + " Bench Press", exact=True
    ).click()
    await expect(bench(other)).to_be_visible()
    after = await cards.evaluate_all("cards => cards.map(card => card.id)")
    assert sum(a != b for a, b in zip(before, after, strict=True)) == 1
    await page.reload()
    await jump_to(press)
    assert await cards.evaluate_all("cards => cards.map(card => card.id)") == after
    await expect(bench(other)).to_be_visible()
    page.once("dialog", lambda dialog: dialog.accept())
    finish = page.get_by_role("button", name="Finish Workout")
    await finish.click()
    await expect(finish).to_have_count(0)
    await page.goto(copy)
    await page.get_by_role("button", name="Stop Following", exact=True).click()


@pytest.mark.parametrize("width", [390, 1280])
async def test_setup_inventories(browser, browser_app, width):
    page = await browser.new_page(viewport={"width": width, "height": 800})
    page.set_default_timeout(5000)
    base = browser_app["base_url"]
    await sign_in_locally(page, base)
    await page.goto(base + "/discover/programs")
    await page.get_by_label("Search Programs").fill("Full Body A/B")
    await page.get_by_role("button", name="Filters", exact=True).click()
    await page.get_by_text("What each setup includes").click()
    await expect(page.get_by_text("No dedicated equipment")).to_be_visible()
    await expect(page.get_by_text("Suitable band anchor", exact=False)).to_be_visible()
    await expect(
        page.get_by_text("Seated calf raise machine", exact=False)
    ).to_be_visible()
    await expect(page.get_by_text("Cable station", exact=False)).to_be_visible()
    assert await page.evaluate(
        "document.documentElement.scrollWidth <= window.innerWidth"
    )
    await page.get_by_label("Equipment setup").select_option("full_gym")
    await page.get_by_role("button", name="Apply filters").click()
    await page.get_by_role("heading", name="Full Body A/B", exact=True).click()
    preview = page.get_by_role("dialog")
    await expect(preview.get_by_label("Private setup")).to_have_value("full_gym")
    await preview.get_by_text("What each setup includes").click()
    await expect(preview.locator("dd").filter(has_text="Leg press")).to_be_visible()
