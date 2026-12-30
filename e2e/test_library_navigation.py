import asyncio
from datetime import timedelta

import pytest
from browser_helpers import open_section, signed_in_page
from playwright.async_api import expect
from progress_helpers import assert_breadcrumb_spacing
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db.models import Exercise, User
from app.db.models.exercise import ActivityType, ExerciseType, SavedExercise
from app.services.exercise_publication import Release

pytestmark = pytest.mark.asyncio(loop_scope="session")


async def check_collection_tabs(tabs):
    active = tabs.locator('[aria-current="page"]')
    await expect(active).to_be_in_viewport(ratio=1)
    await expect(active).to_have_css("border-bottom-width", "3px")
    await expect(active).to_have_css("background-color", "rgba(0, 0, 0, 0)")
    assert await active.evaluate(
        "link => getComputedStyle(link).borderBottomColor === getComputedStyle(link).color"
    )
    await assert_breadcrumb_spacing(tabs.page)


@pytest.mark.parametrize("width", [320, 390, 781, 1280])
async def test_detail_headers_match_their_collections(browser, browser_app, width):
    base = browser_app["base_url"]
    page = await signed_in_page(browser, browser_app, width)
    program = f"/programs/{browser_app['program_id']}"
    workout = f"{program}/workouts/{browser_app['workout_id']}"
    session = f"/sessions/{browser_app['current_session_id']}"
    title = page.locator(".progress-heading")
    trail = page.get_by_role("navigation", name="Breadcrumb")

    async def header(section, path):
        await expect(trail).to_have_text(path)
        await expect(title).to_have_text(section)
        await page.evaluate("document.fonts.ready")
        resume = await page.locator(".resume").bounding_box()
        crumb = await trail.bounding_box()
        box = await title.bounding_box()
        assert crumb["y"] == resume["y"] + resume["height"] + 16
        assert crumb["x"] == box["x"] == resume["x"]
        assert await page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        return (
            round(box["y"] - (crumb["y"] + crumb["height"]), 2),
            round(box["height"], 2),
            await trail.evaluate("el => getComputedStyle(el).lineHeight"),
            await trail.evaluate("el => getComputedStyle(el).fontSize"),
            await title.evaluate("el => getComputedStyle(el).fontSize"),
        )

    await page.goto(base + "/sessions")
    sessions = await header("Sessions", "/ Sessions")
    search = page.get_by_role("searchbox", name="Search session history")
    await search.fill("Browser Test")
    await page.get_by_role("button", name="Finished", exact=True).click()
    await page.locator(f'a[href="{session}"]').click()
    assert await header("Sessions", "/ Sessions / Browser Test Workout") == sessions
    await trail.get_by_role("link", name="Sessions").click()
    await expect(page).to_have_url(base + "/sessions")
    await expect(search).to_have_value("")
    await expect(page.get_by_role("button", name="All", exact=True)).to_have_attribute(
        "aria-pressed", "true"
    )

    await page.goto(base + "/programs/mine")
    library = await header("Library", "/ Library / Programs")
    await page.locator(f'a[href="{program}"]').click()
    program_path = "/ Library / Programs / Browser Test Program"
    assert await header("Library", program_path) == library
    await page.locator(f'a[href="{workout}"]').click()
    assert await header("Library", program_path + " / Browser Test Workout") == library

    for path, label in (
        ("programs/beginner-5x5", "Saved / Beginner 5×5"),
        ("workouts/beginner-5x5-1", "Saved Workouts / 5×5 A · Bench and Row"),
        (
            f"exercises/{browser_app['exercise_id']}",
            "Saved Exercises / Playwright Bench Press",
        ),
    ):
        await page.goto(f"{base}/discover/{path}?from_saved=true")
        assert await header("Library", f"/ Library / {label}") == library

    for collection, name, fields in (
        ("Workouts", f"Routine {width} " + "W" * 80, {}),
        (
            "Exercises",
            f"Swim {width}",
            {"exercise_type": "cardio", "activity_type": "swimming"},
        ),
    ):
        url = f"{base}/{collection.lower()}"
        response = await page.request.post(url, form={"name": name, **fields})
        assert response.ok
        await page.goto(url)
        await page.get_by_role("link", name=name).click()
        assert await header("Library", f"/ Library / {collection} / {name}") == library
        await expect(page.get_by_role("heading", level=1, name=name)).to_be_visible()


