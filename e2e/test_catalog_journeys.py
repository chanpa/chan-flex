import base64
import json
import re

import pytest
from itsdangerous import TimestampSigner
from playwright.async_api import expect
from progress_helpers import assert_tab_spacing
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db.models import (
    CommunityProgram,
    Program,
    User,
)

pytestmark = pytest.mark.asyncio(loop_scope="session")


async def open_section(page, width, name):
    if width == 390:
        await page.get_by_role("button", name="Navigation menu").click()
    await page.locator("header").get_by_role("link", name=name, exact=True).click()


async def check_collection_tabs(tabs, width):
    active = tabs.locator('[aria-current="page"]')
    await expect(active).to_be_in_viewport(ratio=1)
    await expect(active).to_have_css("border-bottom-width", "2px")
    await expect(active).to_have_css("background-color", "rgba(0, 0, 0, 0)")
    assert await active.evaluate(
        "link => getComputedStyle(link).borderBottomColor === getComputedStyle(link).color"
    )
    await assert_tab_spacing(tabs.page, width)


@pytest.mark.parametrize("account", ["existing", "new"])
@pytest.mark.parametrize("width", [390, 1280])
async def test_official_program_discovery_from_programs(
    browser, browser_app, account, width
):
    base_url = browser_app["base_url"]
    names = (
        "Mentzer-Inspired Low Volume",
        "Full Body A/B",
        "Upper / Lower",
        "Push / Pull / Legs",
        "Everyday Strength",
        "Walk and Build",
        "Core and Balance",
        "Beginner 5×5",
        "Classic Body-Part Split",
        "Power / Hypertrophy Upper / Lower",
        "Tendon Health",
    )
    context = await browser.new_context()
    page = await context.new_page()
    if account == "existing":
        await context.add_cookies(
            [
                {
                    "name": "session",
                    "value": browser_app["session_cookie"],
                    "url": base_url,
                }
            ]
        )
        await page.goto(base_url)
    else:
        await page.goto(base_url)
        await page.get_by_role("link", name="Sign in with Google").click()
        await expect(page.get_by_role("heading", name="Local")).to_be_visible()
    await page.set_viewport_size({"width": width, "height": 800})
    await open_section(page, width, "Library")
    destinations = page.get_by_role("navigation", name="Library destinations")
    await expect(destinations.locator('[aria-current="page"]')).to_have_text("Current")
    await page.get_by_text("Create", exact=True).click()
    links = page.locator("main details[open]").get_by_role("link")
    await expect(links).to_have_text(["New Program", "New Workout", "New Exercise"])
    for link in await links.all():
        await expect(link).to_have_css("text-align", "left")
        await expect(link).to_have_css("border-width", "0px")
    await expect(links.nth(1)).to_have_attribute("href", "/workouts/new")
    await expect(page.get_by_role("link", name="New Exercise")).to_have_attribute(
        "href", "/exercises/new"
    )
    await page.get_by_role("link", name="New Program").click()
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
        await check_collection_tabs(destinations, width)
        if label in ("Programs", "Workouts", "Exercises"):
            await expect(
                page.get_by_role("link", name=f"+ New {label[:-1]}", exact=True)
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
                await expect(selected).to_have_css("font-weight", "600")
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
                if label == "Exercises":
                    await expect(page.locator("#filter-form")).to_have_count(0)
                    await expect(page.get_by_text("Private to you")).to_have_count(0)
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
        await expect(page.get_by_text("No programs yet")).to_be_visible()
    await open_section(page, width, "Discover")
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
        action = page.get_by_role("link", name=f"+ New {entity}", exact=True)
        await expect(action).to_be_visible()
        await expect(action).to_have_attribute("href", f"/{entity.lower()}s/new")
        await page.evaluate("document.fonts.ready")
        await check_collection_tabs(catalogs, width)
        tab_positions.append(
            await catalogs.get_by_role("link").evaluate_all(
                "links => links.map(link => [link.offsetLeft, link.offsetTop])"
            )
        )
    assert tab_positions[0] == tab_positions[1] == tab_positions[2]
    await catalogs.get_by_role("link", name="Programs").click()
    await expect(
        page.get_by_role("link").get_by_text("Official", exact=True)
    ).to_have_count(len(names))
    for name in names:
        await (
            page.get_by_role("link")
            .filter(has=page.get_by_role("heading", name=name, exact=True))
            .click()
        )
        await expect(page.get_by_role("heading", level=1, name=name)).to_be_visible()
        await expect(page.get_by_role("navigation", name="Breadcrumb")).to_have_text(
            f"/ Discover / Programs / {name}"
        )
        await expect(page.get_by_text("Chan Flex", exact=True)).to_be_visible()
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
            page.get_by_role("navigation", name="Breadcrumb")
            .get_by_role("link", name="Programs", exact=True)
            .click()
        )
    search = page.get_by_role("searchbox", name="Search Programs")
    weekly_frequency = page.get_by_label("Sessions per week")
    await search.fill("  cHaN fLeX  ")
    await weekly_frequency.select_option("4")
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
        page.get_by_role("navigation", name="Breadcrumb")
        .get_by_role("link", name="Programs")
        .click()
    )
    await expect(search).to_have_value("cHaN fLeX")
    await expect(weekly_frequency).to_have_value("4")
    await expect(
        page.get_by_role("link").get_by_text("Official", exact=True)
    ).to_have_count(2)
    await search.fill("no such program")
    await page.get_by_role("button", name="Apply filters").click()
    await expect(page.get_by_text("No Programs match your filters.")).to_be_visible()
    await page.get_by_role("link", name="Clear filters").click()
    await expect(search).to_have_value("")
    await expect(weekly_frequency).to_have_value("")
    await expect(
        page.get_by_role("link").get_by_text("Official", exact=True)
    ).to_have_count(len(names))
    await open_section(page, width, "Library")
    await expect(page).to_have_url(f"{base_url}/programs")
    await destinations.get_by_role("link", name="Programs", exact=True).click()
    await page.get_by_role("link", name="Saved", exact=True).click()
    await page.get_by_role("link", name="Upper / Lower").click()
    await expect(page.get_by_role("navigation", name="Breadcrumb")).to_have_text(
        "/ Library / Saved / Upper / Lower"
    )
    await expect(
        page.get_by_role("heading", level=1, name="Upper / Lower")
    ).to_be_visible()
    await page.get_by_role("button", name="Remove from Saved").click()
    await expect(page.get_by_role("button", name="Save Program")).to_be_visible()
    await page.get_by_role("link", name="Saved", exact=True).click()
    await expect(page.get_by_text("No saved Programs yet.")).to_be_visible()
    await page.get_by_role("link", name="Discover Programs").click()
    await expect(page.get_by_role("searchbox")).to_be_visible()
    await page.goto(f"{base_url}/programs")
    if account == "new":
        await expect(page.get_by_text("No programs yet")).to_be_visible()
        response = await page.goto(f"{base_url}/programs/{browser_app['program_id']}")
        assert response is not None and response.status == 404
    await context.close()


