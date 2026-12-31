from datetime import date

import pytest
from browser_helpers import signed_in_page
from jinja2 import ChoiceLoader, DictLoader
from playwright.async_api import expect
from test_published_cards import publish

from app.frontend import templates

pytestmark = pytest.mark.asyncio(loop_scope="session")


async def heading_pages(page, app):
    base = app["base_url"]
    program = f"/programs/{app['program_id']}"
    pages = {
        "/programs": "Library",
        "/discover": "Discover",
        "/sessions": "Sessions",
        "/progress": "Progress",
    }
    details = {
        program: "Library",
        f"{program}/workouts/{app['workout_id']}": "Library",
        f"/sessions/{app['current_session_id']}": "Sessions",
    }
    for collection, listing, save in [
        ("programs", "beginner-5x5", "Save Program"),
        ("workouts", "beginner-5x5-1", "Save for later"),
        ("exercises", app["exercise_id"], "Save Exercise"),
    ]:
        pages[f"/discover/{collection}"] = "Discover"
        pages[f"/progress/{collection}"] = "Progress"
        for view in ("", "/archived", "/saved", "/published"):
            path = (
                "/programs/mine"
                if collection == "programs" and not view
                else f"/{collection}{view}"
            )
            pages[path] = "Library"
        details[f"/discover/{collection}/{listing}?from_saved=true"] = "Library"
        await page.goto(f"{base}/discover/{collection}/{listing}")
        await expect(page.locator(".collection-heading")).to_have_count(0)
        await page.get_by_role("button", name=save, exact=True).click()
        name = f"Heading {collection}"
        await publish(page, base, collection, name)
        await page.goto(f"{base}/{collection}/published")
        card = page.get_by_role("link").filter(
            has=page.get_by_role("heading", name=name)
        )
        details[await card.get_attribute("href")] = "Library"
        if collection == "exercises":
            manage = page.get_by_role("link", name="Manage publication")
            details[await manage.get_attribute("href")] = "Library"
        if collection != "programs":
            await page.goto(f"{base}/{collection}")
            details[await page.get_by_role("link", name=name).get_attribute("href")] = (
                "Library"
            )
    pages.update(
        {
            "/programs/discover": "Discover",
            "/workouts/discover": "Discover",
            "/exercises/mine": "Library",
        }
    )
    details[program + "/workouts/archived"] = "Library"
    return pages, details


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [390, 1280])
async def test_collection_heading_actions(browser, browser_app, theme, width):
    page = await signed_in_page(browser, browser_app, width)
    await page.add_init_script(f"localStorage.setItem('theme', '{theme}')")
    base = browser_app["base_url"]
    heading = page.locator(".collection-heading")
    await page.goto(base + "/sessions")
    await expect(page.locator("html")).to_have_css("color-scheme", theme)
    progress = heading.get_by_role("link", name="Progress")
    await expect(progress).to_have_css("font-size", "14px")
    await expect(progress).to_have_css("font-weight", "700")
    await expect(progress).to_have_css("text-decoration-line", "none")
    await page.evaluate("document.fonts.ready")
    styles = "link => ({ ...getComputedStyle(link) })"
    original = await progress.evaluate(styles)
    await page.locator(".session-history").evaluate(
        "parent => parent.removeAttribute('class')"
    )
    assert await progress.evaluate(styles) == original

    for path, label in [
        ("/programs", "Create"),
        ("/discover/exercises", "New Exercise"),
    ]:
        await page.goto(base + path)
        action = heading.get_by_text(label, exact=True)
        await expect(action).to_have_css("align-items", "center")
        await expect(action).to_have_css("justify-content", "center")
        await expect(action).to_have_css("gap", "7px")
        await expect(action).to_have_css("white-space", "nowrap")


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [390, 1280])
async def test_collection_heading_propagation(
    browser, browser_app, theme, width, monkeypatch
):
    # A midnight rollover would wrap Yesterday and shift the body gradient.
    today = date.fromisoformat(browser_app["current_session_local_date"])
    monkeypatch.setattr("app.routes.sessions.local_today", lambda timezone: today)
    page = await signed_in_page(browser, browser_app, width)
    await page.add_init_script(f"localStorage.setItem('theme', '{theme}')")
    base = browser_app["base_url"]
    pages, details = await heading_pages(page, browser_app)
    heading = page.locator(".collection-heading")
    primary = page.get_by_role("heading", level=1)

    async def visit(suffix=""):
        await page.goto(base)
        await expect(page.locator("html")).to_have_css("color-scheme", theme)
        await page.evaluate("document.fonts.ready")
        dashboard = await primary.screenshot()
        headings = {}
        for path, section in (pages | details).items():
            assert (await page.goto(base + path)).ok, path
            await page.evaluate("document.fonts.ready")
            title = heading.locator(".progress-heading")
            assert await title.text_content() == section, path
            trail = heading.get_by_role("navigation", name="Breadcrumb")
            await expect(trail).to_be_visible()
            assert (section + suffix) in await trail.text_content(), path
            await expect(primary).to_be_visible()
            active = page.get_by_role("navigation", name="Main").locator(
                '[aria-current="page"]'
            )
            await expect(active).to_have_text(section)
            await expect(trail.locator('[aria-current="page"]')).to_be_visible()
            if path in details:
                subject = await trail.locator('[aria-current="page"]').text_content()
                await expect(primary).to_have_text(subject.strip())
                await expect(heading.get_by_role("heading")).to_have_count(0)
            else:
                await expect(primary).to_have_text(section)
            if (
                path.startswith(
                    ("/programs/", "/workouts/", "/exercises/", "/discover/")
                )
                and path in pages
                and not path.endswith("/discover")
            ):
                collection = (
                    path.split("/")[2] if section == "Discover" else path.split("/")[1]
                )
                await expect(
                    heading.get_by_role("link", name=f"New {collection[:-1].title()}")
                ).to_have_attribute("href", f"/{collection}/new")
            headings[path] = await heading.bounding_box(), await heading.screenshot()
            if path.endswith(("/published", "/saved")):
                card = (
                    page.get_by_role("link")
                    .filter(has=page.get_by_role("heading"))
                    .first
                )
                async with page.expect_response(
                    base + await card.get_attribute("href")
                ) as preview:
                    await card.press("Enter")
                response = await preview.value
                assert response.ok and f"Library{suffix}</a>" in await response.text()
                dialog = page.get_by_role("dialog")
                await expect(dialog).to_be_visible()
                await expect(dialog.locator(".progress-heading")).to_have_count(0)
                crumb = dialog.get_by_role("navigation", name="Breadcrumb")
                await expect(
                    crumb.get_by_role("link", name="Library" + suffix, exact=True)
                ).to_be_visible()
                if path.startswith("/workouts/"):
                    back = dialog.get_by_role(
                        "link", name="Back to " + path.split("/")[-1].title()
                    )
                    await expect(back).to_have_css("flex-shrink", "0")
                    await expect(back).to_have_css(
                        "font-size", "12px" if width == 390 else "14px"
                    )
                await page.keyboard.press("Escape")
                await expect(card).to_be_focused()
            if path.startswith("/progress"):
                for period in ("4W", "6M"):
                    async with page.expect_response(
                        lambda response: (
                            response.request.headers.get("hx-request") == "true"
                        )
                    ) as exchange:
                        await (
                            page.get_by_role("group", name="Period", exact=True)
                            .get_by_role("button", name=period)
                            .click()
                        )
                    response = await exchange.value
                    assert (
                        response.ok
                        and "collection-heading" not in await response.text()
                    )
                    await expect(page).to_have_url(response.url)
                    assert await heading.screenshot() == headings[path][1]
            if path == "/discover/programs":
                card = page.locator("article").first.get_by_role("heading")
                unrelated = await card.screenshot()
        return headings, (dashboard, unrelated)

    baseline, controls = await visit()
    owner = "components/collections.html"
    loader = templates.env.loader
    source, _, _ = loader.get_source(templates.env, owner)
    probe = source.replace("(section, root)", '(section ~ "!", root)', 1)
    with monkeypatch.context() as patch:
        edited = ChoiceLoader([DictLoader({owner: probe}), loader])
        patch.setattr(templates, "env", templates.env.overlay(loader=edited))
        changed, unrelated = await visit("!")
        assert unrelated == controls
        for path in baseline:
            assert changed[path][1] != baseline[path][1], path
    assert await visit() == (baseline, controls)