@pytest.mark.parametrize("width", [390, 1280])
async def test_workout_editor_breadcrumb_keeps_template_reachable(
    browser, browser_app, width
):
    base = browser_app["base_url"]
    page = await signed_in_page(browser, browser_app, width)
    name = "W" * 48
    program = await page.request.post(base + "/programs", form={"name": name})
    assert program.ok
    workouts = program.url + "/workouts"
    workout = await page.request.post(workouts, form={"name": "Morning"})
    assert workout.ok
    trail = page.get_by_role("navigation", name="Breadcrumb")
    for url, path in (
        (workouts + "/new", f"Programs / {name} / New Workout"),
        (workout.url + "/draft", f"Programs / {name} / Edit Workout"),
        (base + "/workouts/new", "Workouts / New Workout"),
    ):
        await page.goto(url)
        await expect(trail).to_have_text(f"/ Library / {path}")
        await page.evaluate("document.fonts.ready")
        assert await page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        await expect(page.get_by_role("button", name="Use template")).to_be_in_viewport(
            ratio=1
        )


@pytest.mark.parametrize("account", ["existing", "new"])
@pytest.mark.parametrize("width", [390, 1280])
async def test_official_program_discovery_from_programs(
    browser, browser_app, account, width
):
    base_url = browser_app["base_url"]
    sequence_programs = (
        ("Mentzer-Inspired Low Volume", "mentzer-inspired"),
        ("Full Body A/B", "full-body-ab"),
        ("Upper / Lower", "upper-lower"),
        ("Push / Pull / Legs", "push-pull-legs"),
        ("Everyday Strength", "everyday-strength"),
        ("Walk and Build", "walk-and-build"),
        ("Core and Balance", "core-and-balance"),
        ("Beginner 5×5", "beginner-5x5"),
        ("Classic Body-Part Split", "classic-body-part-split"),
        ("Power / Hypertrophy Upper / Lower", "power-hypertrophy-upper-lower"),
    )
    tendon = ("Tendon Health", "tendon-health")
    programs = (*sequence_programs, tendon)
    if account == "existing":
        page = await signed_in_page(browser, browser_app, width, height=800)
    else:
        page = await browser.new_page(viewport={"width": width, "height": 800})
    await page.goto(base_url)
    if account == "new":
        await page.get_by_role("link", name="Sign in with Google").click()
        await expect(page.get_by_role("heading", name="Local")).to_be_visible()
    await open_section(page, "Library")
    destinations = page.get_by_role("navigation", name="Library destinations")
    await expect(destinations.locator('[aria-current="page"]')).to_have_text("Current")
    create = page.get_by_text("Create", exact=True)
    await expect(create).to_have_css("background-color", "rgb(198, 250, 72)")
    await create.click()
    dialog = page.get_by_role("dialog", name="Create")
    await expect(dialog).to_be_in_viewport(ratio=1)
    assert await dialog.evaluate(
        """dialog => {
            const rect = dialog.getBoundingClientRect();
            return dialog.matches(':modal') &&
                Math.abs(rect.left + rect.width / 2 - document.body.clientWidth / 2) <= 1;
        }"""
    )
    links = dialog.get_by_role("link")
    await expect(links).to_have_count(3)
    for index, (item, purpose) in enumerate(
        (
            ("Program", "Build a training plan"),
            ("Workout", "Choose exercises and set targets"),
            ("Exercise", "Create a private exercise"),
        )
    ):
        link = links.nth(index)
        await expect(link).to_have_accessible_name(f"New {item}")
        await expect(link).to_have_accessible_description(purpose)
        await expect(link.get_by_text(purpose)).to_be_visible()
        await expect(link).to_have_attribute("href", f"/{item.lower()}s/new")
        await expect(link.locator('svg[aria-hidden="true"]:visible')).to_have_count(2)
        await expect(link).to_have_css("text-align", "left")
        await expect(link).to_have_css("border-top-width", "1px")
    await dialog.get_by_role("link", name="New Program").click()
    await expect(page).to_have_url(f"{base_url}/programs/new")
    await page.go_back()
    await page.reload()
    labels = [
        "Current",
        "Programs",
        "Workouts",
        "Exercises",
    ]
    for label in labels:
        await destinations.get_by_role("link", name=label, exact=True).click()
        await page.reload()
        await expect(destinations.get_by_role("link")).to_have_text(labels)
        await expect(destinations.locator('[aria-current="page"]')).to_have_text(label)
        breadcrumb = page.get_by_role("navigation", name="Breadcrumb")
        await expect(
            breadcrumb.get_by_role("link", name="Library", exact=True)
        ).to_be_visible()
        await expect(breadcrumb.locator('[aria-current="page"]')).to_have_text(label)
        await page.evaluate("document.fonts.ready")
        await check_collection_tabs(destinations)
        if label in ("Programs", "Workouts", "Exercises"):
            await expect(
                page.get_by_role("link", name=f"New {label[:-1]}", exact=True)
            ).to_have_attribute("href", f"/{label.lower()}/new")
            views = page.get_by_role("navigation", name=f"{label[:-1]} filter")
            await expect(views.get_by_role("link")).to_have_text(
                ["Unarchived", "Archived", "Saved", "Published"]
            )
            for view in (
                "Unarchived",
                "Archived",
                "Saved",
                "Published",
            ):
                if view != "Unarchived":
                    await views.get_by_role("link", name=view, exact=True).click()
                selected = views.locator('[aria-current="page"]')
                await expect(selected).to_have_text(view)
                await expect(selected).to_be_in_viewport(ratio=1)
                await expect(selected).to_have_css("border-bottom-width", "0px")
                await expect(selected).to_have_css("font-weight", "700")
                assert await selected.evaluate(
                    """link => {
                                const track = getComputedStyle(link.parentElement);
                                const fill = getComputedStyle(link).backgroundColor;
                                return fill !== track.backgroundColor &&
                                    fill !== 'rgba(0, 0, 0, 0)';
                            }"""
                )
                await expect(
                    destinations.locator('[aria-current="page"]')
                ).to_have_text(label)
                await expect(breadcrumb.locator('[aria-current="page"]')).to_have_text(
                    label
                )
                if view in ("Archived", "Saved", "Published"):
                    await expect(page).to_have_url(
                        f"{base_url}/{label.lower()}/{view.lower()}"
                    )
                if account == "new":
                    message = page.get_by_text(
                        f"No {view.lower()} {label} yet.", exact=True
                    )
                    discover = page.get_by_role(
                        "link", name=f"Discover {label}", exact=True
                    )
                    await expect(message).to_be_visible()
                    await expect(discover).to_have_attribute(
                        "href", f"/discover/{label.lower()}"
                    )
                    text_box = await message.bounding_box()
                    link_box = await discover.bounding_box()
                    assert link_box["y"] >= text_box["y"] + text_box["height"] + 16
    await page.go_back()
    await expect(destinations.locator('[aria-current="page"]')).to_have_text(
        "Exercises"
    )
    await expect(page).to_have_url(f"{base_url}/exercises/saved")
    await destinations.get_by_role("link", name="Current", exact=True).click()
    if account == "existing":
        await expect(
            page.get_by_role("heading", name="Browser Test Program")
        ).to_be_visible()
        await destinations.get_by_role("link", name="Programs").click()
        await page.get_by_role("link", name="Archived", exact=True).click()
        await expect(page).to_have_url(f"{base_url}/programs/archived")
        await expect(destinations.locator('[aria-current="page"]')).to_have_text(
            "Programs"
        )
    else:
        await expect(page.get_by_text("Choose a program")).to_be_visible()
    await open_section(page, "Discover")
    await expect(page).to_have_url(f"{base_url}/discover/programs")
    catalogs = page.get_by_role("navigation", name="Discover destinations")
    await expect(catalogs.get_by_role("link")).to_have_text(
        ["Programs", "Workouts", "Exercises"]
    )
    await expect(catalogs.locator('[aria-current="page"]')).to_have_text("Programs")
    breadcrumb = page.get_by_role("navigation", name="Breadcrumb")
    for label in ("Workouts", "Exercises", "Programs"):
        await breadcrumb.get_by_role("link", name="Discover").click()
        await expect(page).to_have_url(f"{base_url}/discover")
        await expect(
            page.get_by_role("searchbox", name="Search Programs")
        ).to_be_visible()
        await expect(catalogs.get_by_role("link")).to_have_count(3)
        assert await page.evaluate(
            "document.documentElement.scrollWidth <= window.innerWidth"
        )
        await catalogs.get_by_role("link", name=label, exact=True).click()
        await expect(page).to_have_url(f"{base_url}/discover/{label.lower()}")
    tab_positions = []
    for entity in ("Program", "Workout", "Exercise"):
        await catalogs.get_by_role("link", name=f"{entity}s").click()
        await expect(catalogs.locator('[aria-current="page"]')).to_have_text(
            f"{entity}s"
        )
        action = page.get_by_role("link", name=f"New {entity}", exact=True)
        await expect(action).to_be_visible()
        await expect(action).to_have_attribute("href", f"/{entity.lower()}s/new")
        await page.evaluate("document.fonts.ready")
        await check_collection_tabs(catalogs)
        tab_positions.append(
            await catalogs.get_by_role("link").evaluate_all(
                "links => links.map(link => [link.offsetLeft, link.offsetTop])"
            )
        )
    assert tab_positions[0] == tab_positions[1] == tab_positions[2]
    await catalogs.get_by_role("link", name="Programs").click()
    await expect(
        page.get_by_role("link").get_by_text("Official", exact=True)
    ).to_have_count(len(programs))
    preview = page.get_by_role("dialog")
    # Swap halves on desktop so both accounts open each Program across widths.
    first_half = (width == 390) == (account == "existing")
    selected = sequence_programs[:5] if first_half else sequence_programs[5:]
    for name, slug in programs:
        heading = page.get_by_role("heading", name=name, exact=True)
        link = page.get_by_role("link").filter(has=heading)
        await expect(heading).to_be_visible()
        await expect(link.get_by_text("Official", exact=True)).to_be_visible()
        await expect(link).to_have_attribute("href", f"/discover/programs/{slug}")
        if (name, slug) not in (*selected, tendon):
            continue
        await link.click()
        await expect(page.get_by_role("heading", level=1, name=name)).to_be_visible()
        await expect(preview.get_by_role("navigation", name="Breadcrumb")).to_have_text(
            f"/ Discover / Programs / {name}"
        )
        await expect(preview.get_by_text("Chan Flex")).to_be_visible()
        await expect(
            page.get_by_role(
                "list",
                name="Supplementary Workouts"
                if name == "Tendon Health"
                else "Workout sequence",
            )
        ).to_be_visible()
        assert await page.evaluate(
            "document.documentElement.scrollWidth <= window.innerWidth"
        )
        await (
            preview.get_by_role("navigation", name="Breadcrumb")
            .get_by_role("link", name="Programs", exact=True)
            .click()
        )
    search = page.get_by_role("searchbox", name="Search Programs")
    weekly_frequency = page.locator("select[name=frequency]")
    await search.fill("  cHaN fLeX  ")
    await page.get_by_role("button", name="Filters", exact=True).click()
    await weekly_frequency.select_option("4")
    await expect(page.get_by_role("button", name="Apply filters")).to_contain_text(
        "Show results (2)"
    )
    await page.get_by_role("button", name="Apply filters").click()
    await expect(
        page.get_by_role("link").get_by_text("Official", exact=True)
    ).to_have_count(2)
    assert await page.evaluate(
        "document.documentElement.scrollWidth <= window.innerWidth"
    )
    await (
        page.get_by_role("link")
        .filter(has=page.get_by_role("heading", name="Upper / Lower", exact=True))
        .click()
    )
    await expect(
        page.get_by_role("list", name="Workout sequence").locator(
            ":scope > li > details > summary"
        )
    ).to_have_count(2)
    await page.get_by_role("button", name="Save Program").click()
    await expect(page.get_by_role("button", name="Remove from Saved")).to_be_visible()
    await (
        preview.get_by_role("navigation", name="Breadcrumb")
        .get_by_role("link", name="Programs")
        .click()
    )
    await expect(search).to_have_value("cHaN fLeX")
    await expect(weekly_frequency).to_have_value("4")
    await expect(
        page.get_by_role("link").get_by_text("Official", exact=True)
    ).to_have_count(2)
    await search.fill("no such program")
    await page.get_by_role("button", name="Search", exact=True).click()
    await expect(page.get_by_text("No Programs match your filters.")).to_be_visible()
    await page.get_by_role("link", name="Clear filters").click()
    await expect(search).to_have_value("")
    await expect(weekly_frequency).to_have_value("")
    await expect(
        page.get_by_role("link").get_by_text("Official", exact=True)
    ).to_have_count(len(programs))
    await open_section(page, "Library")
    await expect(page).to_have_url(f"{base_url}/programs")
    await destinations.get_by_role("link", name="Programs", exact=True).click()
    await page.get_by_role("link", name="Saved", exact=True).click()
    await page.get_by_role("link", name="Upper / Lower").click()
    await expect(preview.get_by_role("navigation", name="Breadcrumb")).to_have_text(
        "/ Library / Saved / Upper / Lower"
    )
    await expect(
        page.get_by_role("heading", level=1, name="Upper / Lower")
    ).to_be_visible()
    await preview.get_by_role("button", name="Remove from Saved").click()
    await expect(page.get_by_role("button", name="Save Program")).to_be_visible()
    await page.get_by_role("link", name="Saved", exact=True).click()
    await expect(page.get_by_text("No saved Programs yet.")).to_be_visible()
    await page.get_by_role("link", name="Discover Programs").click()
    await expect(page.get_by_role("searchbox")).to_be_visible()
    await page.goto(f"{base_url}/programs")
    if account == "new":
        await expect(page.get_by_text("Choose a program")).to_be_visible()
        response = await page.goto(f"{base_url}/programs/{browser_app['program_id']}")
        assert response is not None and response.status == 404