async def assert_preview_actions_share_row(page, primary_action):
    save = page.get_by_role("button", name="Save Program", exact=True)
    await expect(save).to_be_visible()
    await expect(primary_action).to_be_visible()
    save_box = await save.bounding_box()
    primary_box = await primary_action.bounding_box()
    assert save_box is not None and primary_box is not None
    assert save_box["x"] + save_box["width"] < primary_box["x"]
    assert (
        abs(
            save_box["y"]
            + save_box["height"] / 2
            - primary_box["y"]
            - primary_box["height"] / 2
        )
        <= 1
    )


async def test_follow_restore_and_start_a_catalog_program_on_mobile_and_desktop(
    browser,
    browser_app,
):
    base_url = browser_app["base_url"]
    for width, name, workout in (
        (390, "Full Body A/B", "Full Body A · Squat and Bench"),
        (1280, "Upper / Lower", "Upper · Bench and Row"),
    ):
        context = await browser.new_context(viewport={"width": width, "height": 800})
        page = await context.new_page()
        await page.goto(base_url)
        await page.get_by_role("link", name="Sign in with Google").click()
        await page.goto(f"{base_url}/programs")
        await expect(
            page.get_by_role("navigation", name="Breadcrumb").get_by_text(
                "Current", exact=True
            )
        ).to_be_visible()
        await open_section(page, width, "Discover")
        await (
            page.get_by_role("link")
            .filter(has=page.get_by_role("heading", name=name, exact=True))
            .click()
        )
        preview = page.url
        follow = page.get_by_role("button", name="Follow Program", exact=True)
        await assert_preview_actions_share_row(page, follow)
        await page.get_by_text("Workout 01", exact=True).click()
        await expect(
            page.get_by_role("heading", name="Dumbbell Bench Press", exact=True)
        ).to_be_visible()
        await follow.click()
        personal_copy = page.url
        await expect(page.get_by_role("heading", level=1, name=name)).to_be_visible()
        await page.get_by_role("button", name="Stop Following", exact=True).click()
        await page.goto(preview)
        await expect(
            page.get_by_role("button", name="Start fresh", exact=True)
        ).to_be_in_viewport()
        await page.get_by_role("button", name="Restore copy 1", exact=True).click()
        await expect(page).to_have_url(personal_copy)
        await page.goto(preview)
        open_copy = page.get_by_role(
            "link", name="Already following · Open your Program"
        )
        await expect(open_copy).to_be_in_viewport()
        assert await page.evaluate(
            "document.documentElement.scrollWidth <= window.innerWidth"
        )
        await open_copy.click()
        await expect(page).to_have_url(personal_copy)
        await page.get_by_role("button", name=f"Start {workout}", exact=True).click()
        await expect(page).to_have_url(re.compile(r"/sessions/[a-f0-9-]+$"))
        await page.get_by_role(
            "button", name="Dumbbell Bench Press", exact=True
        ).click()
        await expect(
            page.get_by_role("link", name="Dumbbell Bench Press", exact=True)
        ).to_be_visible()
        page.once("dialog", lambda dialog: dialog.accept())
        finish = page.locator(
            "button[form='finish-form']"
            if width < 640
            else "#finish-form button[type='submit']"
        )
        await finish.click()
        await expect(finish).to_have_count(0)
        await context.close()


