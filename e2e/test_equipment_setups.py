import pytest
from playwright.async_api import async_playwright, expect


@pytest.mark.parametrize(
    "browser_app", ["fresh", "upgrade"], indirect=True, scope="module"
)
@pytest.mark.parametrize("width", [390, 1280])
@pytest.mark.parametrize(
    "setup,other", [("barbell", "dumbbell"), ("dumbbell", "barbell")]
)
async def test_discover_and_train_with_setup(browser_app, width, setup, other):
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
            page = await browser.new_page(viewport={"width": width, "height": 800})
            page.set_default_timeout(5000)
            base = browser_app["base_url"]
            await page.goto(base)
            await page.get_by_role("link", name="Sign in with Google").click()
            await page.goto(base + "/discover/programs")
            selector = page.locator('select[name="setup"]')
            await selector.select_option(setup)
            await page.get_by_label("Search Programs").fill("Full Body A/B")
            await page.get_by_role("button", name="Apply filters").click()
            filtered = page.url
            await page.get_by_role("link", name="Clear filters").click()
            await expect(selector).to_have_value("")
            await page.goto(filtered)
            await page.get_by_role("heading", name="Full Body A/B", exact=True).click()
            await expect(selector).to_have_value(setup)
            await (
                page.get_by_role("button", name="Follow Program", exact=True)
                .or_(page.get_by_role("button", name="Start fresh", exact=True))
                .click()
            )
            copy = page.url
            await expect(selector).to_have_value(setup)
            await page.get_by_role(
                "button", name="Start Full Body A · Squat and Bench", exact=True
            ).click()

            def bench(key):
                return page.get_by_role(
                    "link", name=key.capitalize() + " Bench Press", exact=True
                )

            await expect(bench(setup)).to_be_visible()
            cards = page.locator("[data-exercise-card]")
            before = await cards.evaluate_all("cards => cards.map(card => card.id)")
            assert await page.evaluate(
                "document.documentElement.scrollWidth <= window.innerWidth"
            )
            await page.get_by_role(
                "button", name=other.capitalize() + " Bench Press", exact=True
            ).click()
            await expect(bench(other)).to_be_visible()
            after = await cards.evaluate_all("cards => cards.map(card => card.id)")
            assert sum(a != b for a, b in zip(before, after, strict=True)) == 1
            await page.reload()
            assert (
                await cards.evaluate_all("cards => cards.map(card => card.id)") == after
            )
            await expect(bench(other)).to_be_visible()
            page.once("dialog", lambda dialog: dialog.accept())
            finish = page.locator(
                "button[form='finish-form']"
                if width < 640
                else "#finish-form button[type='submit']"
            )
            await finish.click()
            await expect(finish).to_have_count(0)
            await page.goto(copy)
            await page.get_by_role("button", name="Stop Following", exact=True).click()
        finally:
            await browser.close()


@pytest.mark.parametrize("width", [390, 1280])
async def test_setup_inventories(browser_app, width):
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
            page = await browser.new_page(viewport={"width": width, "height": 800})
            page.set_default_timeout(5000)
            base = browser_app["base_url"]
            await page.goto(base)
            await page.get_by_role("link", name="Sign in with Google").click()
            await page.goto(base + "/discover/programs")
            await page.get_by_text("What each setup includes").click()
            await expect(page.get_by_text("No dedicated equipment")).to_be_visible()
            await expect(
                page.get_by_text("Suitable band anchor", exact=False)
            ).to_be_visible()
            await expect(
                page.get_by_text("Seated calf raise machine", exact=False)
            ).to_be_visible()
            await expect(page.get_by_text("Cable station", exact=False)).to_be_visible()
            assert await page.evaluate(
                "document.documentElement.scrollWidth <= window.innerWidth"
            )
            await page.get_by_label("Equipment setup").select_option("full_gym")
            await page.get_by_label("Search Programs").fill("Full Body A/B")
            await page.get_by_role("button", name="Apply filters").click()
            await page.get_by_role("heading", name="Full Body A/B", exact=True).click()
            await expect(page.locator('select[name="setup"]')).to_have_value("full_gym")
            await page.get_by_text("What each setup includes").click()
            await expect(
                page.locator("dd").filter(has_text="Leg press")
            ).to_be_visible()
        finally:
            await browser.close()
