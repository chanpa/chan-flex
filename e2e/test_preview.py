import pytest
from browser_helpers import signed_in_page
from jinja2 import ChoiceLoader, DictLoader
from playwright.async_api import expect
from test_published_cards import publish

from app.frontend import templates

pytestmark = pytest.mark.asyncio(loop_scope="session")


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [390, 1280])
async def test_preview_propagation(browser, browser_app, theme, width, monkeypatch):
    page = await signed_in_page(browser, browser_app, width)
    await page.add_init_script(f"localStorage.setItem('theme', '{theme}')")
    page.set_default_timeout(4000)
    base = browser_app["base_url"]

    paths = []
    for collection in ("programs", "workouts", "exercises"):
        await publish(page, base, collection, f"Sample {collection}")
        discover = f"/discover/{collection}?source=official"
        await page.goto(base + discover)
        result = page.get_by_role("article").first
        await result.get_by_role("button", name="Bookmark").click()
        await expect(result.get_by_role("button", pressed=True)).to_be_visible()
        paths.extend([discover, f"/{collection}/saved", f"/{collection}/published"])

    async def compare(prefix=""):
        views = []
        for path in paths:
            await page.goto(base + path)
            await expect(page.locator("html")).to_have_css("color-scheme", theme)
            link = (
                page.get_by_role("link")
                .filter(has=page.get_by_role("heading", level=2))
                .first
            )
            name = (await link.get_by_role("heading").text_content()).strip()
            await link.press("Enter")
            dialog = page.get_by_role("dialog")
            await expect(dialog).to_be_visible()
            title = dialog.get_by_role("heading", level=1)
            await expect(title).to_have_text(prefix + name)
            await expect(title).to_be_visible()
            direct = page.url
            await page.keyboard.press("Escape")
            await expect(link).to_be_focused()
            await page.goto(direct)
            await expect(dialog).to_have_count(0)
            title = page.get_by_role("heading", level=1)
            await expect(title).to_have_text(prefix + name)
            await expect(title).to_be_visible()
            views.append((name, direct, await title.inner_text()))
        await page.goto(base + "/exercises")
        await page.get_by_role("link", name="Sample exercises").click()
        await expect(page.get_by_role("heading", level=1)).to_have_text(
            prefix + "Sample exercises"
        )

        await page.goto(base + "/programs/new")
        await page.get_by_role("button", name="Use template").click()
        await page.get_by_role("button", name="Preview Beginner 5×5").click()
        await expect(
            page.get_by_role("dialog").get_by_role("heading", level=1)
        ).to_have_text(prefix + "Beginner 5×5")
        await page.get_by_text("Workout 01", exact=True).click()
        nested = page.get_by_role("link", name="Goblet Squat", exact=True)
        await nested.press("Enter")
        await expect(
            page.get_by_role("dialog", name=prefix + "Goblet Squat")
        ).to_be_visible()
        await page.keyboard.press("Escape")
        await expect(nested).to_be_focused()
        return views

    baseline = await compare()
    owner = "components/preview_title.html"
    loader = templates.env.loader
    source, _, _ = loader.get_source(templates.env, owner)
    probe = source.replace("{{ name }}", "★ {{ name }}", 1)
    with monkeypatch.context() as patch:
        edited = ChoiceLoader([DictLoader({owner: probe}), loader])
        patch.setattr(templates, "env", templates.env.overlay(loader=edited))
        assert await compare("★ ") == [
            (name, url, "★ " + title) for name, url, title in baseline
        ]
    assert await compare() == baseline


@pytest.mark.parametrize("width", [390, 1280])
async def test_bookmark_round_trip(browser, browser_app, width):
    page = await signed_in_page(browser, browser_app, width)
    base = browser_app["base_url"]
    for collection in ("programs", "workouts", "exercises"):
        results = f"{base}/discover/{collection}?source=official"
        saved = f"{base}/{collection}/saved"
        await page.goto(results)
        card = page.get_by_role("article").first
        name = (await card.get_by_role("heading").text_content()).strip()
        toggle = card.get_by_role("button", name="Bookmark")
        await card.get_by_role("link").press("Enter")
        dialog = page.get_by_role("dialog")
        await dialog.get_by_role("button", name="Save", pressed=False).press("Enter")
        await expect(toggle).to_have_attribute("aria-pressed", "true")
        await page.reload()
        await expect(page.get_by_role("button", pressed=True)).to_be_visible()
        await page.goto(saved)
        link = page.get_by_role("link").filter(
            has=page.get_by_role("heading", name=name, exact=True)
        )
        await link.click()
        await dialog.get_by_role("button", pressed=True).click()
        if collection == "programs":
            await expect(
                page.get_by_role("button", name="Save Program")
            ).to_be_visible()
            await page.get_by_role("link", name="Saved", exact=True).click()
        await expect(page).to_have_url(saved)
        await page.reload()
        await expect(link).to_have_count(0)
        await page.goto(results)
        await expect(toggle).to_have_attribute("aria-pressed", "false")
        await card.get_by_role("link").press("Enter")
        await expect(
            dialog.get_by_role("button", name="Save", pressed=False)
        ).to_be_visible()