async def test_publish_preview_journey_on_phone_and_desktop(browser, browser_app):
    for width in (390, 1280):
        context = await browser.new_context(viewport={"width": width, "height": 844})
        await context.add_cookies(
            [
                {
                    "name": "session",
                    "value": browser_app["session_cookie"],
                    "url": browser_app["base_url"],
                }
            ]
        )
        page = await context.new_page()
        await page.goto(browser_app["base_url"] + "/programs/new")
        await page.get_by_label("Program Name").fill(f"Community Journey {width}")
        await page.get_by_role("button", name="Create Program").click()
        await page.get_by_text("Recommended rest days: 0").click()
        await page.get_by_label("Full days off").fill("0")
        await page.get_by_role("button", name="Save rest days").click()
        await page.get_by_role("link", name="Publish").click()
        await expect(
            page.get_by_role("heading", name="Preview shared snapshot")
        ).to_be_visible()
        await expect(
            page.get_by_text("Recommended rest days: 0", exact=True)
        ).to_be_visible()
        await page.get_by_label("Public author name").fill("Browser Author")
        frequency = page.get_by_label("Sessions per week")
        layout = page.locator(".publication-review")
        summary = await layout.locator(":scope > div").bounding_box()
        form = await layout.locator(":scope > form").bounding_box()
        if width == 390:
            assert form["y"] >= summary["y"] + summary["height"] + 16
        else:
            assert form["x"] >= summary["x"] + summary["width"] + 16
        assert await frequency.evaluate(
            """input => input.offsetWidth >= 120 &&
                        parseFloat(getComputedStyle(input).borderWidth) > 0 &&
                        document.documentElement.scrollWidth <= window.innerWidth"""
        )
        await page.get_by_label("Experience").select_option("intermediate")
        await frequency.fill("3")
        confirm = page.get_by_role("button", name="Confirm publication")
        await confirm.click()
        await expect(
            page.get_by_text("Choose at least one training goal")
        ).to_be_visible()
        await expect(frequency).to_have_value("3")
        await expect(page.get_by_label("Experience")).to_have_value("intermediate")
        await page.get_by_label("Strength").check()
        await confirm.click()
        await expect(
            page.get_by_text("By Browser Author · Revision 1").first
        ).to_be_visible()
        await context.close()


