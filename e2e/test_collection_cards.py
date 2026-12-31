import pytest
from browser_helpers import sign_in_locally, signed_in_page
from jinja2 import ChoiceLoader, DictLoader
from playwright.async_api import expect
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from test_published_cards import publish
from ui_probe import build_probe, check_credits
from ui_probe import credit_probe as credit_probe

from app.db.models import Exercise, User
from app.frontend import templates

pytestmark = pytest.mark.asyncio(loop_scope="session")


async def prepare_collections(author, reader, app):
    base = app["base_url"]
    await sign_in_locally(reader, base)
    for collection, listing, save in [
        ("programs", "beginner-5x5", "Save Program"),
        ("workouts", "beginner-5x5-1", "Save for later"),
        ("exercises", app["exercise_id"], "Save Exercise"),
    ]:
        library = f"{base}/{collection}"
        retired = f"Retired {collection}"
        await publish(author, base, collection, retired)
        await author.goto(library + "/published")
        card = author.get_by_role("link").filter(
            has=author.get_by_role("heading", name=retired)
        )
        public = (await card.get_attribute("href")).split("?")[0]
        for path in (public, f"/discover/{collection}/{listing}"):
            await reader.goto(base + path)
            await reader.get_by_role("button", name=save, exact=True).click()
        if collection == "exercises":
            await author.get_by_role("link", name="Manage publication").click()
        await author.get_by_role("button", name="Withdraw").click()
        await author.goto(library + ("/mine" if collection == "programs" else ""))
        private = author.get_by_role("link", name=retired)
        assert (
            await author.request.post(
                base + await private.get_attribute("href") + "/archive"
            )
        ).ok
        await publish(author, base, collection, f"Current {collection}")

    engine = create_engine(app["database_url"])
    with Session(engine) as db:
        owner = db.query(User).filter_by(google_id="playwright-user").one()
        for index in range(14):
            db.add(Exercise(name=f"Shared swim {index:02}"))
            db.add(
                Exercise(
                    name=f"Private swim {index:02}",
                    created_by=owner.id,
                    is_shared=False,
                )
            )
        db.commit()
    engine.dispose()


async def reveal_exercises(page, headings, prefix, shared):
    more = page.get_by_role("button", name="Show more")
    await expect(headings).to_have_count(12)
    url = page.url + "&offset=12&limit=12"
    await page.route(url, lambda route: route.fulfill(status=503), times=1)
    await more.press("Enter")
    retry = page.get_by_role("button", name="Could not load results · Try again")
    await expect(retry).to_be_visible()
    await expect(headings).to_have_count(12)
    async with page.expect_response(url) as exchange:
        await retry.press("Enter")
    response = await exchange.value
    assert response.ok
    html = await response.text()
    batch = [f"{prefix}{'Shared' if shared else 'Private'} swim {i}" for i in (12, 13)]
    for name in batch:
        assert name in html
    await expect(headings).to_have_count(14)
    assert (await headings.all_inner_texts())[12:] == batch
    await expect(page.get_by_role("link", name=batch[0])).to_be_focused()
    await expect(more).to_have_count(0)


async def appearance(elements):
    return await elements.evaluate_all("""elements => elements.map(el => {
        const {font, visibility, opacity} = getComputedStyle(el);
        const {width, height} = el.getBoundingClientRect();
        return {title: el.innerText, font, visibility, opacity, width, height};
    })""")