async def test_library_search_and_return_on_short_phone(browser, browser_app):
    page = await signed_in_page(browser, browser_app, 320, height=568)
    await page.goto(f"{browser_app['base_url']}/programs/mine")
    search = page.get_by_role("searchbox", name="Search Library Programs")
    await expect(search).to_be_visible(timeout=1200)
    await search.fill("bRoWsEr")
    await search.press("Enter")
    await expect(page.get_by_role("status")).to_have_text("1 program")
    result = page.get_by_role("link", name="Browser Test Program")
    await result.focus()
    await result.press("Enter")
    await (
        page.get_by_role("navigation", name="Breadcrumb")
        .get_by_role("link", name="Programs")
        .click()
    )
    await expect(search).to_have_value("bRoWsEr")
    await expect(result).to_be_focused()
    await search.fill("missing")
    await search.press("Enter")
    await expect(page.get_by_role("status")).to_have_text("0 programs")
    await expect(result).to_have_count(0)
    await page.get_by_role("link", name="Clear search").click()
    await expect(result).to_be_visible()


def populate_library_exercises(browser_app):
    engine = create_engine(browser_app["database_url"])
    with Session(engine) as db:
        owner = db.query(User).filter_by(google_id="playwright-user").one()
        db.add(SavedExercise(user_id=owner.id, exercise_id=browser_app["exercise_id"]))
        pool, lake, river = [
            Exercise(
                name=name,
                created_by=owner.id,
                is_shared=False,
                exercise_type=ExerciseType.CARDIO,
                activity_type=ActivityType.SWIMMING,
            )
            for name in ("Pool swim", "Lake swim", "River swim")
        ]
        lake.is_archived = True
        db.add_all([pool, lake, river])
        db.flush()
        Release(river, None, "Swim coach").apply(db)
        db.commit()
    engine.dispose()