async def test_update_withdraw_and_republish_community_listing_on_phone_and_desktop(
    browser,
    browser_app,
):
    """Exercise the author lifecycle at phone and desktop widths."""
    for width in (390, 1280):
        context = await browser.new_context(viewport={"width": width, "height": 844})
        await context.add_cookies(
            [
                {
                    "name": "session",
                    "value": browser_app["session_cookie"],
                    "url": browser_app["base_url"],
                }
            ]
        )
        page = await context.new_page()
        await page.goto(browser_app["base_url"] + "/programs/new")
        name = f"Lifecycle Listing {width}"
        await page.get_by_label("Program Name").fill(name)
        await page.get_by_role("button", name="Create Program").click()
        program_url = page.url
        await page.get_by_role("link", name="Publish").click()
        await page.get_by_label("Public author name").fill("Lifecycle Author")
        await page.get_by_label("Strength").check()
        await page.get_by_label("Experience").select_option("beginner")
        await page.get_by_label("Sessions per week").fill("3")
        await page.get_by_role("button", name="Confirm publication").click()
        await page.goto(browser_app["base_url"] + "/programs/published")
        await expect(page.get_by_text("Revision 1").first).to_be_visible()
        listing_card = page.locator("article").filter(has_text=name)
        await expect(
            listing_card.get_by_text("0 saves · 0 current followers")
        ).to_be_visible()
        await expect(listing_card.get_by_text("Published", exact=True)).to_be_visible()
        assert await listing_card.evaluate(
            """card => {
                        const [update, preview, withdraw] = Array.from(
                            card.querySelectorAll('a, button'), el => el.getBoundingClientRect()
                        );
                        const separated = (a, b) => b.top >= a.bottom + 8 || b.left >= a.right + 8;
                        return separated(update, preview) && separated(preview, withdraw)
                            && document.documentElement.scrollWidth <= window.innerWidth;
                    }"""
        )
        listing_url = await listing_card.get_by_role(
            "link", name="View public listing"
        ).get_attribute("href")
        await listing_card.get_by_role("link", name="View public listing").click()
        await expect(page.get_by_role("heading", level=1, name=name)).to_be_visible()
        published_crumb = page.get_by_role("navigation", name="Breadcrumb").get_by_role(
            "link", name="Published", exact=True
        )
        open_original = page.get_by_role("link", name="Open your Program")
        await assert_preview_actions_share_row(page, open_original)
        await expect(
            page.get_by_role("button", name="Follow Program", exact=True)
        ).to_have_count(0)
        await open_original.click()
        await expect(page).to_have_url(program_url)
        await page.goto(browser_app["base_url"] + "/programs")
        originals = page.get_by_role("heading", name=name, exact=True)
        await expect(originals).to_have_count(1)
        await page.goto(browser_app["base_url"] + "/programs/published")
        await listing_card.get_by_role("link", name="Preview update").click()
        await published_crumb.click()
        other_tab = await context.new_page()
        await other_tab.goto(page.url)
        other_card = other_tab.locator("article").filter(has_text=name)
        await listing_card.get_by_role("link", name="Preview update").click()
        await expect(
            page.get_by_role("heading", name="Preview Program update")
        ).to_be_visible()
        await page.get_by_label("Sessions per week").fill("4")
        await page.get_by_role("button", name="Confirm update").click()
        await expect(page.get_by_text("Revision 2").first).to_be_visible()
        await other_card.get_by_role("button", name="Withdraw").click()
        await other_tab.get_by_role("link", name="Review Published programs").click()
        await expect(other_card.get_by_text("Revision 2")).to_be_visible()
        await other_card.get_by_role("link", name="Preview update").click()
        await listing_card.get_by_role("button", name="Withdraw").click()
        await expect(page.get_by_text("Withdrawn").first).to_be_visible()
        await other_tab.get_by_role("button", name="Confirm update").click()
        await other_tab.get_by_role("link", name="Review a fresh preview").click()
        await expect(
            other_tab.get_by_role("button", name="Republish Program")
        ).to_be_visible()
        await other_tab.close()
        await expect(
            listing_card.get_by_role("link", name="View public listing")
        ).to_have_count(0)
        await listing_card.get_by_role("link", name="Review and republish").click()
        await expect(
            page.get_by_role("heading", name="Review before republishing")
        ).to_be_visible()
        await expect(
            page.get_by_text("Republishing returns this Program to Discover.")
        ).to_be_visible()
        await page.get_by_role("button", name="Republish Program").click()
        await expect(page.get_by_text("Revision 3").first).to_be_visible()
        await expect(page.get_by_text("Withdrawn")).to_have_count(0)
        await expect(
            listing_card.get_by_role("link", name="View public listing")
        ).to_have_attribute("href", listing_url)
        await context.close()