async def visit(page, url, prefix, styled):
    await page.goto(url)
    headings = page.locator(".library-grid, #catalog").get_by_role("heading", level=2)
    if "search=" in url:
        await reveal_exercises(page, headings, prefix, "/discover" in url)
    else:
        more = page.get_by_role("button", name="Show more")
        while await more.is_visible():
            before = await headings.count()
            await more.press("Enter")
            assert await headings.count() > before, url

    if url.endswith("/saved"):
        await expect(page.get_by_text("Unavailable", exact=True)).to_be_visible()
        await expect(headings).to_have_count(
            1 if url.endswith("/programs/saved") else 2
        )
        if url.endswith("/programs/saved"):
            await expect(
                page.get_by_text("Retired programs", exact=True)
            ).to_be_visible()
        else:
            assert any("Retired" in name for name in await headings.all_inner_texts())
    if url.endswith("/published"):
        await expect(page.get_by_text("Withdrawn", exact=True)).to_be_visible()
        await expect(headings).to_have_count(2)

    controls = page.locator("main h1, main > h2, [data-unavailable] strong")
    await expect(controls.first).to_be_visible()
    await page.evaluate("document.fonts.ready")
    layouts = {}
    for mode in ("Grid", "List"):
        button = page.get_by_role("button", name=f"{mode} view")
        await button.press("Enter")
        await expect(button).to_have_attribute("aria-pressed", "true")
        await check_credits(page, styled, tile=True, compact=mode == "List")
        cards = await appearance(headings)
        assert cards, url
        for card in cards:
            title = card["title"]
            assert title.startswith(prefix) and title != prefix, (url, mode, title)
            assert card["visibility"] == "visible" and card["opacity"] == "1"
            assert card["width"] > 0 and card["height"] > 0
        layouts[mode] = cards, await appearance(controls)
    grid, _ = layouts["Grid"]
    compact, _ = layouts["List"]
    for large, small in zip(grid, compact, strict=True):
        assert large["title"] == small["title"] and large["font"] != small["font"], url
    return layouts


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [390, 1280])
async def test_collection_card_propagation(
    browser, browser_app, theme, width, monkeypatch, outlined_credits
):
    author = await signed_in_page(browser, browser_app, width)
    reader = await browser.new_page(viewport={"width": width, "height": 844})
    for page in (author, reader):
        page.set_default_timeout(4000)
        await page.add_init_script(f"localStorage.setItem('theme', '{theme}')")
    await prepare_collections(author, reader, browser_app)
    base = browser_app["base_url"]
    pages = {"/discover": author}
    for collection in ("programs", "workouts", "exercises"):
        pages[f"/{collection}/published"] = author
        pages[f"/{collection}/saved"] = reader
        pages[f"/{collection}/archived"] = author
        query = "?search=swim" if collection == "exercises" else ""
        path = "/programs/mine" if collection == "programs" else f"/{collection}"
        pages[path + query] = author
        pages[f"/discover/{collection}{query}"] = author

    async def compare(prefix="", *, styled=False):
        views = {}
        for path, page in pages.items():
            views[path] = await visit(page, base + path, prefix, styled)
            await expect(page.locator("html")).to_have_css("color-scheme", theme)
        return views

    baseline = await compare()
    owner = "components/catalog_card.html"
    loader = templates.env.loader
    source, _, _ = loader.get_source(templates.env, owner)
    probe = source.replace("<h2>{{ name }}", "<h2>★ {{ name }}", 1)
    with monkeypatch.context() as patch:
        edited = ChoiceLoader([DictLoader({owner: probe}), loader])
        patch.setattr(templates, "env", templates.env.overlay(loader=edited))
        changed = await compare("★ ")
        for path, layouts in baseline.items():
            for mode, (cards, controls) in layouts.items():
                edited_cards, untouched = changed[path][mode]
                assert untouched == controls, path
                assert [card["title"] for card in edited_cards] == [
                    "★ " + card["title"] for card in cards
                ], path
    for page in [author, reader]:
        await page.route(
            "**/static/styles.css*",
            lambda route: route.fulfill(path=outlined_credits),
        )
    assert await compare(styled=True) == baseline
    for page in [author, reader]:
        await page.unroute("**/static/styles.css*")
    assert await compare() == baseline

    # Withdrawn listings remain removable even though no preview can open.
    for collection in ("programs", "workouts", "exercises"):
        await reader.goto(f"{base}/{collection}/saved")
        await reader.reload()
        name = f"Retired {collection}"
        retired = reader.get_by_text(name, exact=True)
        await expect(retired).to_be_visible()
        await expect(reader.get_by_role("link", name=name)).to_have_count(0)
        label = "Remove" if collection == "programs" else f"Remove bookmark for {name}"
        await reader.get_by_role("button", name=label, exact=True).click()
        await expect(retired).to_have_count(0)
        await reader.reload()
        await expect(retired).to_have_count(0)


@pytest.fixture(scope="module")
def larger_empty_heading(tmp_path_factory):
    return build_probe(
        tmp_path_factory,
        ".library-empty h2 { font: 700 23px",
        ".library-empty h2 { font: 700 29px",
        "catalog.css",
    )


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [390, 1280])
async def test_empty_collection_propagation(
    browser, browser_app, theme, width, monkeypatch, larger_empty_heading
):
    page = await signed_in_page(browser, browser_app, width)
    await page.add_init_script(f"localStorage.setItem('theme','{theme}')")
    base = browser_app["base_url"]
    env = templates.env
    owner = "components/collections.html"
    source, _, _ = env.loader.get_source(env, owner)
    edits = {
        "search": ('placeholder="Search ', 'placeholder="Find '),
        "count": ("<strong>{{ count }}", "<strong>◆ {{ count }}"),
    }
    pattern = "**/static/styles.css*"
    for phase in ("baseline", "search", "count", "empty", "restore"):
        if phase in edits:
            before, after = edits[phase]
            assert source.count(before) == 1
            loader = ChoiceLoader(
                [DictLoader({owner: source.replace(before, after)}), env.loader]
            )
            monkeypatch.setattr(templates, "env", env.overlay(loader=loader))
        else:
            monkeypatch.setattr(templates, "env", env)
        if phase == "empty":
            await page.route(
                pattern, lambda route: route.fulfill(path=larger_empty_heading)
            )
        elif phase == "restore":
            await page.unroute(pattern)
        for collection in ("Programs", "Workouts", "Exercises"):
            path = "/" + collection.lower()
            mine = path + "/mine" if collection == "Programs" else path
            for view in (
                mine,
                path + "/saved",
                path + "/published",
                path + "/archived",
                "/discover" + path,
            ):
                discover = view.startswith("/discover")
                key = "q" if discover and collection == "Workouts" else "search"
                await page.goto(f"{base}{view}?{key}=absent-item")
                await expect(page.locator("html")).to_have_css("color-scheme", theme)
                await expect(page.get_by_role("heading", level=1)).to_have_text(
                    "Discover" if discover else "Library"
                )
                search = page.get_by_role("searchbox")
                await expect(search).to_have_value("absent-item")
                await search.fill("")
                await expect(search).to_be_visible()
                verb = "Find" if phase == "search" else "Search"
                await expect(search).to_have_attribute(
                    "placeholder", f"{verb} {collection.lower()}…"
                )
                total = "◆ 0" if phase == "count" else "0"
                await expect(page.get_by_role("status")).to_have_text(
                    f"{total} {collection.lower()}"
                )
                heading = page.get_by_role("heading", name="No matches")
                await expect(heading).to_have_css(
                    "font-size", "29px" if phase == "empty" else "23px"
                )
                reset = "Clear filters" if discover else "Clear search"
                await expect(
                    page.get_by_role("button", name=reset, exact=True)
                ).to_be_visible()
            await page.goto(base + path + "/saved")
            empty = page.get_by_role("heading", name=f"No saved {collection} yet.")
            await expect(empty).to_have_css(
                "font-size", "29px" if phase == "empty" else "23px"
            )
            await expect(
                page.get_by_role("link", name=f"Discover {collection}", exact=True)
            ).to_be_visible()