@pytest.mark.parametrize("width", [390, 1280])
async def test_collection_heading_keyboard(browser, browser_app, width):
    page = await signed_in_page(browser, browser_app, width)
    base = browser_app["base_url"]
    heading = page.locator(".collection-heading")

    async def activate(path, name):
        await page.goto(base + path)
        await page.evaluate("document.documentElement.style.fontSize = '150%'")
        links = heading.get_by_role("navigation").get_by_role("link")
        if await links.count():
            await links.last.focus()
        else:
            await page.locator("main").focus()
        await page.keyboard.press("Tab")
        action = heading.get_by_text(name, exact=True)
        await expect(action).to_be_in_viewport(ratio=1)
        await expect(heading.locator(":focus-visible")).to_contain_text(name)
        await page.keyboard.press("Enter")

    await activate("/programs", "Create")
    await expect(page.get_by_role("dialog", name="Create")).to_be_visible()
    await page.keyboard.press("Escape")
    await expect(heading.locator("summary")).to_be_focused()

    await activate("/discover/exercises?search=Bench", "New Exercise")
    await expect(page).to_have_url(base + "/exercises/new?search=Bench")
    program = f"/programs/{browser_app['program_id']}"
    await activate(program, "Edit Program")
    await expect(page).to_have_url(base + program + "/edit")
    workout = f"{program}/workouts/{browser_app['workout_id']}"
    await activate(workout, "Edit workout")
    await expect(page).to_have_url(base + workout + "/draft")
    await activate("/sessions", "Progress")
    await expect(page).to_have_url(base + "/progress")
    session = f"/sessions/{browser_app['current_session_id']}"
    await activate(session, "Back to Sessions")
    await expect(page).to_have_url(base + "/sessions")
    await publish(page, base, "exercises", "Test swim")
    await page.goto(base + "/exercises")
    path = await page.get_by_role("link", name="Test swim").get_attribute("href")
    await activate(path, "Edit Exercise")
    await expect(page.get_by_label("Description", exact=True)).to_be_visible()