async def test_community_revision_withdraw_and_republish_on_phone_and_desktop(
    browser,
    browser_app,
):
    engine = create_engine(browser_app["database_url"])
    with Session(engine) as db:
        viewer = User(
            google_id="community-revision-viewer",
            email="community-revision-viewer@example.test",
            email_verified=True,
            name="Revision Viewer",
        )
        db.add(viewer)
        db.commit()
        viewer_id = viewer.id
    engine.dispose()
    viewer_cookie = (
        TimestampSigner("playwright-test-secret")
        .sign(base64.b64encode(json.dumps({"user_id": viewer_id}).encode()))
        .decode()
    )
    base_url = browser_app["base_url"]

    for width in (390, 1280):
        author_context = await browser.new_context(
            viewport={"width": width, "height": 844}
        )
        await author_context.add_cookies(
            [
                {
                    "name": "session",
                    "value": browser_app["session_cookie"],
                    "url": base_url,
                }
            ]
        )
        author_page = await author_context.new_page()
        await author_page.goto(base_url + "/programs/new")
        name = f"Revision Journey {width}"
        await author_page.get_by_label("Program Name").fill(name)
        await author_page.get_by_role("button", name="Create Program").click()
        program_id = author_page.url.rstrip("/").split("/")[-1]
        await author_page.get_by_role(
            "link", name=re.compile("Add.*Workout")
        ).first.click()
        await author_page.get_by_label("Workout Name").fill("Day One")
        await author_page.get_by_label("Notes").fill("Version one notes")
        await author_page.get_by_role("button", name="Create Workout").click()
        await author_page.goto(f"{base_url}/programs/{program_id}")
        await author_page.get_by_role("link", name="Publish").click()
        await author_page.get_by_label("Public author name").fill("Browser Author")
        await author_page.get_by_label("Strength").check()
        await author_page.get_by_label("Experience").select_option("beginner")
        await author_page.get_by_label("Sessions per week").fill("3")
        await author_page.get_by_role("button", name="Confirm publication").click()
        await expect(
            author_page.get_by_text("By Browser Author · Revision 1").first
        ).to_be_visible()
        engine = create_engine(browser_app["database_url"])
        with Session(engine) as db:
            listing = (
                db.query(CommunityProgram).filter_by(source_program_id=program_id).one()
            )
            listing_id = listing.id
        engine.dispose()
        viewer_context = await browser.new_context(
            viewport={"width": width, "height": 844}
        )
        await viewer_context.add_cookies(
            [
                {
                    "name": "session",
                    "value": viewer_cookie,
                    "url": base_url,
                }
            ]
        )
        viewer_page = await viewer_context.new_page()
        await viewer_page.goto(
            f"{base_url}/discover/programs/{listing_id}?source=community"
        )
        trail = viewer_page.get_by_role("navigation", name="Breadcrumb")
        await expect(trail.get_by_role("link", name="Discover")).to_have_attribute(
            "href", "/discover"
        )
        await expect(trail.get_by_role("link", name="Programs")).to_have_attribute(
            "href", "/discover/programs?source=community"
        )
        await viewer_page.get_by_role("button", name="Save Program").click()
        await viewer_page.get_by_role("button", name="Follow Program").click()
        copy_id = viewer_page.url.rstrip("/").split("/")[-1]
        preview = f"{base_url}/discover/programs/{listing_id}"
        stop = viewer_page.get_by_role("button", name="Stop Following", exact=True)
        await stop.click()
        await viewer_page.goto(preview)
        await viewer_page.get_by_role("button", name="Start fresh").click()
        assert viewer_page.url != f"{base_url}/programs/{copy_id}"
        await stop.click()
        await viewer_page.goto(preview)
        restores = viewer_page.get_by_role("button", name="Restore copy")
        await expect(restores).to_have_count(2)
        assert await viewer_page.evaluate(
            "document.documentElement.scrollWidth <= window.innerWidth"
        )
        original_copy = viewer_page.get_by_role("listitem").filter(
            has=viewer_page.locator(f'a[href="/programs/{copy_id}"]')
        )
        await original_copy.get_by_role("button", name="Restore copy").click()
        await expect(viewer_page).to_have_url(f"{base_url}/programs/{copy_id}")
        # The current plan UI has no edit control for a followed copy.
        # Seed a private workout-note edit without touching its source revision.
        engine = create_engine(browser_app["database_url"])
        with Session(engine) as db:
            copy = db.get(Program, copy_id)
            copy.name = "My Personalized Copy"
            copy.workouts[0].notes = "Personal tempo"
            db.commit()
        engine.dispose()
        # Change the source Workout note between explicit publication previews.
        engine = create_engine(browser_app["database_url"])
        with Session(engine) as db:
            source = db.get(Program, program_id)
            source.workouts[0].notes = "Version two notes"
            db.commit()
        engine.dispose()
        await author_page.goto(base_url + "/programs/published")
        await (
            author_page.locator("article")
            .filter(has_text=name)
            .get_by_role("link", name="Preview update")
            .click()
        )
        await expect(author_page.get_by_text("Version two notes")).to_be_visible()
        await author_page.get_by_role("button", name="Confirm update").click()
        # Skip revision two and publish revision three after another source edit.
        engine = create_engine(browser_app["database_url"])
        with Session(engine) as db:
            db.get(Program, program_id).workouts[0].notes = "Version three notes"
            db.commit()
        engine.dispose()
        await author_page.goto(base_url + "/programs/published")
        await (
            author_page.locator("article")
            .filter(has_text=name)
            .get_by_role("link", name="Preview update")
            .click()
        )
        await author_page.get_by_role("button", name="Confirm update").click()
        await viewer_page.goto(f"{base_url}/discover/programs/{listing_id}")
        await expect(
            viewer_page.get_by_role("heading", name="Update available: revision 1 to 3")
        ).to_be_visible()
        changes = viewer_page.get_by_role("region", name="Publication changes")
        await expect(changes.get_by_role("listitem")).to_have_text(
            [
                "Removed: Workout 1 · Day One · Notes: Version one notes",
                "Added: Workout 1 · Day One · Notes: Version three notes",
            ]
        )
        await expect(viewer_page.get_by_text("Personal tempo")).to_have_count(0)
        assert await viewer_page.evaluate(
            "document.documentElement.scrollWidth <= window.innerWidth"
        )
        await author_page.goto(base_url + "/programs/published")
        await (
            author_page.locator("article")
            .filter(has_text=name)
            .get_by_role("button", name="Withdraw")
            .click()
        )
        response = await viewer_page.goto(f"{base_url}/discover/programs/{listing_id}")
        assert response is not None and response.status == 404
        await viewer_page.goto(base_url + "/programs/saved")
        await expect(
            viewer_page.get_by_role("heading", name="Unavailable")
        ).to_be_visible()
        await expect(viewer_page.get_by_text("Version three notes")).to_have_count(0)
        await expect(viewer_page.get_by_role("button", name="Remove")).to_be_visible()
        await viewer_page.goto(f"{base_url}/programs/{copy_id}")
        await expect(
            viewer_page.get_by_role("heading", name="My Personalized Copy")
        ).to_be_visible()
        await author_page.goto(base_url + "/programs/published")
        await author_page.get_by_role("link", name="Review and republish").click()
        await author_page.get_by_role("button", name="Republish Program").click()
        await viewer_page.goto(base_url + "/programs/saved")
        await expect(viewer_page.get_by_text("Unavailable")).to_have_count(0)
        await viewer_page.goto(f"{base_url}/discover/programs/{listing_id}")
        await expect(viewer_page.get_by_text("Revision 4")).to_be_visible()
        await expect(
            viewer_page.get_by_role("link", name="Already following")
        ).to_be_visible()
        await viewer_page.goto(f"{base_url}/programs/{copy_id}")
        await expect(
            viewer_page.get_by_role("heading", name="My Personalized Copy")
        ).to_be_visible()

        async def choose(label):
            await viewer_page.get_by_role("button", name=label, exact=True).click()

        await viewer_page.get_by_text("Weekly schedule", exact=True).click()
        monday = viewer_page.locator('select[name="Monday"]')
        selection = await monday.select_option(index=1)
        await choose("Save schedule")
        await choose("Complete Run")
        await choose("Run again")
        await expect(
            viewer_page.get_by_text("Adopting clears your private schedule")
        ).to_be_visible()
        await expect(viewer_page.get_by_text("Your private edits")).to_be_visible()
        await expect(
            viewer_page.get_by_text(
                "Added: Workout 1 · Day One · Notes: Personal tempo", exact=True
            )
        ).to_be_visible()
        await expect(
            viewer_page.get_by_text("Added: Name: My Personalized Copy", exact=True)
        ).to_be_visible()
        await expect(
            viewer_page.get_by_text("Version three notes", exact=False).first
        ).to_be_visible()
        await viewer_page.get_by_role("link", name="Cancel").click()
        await choose("Run again")
        await expect(
            viewer_page.get_by_text("Adopting clears your private schedule")
        ).to_be_visible()
        await choose("Keep my plan")
        await expect(monday).to_have_value(selection[0])
        await expect(
            viewer_page.get_by_role("heading", name="My Personalized Copy")
        ).to_be_visible()
        await choose("Stop Following")
        await viewer_page.goto(f"{base_url}/programs/{copy_id}")
        await choose("Restore Program")
        await expect(
            viewer_page.get_by_text("Published changes since revision 1")
        ).to_be_visible()
        await choose("Confirm adoption")
        await expect(monday).to_have_value("")
        await expect(viewer_page).to_have_url(f"{base_url}/programs/{copy_id}")
        await expect(viewer_page.get_by_role("heading", name=name)).to_be_visible()
        await viewer_page.goto(f"{base_url}/discover/programs/{listing_id}")
        await expect(
            viewer_page.get_by_text("Update available", exact=False)
        ).to_have_count(0)
        await viewer_context.close()
        await author_context.close()