@pytest.mark.parametrize("width", [390, 1280])
async def test_clear_private_exercise_filters_keeps_view(browser, browser_app, width):
    populate_library_exercises(browser_app)
    page = await signed_in_page(browser, browser_app, width)
    clear = page.get_by_role("link", name="Clear filters")
    for path, name in (
        ("/exercises", "Pool swim"),
        ("/exercises/archived", "Lake swim"),
    ):
        url = browser_app["base_url"] + path
        await page.goto(url + "?type=strength")
        result = page.get_by_role("heading", name=name)
        await expect(result).to_have_count(0)
        await clear.click()
        await expect(page).to_have_url(url)
        await expect(clear).to_have_count(0)
        await expect(result).to_be_visible()


@pytest.mark.parametrize("width", [390, 1280])
async def test_exercise_art_is_decorative(browser, browser_app, width):
    populate_library_exercises(browser_app)
    page = await signed_in_page(browser, browser_app, width)
    for path, name, graphic in (
        ("/exercises", "Pool swim", ".ui-icon"),
        (
            "/discover/exercises?search=Playwright",
            "Playwright Bench Press",
            ".workout-anatomy-map",
        ),
    ):
        await page.goto(browser_app["base_url"] + path)
        card = page.get_by_role("link", name=name)
        art = card.locator(".catalog-anatomy")
        for layout in ("Grid view", "List view"):
            await page.get_by_role("button", name=layout).click()
            await expect(art.locator(graphic)).to_be_visible()
            await expect(art).to_have_attribute("aria-hidden", "true")


