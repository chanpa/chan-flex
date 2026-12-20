import os
import subprocess
import sys

from playwright.async_api import async_playwright, expect


async def test_filter_holds_and_check_anchor(browser_app):
    url = browser_app["database_url"].replace("sqlite:", "sqlite+aiosqlite:")
    subprocess.run(
        [sys.executable, "-m", "seed_catalog", "default"],
        env={**os.environ, "DATABASE_URL": url},
        check=True,
    )
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
            page = await browser.new_page(viewport={"width": 390, "height": 844})
            page.set_default_timeout(4000)
            base = browser_app["base_url"]
            await page.context.add_cookies(
                [dict(name="session", value=browser_app["session_cookie"], url=base)]
            )
            await page.goto(base + "/discover/exercises")
            await page.get_by_label("Isometric").check()
            await page.get_by_role("button", name="Filter").click()
            await page.get_by_role("link", name="Next").click()
            await expect(page.get_by_label("Isometric")).to_be_checked()
            await page.get_by_label("Body area").select_option(label="Knee")
            await page.get_by_label("Tendon target").select_option(label="Patellar")
            await page.locator("[name=equipment]").select_option("resistance_band")
            await page.get_by_role("button", name="Filter").click()
            await expect(page.locator("h2")).to_have_text(["Spanish Squat Hold"])
            await page.get_by_role("link", name="Clear", exact=True).click()
            await expect(page.get_by_label("Isometric")).not_to_be_checked()
            await page.go_back()
            await page.get_by_role("heading", name="Spanish Squat Hold").click()
            await expect(
                page.get_by_text("Suitable band anchor", exact=False)
            ).to_be_visible()
            await expect(
                page.get_by_text("load-rated anchor", exact=False)
            ).to_be_visible()
        finally:
            await browser.close()


async def test_new_hold_returns_to_library_without_discover_filters(browser_app):
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
            page = await browser.new_page(viewport={"width": 390, "height": 844})
            page.set_default_timeout(4000)
            base = browser_app["base_url"]
            await page.context.add_cookies(
                [dict(name="session", value=browser_app["session_cookie"], url=base)]
            )
            filters = (
                "?equipment=bodyweight&isometric=true&body_area=Knee&tendon=Patellar"
            )
            await page.goto(base + "/discover/exercises" + filters)
            await page.get_by_role("link", name="New Exercise").click()
            library = "/exercises?equipment=bodyweight"
            breadcrumb = page.get_by_role("navigation", name="Breadcrumb")
            await expect(
                breadcrumb.get_by_role("link", name="Exercises")
            ).to_have_attribute("href", library)
            await page.get_by_label("Exercise Name").fill("Personal Knee Hold")
            await page.locator("#strength_unit").select_option("seconds")
            await page.locator("select[name=category]").select_option("strength")
            await page.locator("select[name=equipment]").select_option("bodyweight")
            await page.locator('select[name$="[muscle]"]').first.select_option("quads")
            await page.get_by_role("button", name="Create Exercise").click()
            await expect(page).to_have_url(base + library)
            hold = page.get_by_role("heading", name="Personal Knee Hold")
            await expect(hold).to_be_visible()
            await page.goto(base + "/exercises" + filters)
            await expect(hold).to_be_visible()
            await expect(page.locator("#filter-form")).to_have_count(0)
            await page.get_by_role("link", name="Clear filters").click()
            await expect(page).to_have_url(base + "/exercises")
        finally:
            await browser.close()