@pytest.mark.parametrize("width", [390, 1280])
async def test_exercise_bookmark_and_filtered_return(browser, browser_app, width):
    base = browser_app["base_url"]
    page = await browser.new_page(viewport={"width": width, "height": 800})
    detail = f"{base}/discover/exercises/{browser_app['exercise_id']}"
    assert (await page.goto(detail)).status == 403
    await page.goto(base)
    await page.get_by_role("link", name="Sign in with Google").click()
    await page.goto(detail)
    breadcrumb = page.get_by_role("navigation", name="Breadcrumb")
    await expect(breadcrumb.get_by_role("link", name="Discover")).to_have_attribute(
        "href", "/discover"
    )
    await breadcrumb.get_by_role("link", name="Exercises").click()
    await expect(page).to_have_url(f"{base}/discover/exercises")
    catalogs = page.get_by_role("navigation", name="Discover destinations")
    await catalogs.get_by_role("link", name="Programs").click()
    await expect(page).to_have_url(f"{base}/discover/programs")
    await catalogs.get_by_role("link", name="Exercises").click()
    await expect(page.get_by_role("link", name="New Exercise")).to_have_attribute(
        "href", "/exercises/new"
    )
    filtered = (
        f"{base}/discover/exercises?search=Playwright+Bench&type=strength&limit=1"
    )
    await page.goto(filtered)
    await page.get_by_role("link", name="New Exercise").click()
    await expect(breadcrumb).to_contain_text("Library")
    await breadcrumb.get_by_role("link", name="Exercises").click()
    await expect(page).to_have_url(
        filtered.replace("/discover/exercises?", "/exercises?")
    )
    await page.goto(filtered)
    await page.get_by_role("link", name="Playwright Bench Press").click()
    await expect(breadcrumb).to_contain_text("Discover")
    filtered_detail = detail + "?" + filtered.split("?", 1)[1]
    await expect(page).to_have_url(filtered_detail)
    await page.get_by_role("button", name="Save Exercise").click()
    await page.get_by_role("button", name="Remove from Saved").click()
    await expect(page).to_have_url(filtered_detail)
    await expect(breadcrumb).to_contain_text("Discover")
    await breadcrumb.get_by_role("link", name="Exercises").click()
    await expect(page).to_have_url(filtered)
    await expect(page.locator("#filter-type")).to_have_value("strength")
    await expect(page.locator('input[name="search"]')).to_have_value("Playwright Bench")
    assert await page.evaluate(
        "document.documentElement.scrollWidth <= window.innerWidth"
    )