async def test_all_library_views_keep_search_and_fit(browser, browser_app):
    page = await signed_in_page(browser, browser_app, 320, height=568)
    base = browser_app["base_url"]
    populate_library_exercises(browser_app)
    exercises = {
        "Unarchived": "Pool swim",
        "Archived": "Lake swim",
        "Saved": "Playwright Bench Press",
        "Published": "River swim",
    }
    for collection in ("Programs", "Workouts", "Exercises"):
        path = "/" + collection.lower()
        addresses = {
            "Unarchived": {
                "Programs": "/programs/mine",
                "Exercises": "/exercises/mine",
            }.get(collection, path),
            "Archived": path + "?archived=true",
            "Saved": path + "/saved",
            "Published": path + "/published",
        }
        for state, address in addresses.items():
            delimiter = "&" if "?" in address else "?"
            await page.goto(f"{base}{address}{delimiter}search=nonexistent")
            await expect(
                page.get_by_role("heading", name="Library", exact=True)
            ).to_be_visible()
            await expect(
                page.get_by_role("button", name="Clear search")
            ).to_be_visible()
            if state == "Archived":
                await expect(page).to_have_url(
                    f"{base}{path}/archived?search=nonexistent"
                )
            await expect(page.get_by_role("searchbox")).to_have_value(
                "nonexistent", timeout=1500
            )
            await expect(page.get_by_role("status")).to_have_text(
                f"0 {collection.lower()}"
            )
            for label in (collection, state):
                await expect(
                    page.get_by_role("link", name=label, exact=True)
                ).to_be_in_viewport(ratio=1)
            assert await page.evaluate(
                "document.documentElement.scrollWidth <= innerWidth"
            )
            if collection == "Exercises":
                await page.get_by_role("button", name="Clear search").click()
                views = page.get_by_role("navigation", name="Exercise filter")
                await expect(views.locator('[aria-current="page"]')).to_have_text(state)
                await expect(
                    page.get_by_role("heading", name=exercises[state], exact=True)
                ).to_be_visible()
                await expect(
                    page.locator("#filter-form"),
                    f"Discover filters appeared in {state} Exercises",
                ).to_have_count(0)
                await expect(
                    page.get_by_text("Private to you"),
                    f"‘Private to you’ appeared in {state} Exercises",
                ).to_have_count(0)


