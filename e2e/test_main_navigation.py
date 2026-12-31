import asyncio

import pytest
from browser_helpers import signed_in_page
from jinja2 import ChoiceLoader, DictLoader
from playwright.async_api import expect
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db.models import User
from app.frontend import templates

pytestmark = pytest.mark.asyncio(loop_scope="session")


@pytest.mark.parametrize("theme", ["light", "dark"])
async def test_landing_and_shell_layout(browser, browser_app, theme):
    name = "Alexandria" * 6 + " Example"
    engine = create_engine(browser_app["database_url"])
    with Session(engine) as db:
        db.query(User).filter_by(google_id="playwright-user").one().name = name
        db.commit()
    engine.dispose()

    visitor = await browser.new_page()
    member = await signed_in_page(browser, browser_app)
    await check_font_loading(visitor, browser_app["base_url"], theme)
    await check_font_loading(member, browser_app["base_url"], theme, name)


async def check_font_loading(page, base, theme, name=None):
    release = asyncio.Event()

    async def delay(route):
        await release.wait()
        await route.continue_()

    await page.route("**/*.{woff2,ttf}*", delay)
    await page.add_init_script(f"localStorage.setItem('theme', '{theme}')")
    try:
        await page.goto(base, wait_until="domcontentloaded")
        nav = page.get_by_role("navigation", name="Main")
        if name:
            await expect(
                page.get_by_role("heading", name=f"Ready, {name.split()[0]}?")
            ).to_be_visible()
            controls = [
                page.get_by_label(f"Account menu for {name}"),
                *await nav.get_by_role("link").all(),
            ]
            assert len(controls) == 6
        else:
            controls = [
                page.get_by_role("link", name="Sign In", exact=True),
                page.get_by_role("link", name="Sign in with Google"),
            ]
            await expect(controls[1]).to_be_visible()
            await expect(nav).to_have_count(0)
        await expect(page.locator("html")).to_have_css("color-scheme", theme)
        assert await page.evaluate("document.fonts.status") == "loading"
        await check_layout(page, controls, nav if name else None)
    finally:
        release.set()
    await page.evaluate("document.fonts.ready")
    await check_layout(page, controls, nav if name else None)


async def check_layout(page, controls, nav):
    for scale in (100, 150):
        await page.evaluate(
            "size => document.documentElement.style.fontSize = size", f"{scale}%"
        )
        for width in (390, 780, 781, 1280):
            await page.set_viewport_size({"width": width, "height": 844})
            assert await page.evaluate(
                "document.documentElement.scrollWidth <= innerWidth"
            ), (scale, width)
            for control in controls:
                await expect(control).to_be_in_viewport(ratio=1)
            if nav:
                bounds = await nav.bounding_box()
                if width <= 780:
                    assert bounds["y"] + bounds["height"] == 844
                else:
                    assert bounds["y"] < 80