async def test_program_exercise_approval(browser, browser_app):
    base = browser_app["base_url"]
    program = base + "/programs/" + browser_app["program_id"]
    workout = program + "/workouts/" + browser_app["workout_id"]
    context = await browser.new_context(viewport={"width": 390, "height": 844})
    await context.add_cookies(
        [
            {
                "name": "session",
                "value": browser_app["session_cookie"],
                "url": base,
            }
        ]
    )
    page = await context.new_page()
    await page.goto(workout)
    anchor = await page.locator("[data-workout-exercise-id]").first.get_attribute(
        "data-workout-exercise-id"
    )
    for name in ("Pool swim", "Lake swim"):
        await page.request.post(
            base + "/exercises",
            form={
                "name": name,
                "exercise_type": "cardio",
                "activity_type": "swimming",
                "instructions": "Gentle kick",
            },
        )
        [private] = await (
            await page.request.get(base + "/exercises/search?q=" + name)
        ).json()
        assert (
            await page.request.post(
                workout + "/exercises",
                form={
                    "exercise_id": private["id"],
                    "duration": "00:10:00",
                    "alternative_to": anchor,
                },
            )
        ).ok
    await page.goto(program + "/publish")
    await page.get_by_label("Public author name").fill("Swim coach")
    await page.get_by_label("Publish Pool swim").check()
    preview = page.get_by_role("button", name="Preview all publications")
    await preview.click()
    await expect(page.get_by_label("Publish Lake swim")).to_be_focused()
    await page.get_by_label("Publish Lake swim").check()
    await preview.click()
    await expect(
        page.get_by_role("heading", name="Publish Pool swim By Swim coach")
    ).to_be_visible()
    await page.get_by_role("link", name="Cancel").click()
    assert all(
        item["private"]
        for item in await (
            await page.request.get(base + "/exercises/search?q=swim")
        ).json()
    )
    await page.goto(program + "/publish")
    await page.get_by_role("link", name="Replace Lake swim").click()
    await expect(page.get_by_role("heading", name="Edit Exercise")).to_be_visible()
    await page.goto(program + "/publish")
    await page.get_by_label("Public author name").fill("Swim coach")
    await page.get_by_label("Publish Pool swim").check()
    await page.get_by_label("Publish Lake swim").check()
    await preview.click()
    await page.get_by_label("Strength").check()
    await page.get_by_label("Experience").select_option("intermediate")
    await page.get_by_label("Sessions per week").fill("3")
    await page.get_by_role("button", name="Confirm publication").click()
    await (
        page.get_by_role("navigation", name="Library destinations")
        .get_by_role("link", name="Exercises")
        .click()
    )
    await page.get_by_role("link", name="Published", exact=True).click()
    for name in ("Pool swim", "Lake swim"):
        await expect(
            page.get_by_role("listitem")
            .filter(has_text=name)
            .get_by_role("link", name="Manage publication")
        ).to_be_visible()
    await page.get_by_role("link", name="Manage publication").first.click()
    published = page.get_by_role("navigation", name="Breadcrumb").get_by_role(
        "link", name="Published Exercises"
    )
    await expect(published).to_be_visible()
    await page.get_by_role("link", name="View listing").click()
    await published.click()
    await expect(page).to_have_url(base + "/exercises/published")