@pytest.mark.parametrize("path", ["/programs/mine", "/discover/programs"])
async def test_collection_card_hover_and_list_art(browser, browser_app, path):
    page = await signed_in_page(browser, browser_app, 1280)
    await page.goto(browser_app["base_url"] + path)
    card = page.locator("article").first
    art = card.locator(".tile-art")
    await expect(art).to_be_visible()
    background = await art.evaluate("node => getComputedStyle(node).backgroundImage")
    assert "url(" in background
    await page.emulate_media(reduced_motion="no-preference")
    await card.hover()
    await expect(card).to_have_css("transform", "matrix(1, 0, 0, 1, 0, -2)")
    accent = await card.locator(".tile-copy small").evaluate(
        "node => getComputedStyle(node).color"
    )
    await expect(card.get_by_role("heading")).to_have_css("color", accent)
    await expect(card.locator(".tile-launch")).to_have_css("color", accent)
    await page.emulate_media(reduced_motion="reduce")
    await expect(card).to_have_css("transform", "none")
    await page.get_by_role("button", name="List view").click()
    await expect(art).to_be_visible()
    await expect(art).to_have_css("background-image", background)
    image = await art.bounding_box()
    heading = await card.get_by_role("heading").bounding_box()
    assert image["x"] + image["width"] <= heading["x"]