DESTINATIONS = {
    "Dashboard": "/",
    "Library": "/programs",
    "Progress": "/progress",
    "Sessions": "/sessions",
    "Discover": "/discover/programs",
}


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [390, 1280])
async def test_main_navigation_propagation(
    browser, browser_app, theme, width, monkeypatch
):
    page = await signed_in_page(browser, browser_app, width)
    visitor = await browser.new_page(viewport={"width": width, "height": 844})
    for tab in (visitor, page):
        await tab.add_init_script(f"localStorage.setItem('theme', '{theme}')")
    base = browser_app["base_url"]
    nav = page.get_by_role("navigation", name="Main")
    requests = []

    def record(request):
        if request.is_navigation_request():
            requests.append(request.url)

    page.on("request", record)

    async def visit(changed=False):
        names = [name.lower() if changed else name for name in DESTINATIONS]

        async def check(active):
            await expect(nav.get_by_role("link")).to_have_text(
                names, use_inner_text=True
            )
            current = nav.locator('[aria-current="page"]')
            if active:
                await expect(current).to_have_attribute("href", DESTINATIONS[active])
            else:
                await expect(current).to_have_count(0)

        await visitor.goto(base)
        await expect(
            visitor.get_by_role("link", name="Sign in with Google")
        ).to_be_visible()
        await expect(visitor.get_by_role("navigation", name="Main")).to_have_count(0)

        await page.goto(base + "/settings")
        await check(None)
        await expect(page.locator("html")).to_have_css("color-scheme", theme)
        account = page.get_by_label("Account menu for Playwright User")
        mode = "dark" if theme == "light" else "light"
        switch = page.get_by_role("button", name=f"Switch to {mode} mode")
        await page.evaluate("document.fonts.ready")
        navigation = await nav.screenshot()
        unrelated = await account.screenshot(), await switch.screenshot()
        await account.press("Enter")
        await expect(page.get_by_role("button", name="Log out")).to_be_visible()
        await page.keyboard.press("Escape")
        await expect(account).to_be_focused()

        for label, (active, path) in zip(names, DESTINATIONS.items(), strict=True):
            requests.clear()
            await nav.get_by_role("link", name=label, exact=True).click()
            await expect(page).to_have_url(base + path)
            await check(active)
            assert requests == [base + path]

        assert (await page.goto(base + "/missing-page")).status == 404
        await check(None)
        placement = f"/programs/{browser_app['program_id']}/workouts/{browser_app['workout_id']}"
        workout = page.get_by_role("textbox", name="Workout name")
        exercise = page.get_by_role("textbox", name="Exercise name")

        async def open_destination(path, control):
            assert (await page.goto(base + path)).ok
            await expect(page).to_have_url(base + path)
            await expect(control).to_be_visible()

        for path, control in (
            ("/programs/new", page.get_by_role("textbox", name="Program name")),
            ("/workouts/new", workout),
            ("/exercises/new", exercise),
            (placement + "/targets", page.get_by_role("heading", name="Next targets")),
        ):
            await open_destination(path, control)
            if width == 390:
                await expect(nav).to_be_hidden()
            else:
                await check("Library")
        for path, control in (
            ("/workouts/new?nested=1", workout),
            ("/exercises/new?picker=1", exercise),
            (
                f"/sessions/{browser_app['active_session_id']}",
                page.get_by_role("button", name="Workout options"),
            ),
        ):
            await open_destination(path, control)
            await expect(nav).to_be_hidden()
        return navigation, unrelated

    baseline, controls = await visit()
    with monkeypatch.context() as patch:
        owner = "components/ui.html"
        loader = templates.env.loader
        source, _, _ = loader.get_source(templates.env, owner)
        probe = source.replace("{{ page|capitalize }}", "{{ page }}", 1)
        edited = ChoiceLoader([DictLoader({owner: probe}), loader])
        patch.setattr(templates, "env", templates.env.overlay(loader=edited))
        changed, unrelated = await visit(changed=True)
        assert changed != baseline
        assert unrelated == controls
    assert await visit() == (baseline, controls)


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [390, 1280])
async def test_sign_in_propagation(browser, browser_app, theme, width, monkeypatch):
    page = await browser.new_page(viewport={"width": width, "height": 844})
    await page.add_init_script(f"localStorage.setItem('theme','{theme}')")
    base = browser_app["base_url"]
    original = templates.env
    owner = "components/shell.html"
    source, _, _ = original.loader.get_source(original, owner)
    token = 'else "Sign In" }}'
    assert source.count(token) == 1
    loader = ChoiceLoader(
        [DictLoader({owner: source.replace(token, token + " ◆")}), original.loader]
    )
    changed = original.overlay(loader=loader)
    for phase in ("baseline", "edit", "restore"):
        suffix = " ◆" if phase == "edit" else ""
        monkeypatch.setattr(templates, "env", changed if suffix else original)
        for path, code, labels in (
            ("/", 200, ["Sign In", "Sign in with Google"]),
            ("/programs", 403, ["Sign In", "Sign In"]),
            ("/missing-page", 404, ["Sign In"]),
        ):
            assert (await page.goto(base + path)).status == code
            await expect(page.locator("html")).to_have_css("color-scheme", theme)
            await expect(page.get_by_role("navigation", name="Main")).to_have_count(0)
            links = page.locator('a[href="/auth/login"]')
            await expect(links).to_have_text([label + suffix for label in labels])
            for link in await links.all():
                await expect(link).to_be_visible()
            await expect(
                page.get_by_role("link", name="CHAN FLEX", exact=True)
            ).to_have_attribute("href", "/")
            if code == 403:
                await expect(
                    page.get_by_role("link", name="Go Home", exact=True)
                ).to_have_attribute("href", "/")
            if code == 404:
                await expect(
                    page.get_by_role("link", name="Browse Exercises", exact=True)
                ).to_have_attribute("href", "/discover/exercises")