async def test_library_layout_and_saved_search(browser, browser_app):
    page = await signed_in_page(browser, browser_app, 390)
    base = browser_app["base_url"]
    await page.goto(f"{base}/discover/programs/beginner-5x5")
    await page.get_by_role("button", name="Save Program").click()
    await page.goto(f"{base}/programs/saved?search=Beginner")
    await expect(page.get_by_role("status")).to_have_text("1 program")
    compact = page.get_by_role("button", name="List view")
    await expect(compact).to_be_visible(timeout=1200)
    await compact.click()
    await page.get_by_role("link", name="Beginner 5×5").click()
    preview = page.get_by_role("dialog")
    await preview.get_by_text("Workout 01", exact=True).click()
    exercise = preview.get_by_role("link", name="Goblet Squat", exact=True)
    await exercise.click()
    await expect(preview.get_by_role("heading", level=1)).to_have_text("Goblet Squat")
    await page.keyboard.press("Escape")
    await expect(exercise).to_be_focused()
    await preview.get_by_role("link", name="Saved", exact=True).click()
    await expect(compact).to_have_attribute("aria-pressed", "true")
    await expect(page.get_by_role("searchbox")).to_have_value("Beginner")
    await expect(page.get_by_role("link", name="Beginner 5×5")).to_be_focused(
        timeout=1500
    )
    await page.get_by_role("button", name="Grid view").click()
    await expect(compact).to_have_attribute("aria-pressed", "false")
    await page.get_by_role("button", name="Remove bookmark for Beginner 5×5").click()
    await expect(page).to_have_url(f"{base}/programs/saved?search=Beginner")
    await expect(page.get_by_role("status")).to_have_text("0 programs")
    await expect(page.get_by_role("searchbox")).to_have_value("Beginner")


@pytest.mark.parametrize("width", [320, 390, 1280])
async def test_library_tabs_stay_put_with_long_names(
    browser, browser_app, browser_now, width
):
    page = await signed_in_page(browser, browser_app, width, height=568)
    base = browser_app["base_url"]
    await page.goto(f"{base}/programs/new")
    name = "Long" * 23 + str(width)
    await page.get_by_label("Program Name").fill(name)
    await page.get_by_role("button", name="Create Program").click()
    await page.get_by_role("link", name="New workout").first.wait_for()
    await expect(page.get_by_role("heading", name=name)).to_be_visible()
    await page.clock.set_fixed_time(browser_now + timedelta(hours=1))
    await page.goto(f"{base}/programs")
    tabs = page.get_by_role("navigation", name="Library destinations")
    await page.evaluate("document.fonts.ready")
    initial = await tabs.bounding_box()
    # A slow results script must not delay the Resume timer and shift the tabs.
    pending = asyncio.Queue()
    await page.route("**/static/results.js?*", pending.put_nowait)
    for label in ("Programs", "Workouts", "Exercises"):
        await tabs.get_by_role("link", name=label).press("Enter")
        script = await asyncio.wait_for(pending.get(), timeout=10)
        try:
            await expect(tabs.locator('[aria-current="page"]')).to_have_text(label)
            await page.evaluate("document.fonts.ready")
            assert (await tabs.bounding_box())["y"] == initial["y"]
            await expect(page.locator(".resume time")).to_have_text("01:00:00")
        finally:
            await script.continue_()
        await page.wait_for_load_state("domcontentloaded")
        assert (await tabs.bounding_box())["y"] == initial["y"]
        if label == "Programs":
            await expect(page.get_by_role("link", name=name)).to_be_visible()
        assert await page.evaluate("document.documentElement.scrollWidth <= innerWidth")


async def test_remove_from_filtered_saved_exercises(browser, browser_app):
    page = await signed_in_page(browser, browser_app, 390)
    base = browser_app["base_url"]
    await page.goto(f"{base}/discover/exercises/{browser_app['exercise_id']}")
    await page.get_by_role("button", name="Save Exercise").click()
    results = f"{base}/exercises/saved?search=Bench"
    await page.goto(results)
    result = page.get_by_role("link", name="View Exercise")
    await result.click()
    await (
        page.get_by_role("dialog")
        .get_by_role("button", name="Back", exact=True)
        .click()
    )
    await expect(result).to_be_focused()
    await expect(page).to_have_url(results)
    await result.click()
    await expect(page.get_by_role("dialog")).to_be_visible()
    await page.reload()
    await page.get_by_role("button", name="Remove from Saved").click()
    await expect(page).to_have_url(results, timeout=1500)
    await expect(page.get_by_role("status")).to_have_text("0 exercises")


async def test_library_reveals_twelve_at_a_time_and_restores_result(
    browser, browser_app
):
    page = await signed_in_page(browser, browser_app, 390)
    base = browser_app["base_url"]
    for index in range(13):
        response = await page.request.post(
            base + "/programs", form={"name": f"Group {index:02}"}
        )
        assert response.ok
    await page.goto(base + "/programs/mine?search=Group")
    results = page.get_by_role("link", name="Group")
    await expect(results).to_have_count(12)
    await page.get_by_role("button", name="Show more · 1 remaining").click()
    await expect(results).to_have_count(13)
    await page.get_by_role("button", name="List view").click()
    await results.last.click()
    await (
        page.get_by_role("navigation", name="Breadcrumb")
        .get_by_role("link", name="Programs")
        .click()
    )
    await expect(results).to_have_count(13)
    await expect(results.last).to_be_focused()
