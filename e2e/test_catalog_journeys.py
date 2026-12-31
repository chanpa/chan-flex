import base64
import json
import re

import pytest
from browser_helpers import (
    confirm_program_action,
    confirm_finish,
    jump_to,
    open_section,
    sign_in_locally,
    signed_in_page,
    start_workout,
)
from itsdangerous import TimestampSigner
from playwright.async_api import expect
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db.models import (
    CommunityProgram,
    Program,
    User,
)

pytestmark = pytest.mark.asyncio(loop_scope="session")


async def assert_preview_actions_are_separate(page, primary_action):
    save = page.get_by_role("button", name="Save Program", exact=True)
    await expect(save).to_be_in_viewport()
    await expect(primary_action).to_be_in_viewport()
    await expect(save.locator("svg")).to_be_visible()
    save_box = await save.bounding_box()
    primary_box = await primary_action.bounding_box()
    assert primary_box["width"] > save_box["width"] * 2
    assert save_box["y"] + save_box["height"] < primary_box["y"]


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
        await sign_in_locally(page, base_url)
        await page.goto(f"{base_url}/programs")
        await expect(
            page.get_by_role("navigation", name="Breadcrumb").get_by_text(
                "Current", exact=True
            )
        ).to_be_visible()
        await open_section(page, "Discover")
        await page.wait_for_load_state("domcontentloaded")
        await (
            page.get_by_role("link")
            .filter(has=page.get_by_role("heading", name=name, exact=True))
            .click()
        )
        await expect(page.get_by_role("dialog")).to_be_visible()
        cover = await page.locator("#preview .preview-banner").evaluate(
            "node => getComputedStyle(node).backgroundImage"
        )
        assert "/static/cover-" in cover
        preview = page.url
        follow = page.get_by_role("button", name="Follow Program", exact=True)
        await assert_preview_actions_are_separate(page, follow)
        await page.get_by_text("Workout 01", exact=True).click()
        await expect(
            page.get_by_role("heading", name="Dumbbell Bench Press", exact=True)
        ).to_be_visible()
        await follow.click()
        personal_copy = page.url
        await expect(page.get_by_role("heading", level=1, name=name)).to_be_visible()
        assert cover in await page.locator(".plan-cover").evaluate(
            "node => getComputedStyle(node, '::before').backgroundImage"
        )
        await confirm_program_action(page, "Stop following")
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
        await start_workout(
            page.get_by_role("button", name=f"Start {workout}", exact=True)
        )
        await expect(page).to_have_url(re.compile(r"/sessions/[a-f0-9-]+$"))
        await jump_to(
            page.locator("[data-exercise-card]").filter(has_text="Dumbbell Bench Press")
        )
        await page.get_by_role(
            "button", name="Dumbbell Bench Press", exact=True
        ).click()
        await expect(
            page.get_by_role("link", name="Dumbbell Bench Press", exact=True)
        ).to_be_visible()
        await confirm_finish(page)
        await expect(page.locator("#finish-form")).to_have_count(0)
        await context.close()


async def test_publish_preview_journey_on_phone_and_desktop(browser, browser_app):
    for width in (390, 1280):
        page = await signed_in_page(browser, browser_app, width)
        await page.goto(browser_app["base_url"] + "/programs/new")
        await page.get_by_label("Program Name").fill(f"Community Journey {width}")
        await page.get_by_role("button", name="Create Program").click()
        await page.get_by_text("No rest delay").click()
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
        await page.context.close()


async def create_program(page, base_url, name):
    created = await page.request.post(
        f"{base_url}/programs", form={"name": name}, max_redirects=0
    )
    assert created.status == 303
    return base_url + created.headers["location"]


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
        name = f"Lifecycle Listing {width}"
        program_url = await create_program(page, browser_app["base_url"], name)
        await page.goto(program_url)
        await page.get_by_role("link", name="Publish").click()
        await page.get_by_label("Public author name").fill("Lifecycle Author")
        await page.get_by_label("Strength").check()
        await page.get_by_label("Experience").select_option("beginner")
        await page.get_by_label("Sessions per week").fill("3")
        await page.get_by_role("button", name="Confirm publication").click()
        await page.goto(browser_app["base_url"] + "/programs/published")
        listing_card = page.locator("article").filter(has_text=name)
        await expect(listing_card.get_by_text("Revision 1")).to_be_visible()
        await expect(
            listing_card.get_by_text("0 saves · 0 current followers")
        ).to_be_visible()
        await expect(listing_card.get_by_text("Published", exact=True)).to_be_visible()
        assert await listing_card.evaluate(
            """card => {
                        const [update, preview, withdraw] = Array.from(
                            card.querySelectorAll('.library-actions :is(a, button)'),
                            el => el.getBoundingClientRect()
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
        await assert_preview_actions_are_separate(page, open_original)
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
        author_page = await signed_in_page(browser, browser_app, width)
        name = f"Revision Journey {width}"
        program_url = await create_program(author_page, base_url, name)
        program_id = program_url.rsplit("/", 1)[-1]
        await author_page.goto(program_url)
        await author_page.get_by_role("link", name="New workout").first.click()
        await author_page.get_by_label("Workout Name").fill("Day One")
        await author_page.get_by_label("Notes").fill("Version one notes")
        await author_page.get_by_role("button", name="Create Workout").click()
        await expect(
            author_page.locator("p").filter(has_text="Version one notes")
        ).to_be_visible()
        await author_page.goto(program_url)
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
        await confirm_program_action(viewer_page, "Stop following")
        await viewer_page.goto(preview)
        await viewer_page.get_by_role("button", name="Start fresh").click()
        fresh_copy = viewer_page.url
        assert viewer_page.url != f"{base_url}/programs/{copy_id}"
        await confirm_program_action(viewer_page, "Stop following")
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
        edit = viewer_page.get_by_role("link", name="Edit Program", exact=True)
        await expect(edit).to_be_visible()
        await edit.click()
        await viewer_page.get_by_label("Program Name").fill("My Personalized Copy")
        await viewer_page.get_by_role("button", name="Save changes").click()
        await expect(viewer_page).to_have_url(f"{base_url}/programs/{copy_id}")
        private_heading = viewer_page.get_by_role(
            "heading", name="My Personalized Copy", exact=True
        )
        await expect(private_heading).to_be_visible()
        # Seed a private workout-note edit without touching its source revision.
        engine = create_engine(browser_app["database_url"])
        with Session(engine) as db:
            copy = db.get(Program, copy_id)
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
        await expect(changes).not_to_contain_text("My Personalized Copy")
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
        remove = viewer_page.get_by_role("button", name="Remove", exact=True)
        await expect(remove.locator('svg[aria-hidden="true"]')).to_be_visible()
        await viewer_page.goto(f"{base_url}/programs/{copy_id}")
        await expect(private_heading).to_be_visible()
        await expect(viewer_page.get_by_text("Personal tempo")).to_be_visible()
        await author_page.goto(base_url + "/programs/published")
        await author_page.get_by_role("link", name="Review and republish").click()
        await author_page.get_by_role("button", name="Republish Program").click()
        await viewer_page.goto(base_url + "/programs/saved")
        await expect(viewer_page.get_by_text("Unavailable")).to_have_count(0)
        await viewer_page.goto(f"{base_url}/discover/programs/{listing_id}")
        await expect(
            viewer_page.get_by_text("Community · Browser Author · Revision 4")
        ).to_be_visible()
        following = viewer_page.get_by_role("link", name="Already following")
        await expect(following).to_be_visible()
        await following.click()
        await expect(viewer_page).to_have_url(f"{base_url}/programs/{copy_id}")
        await expect(private_heading).to_be_visible()
        await expect(viewer_page.get_by_text("Personal tempo")).to_be_visible()

        async def choose(label):
            await viewer_page.get_by_role("button", name=label, exact=True).click()

        await viewer_page.get_by_role("button", name="Assign days").click()
        monday = viewer_page.locator('select[name="Monday"]')
        selection = await monday.select_option(index=1)
        await choose("Save schedule")
        await confirm_program_action(viewer_page, "Complete run")
        await choose("Run again")
        await expect(
            viewer_page.get_by_text("Adopting clears your private schedule")
        ).to_be_visible()
        await expect(
            viewer_page.get_by_role("region", name="Your private edits")
        ).to_contain_text("Personal tempo")
        await expect(
            viewer_page.get_by_role(
                "region", name="What adopting would change in your plan"
            )
        ).to_contain_text("Version three notes")
        await expect(
            viewer_page.get_by_role("group", name="Start a new Run")
        ).to_contain_text("Both choices keep your earlier Runs and history.")
        assert await viewer_page.evaluate(
            "document.documentElement.scrollWidth <= window.innerWidth"
        )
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
        await expect(viewer_page).to_have_url(f"{base_url}/programs/{copy_id}")
        await expect(private_heading).to_be_visible()
        await choose("Run again")
        await expect(
            viewer_page.get_by_text("Monday · Day One", exact=True)
        ).to_be_visible()
        await expect(
            viewer_page.get_by_text("Adopting clears your private schedule")
        ).to_be_visible()
        await choose("Keep my plan")
        await expect(viewer_page).to_have_url(f"{base_url}/programs/{copy_id}")
        await expect(monday).to_have_value(selection[0])
        await expect(private_heading).to_be_visible()
        await expect(viewer_page.get_by_text("Personal tempo")).to_be_visible()
        await confirm_program_action(viewer_page, "Stop following")
        await viewer_page.goto(f"{base_url}/programs/{copy_id}")
        await choose("Restore Program")
        await expect(
            viewer_page.get_by_text("Published changes since revision 1")
        ).to_be_visible()
        await choose("Confirm adoption")
        await expect(monday).to_have_value("")
        await expect(viewer_page).to_have_url(f"{base_url}/programs/{copy_id}")
        await expect(viewer_page.get_by_role("heading", name=name)).to_be_visible()
        await expect(viewer_page.get_by_text("Version three notes")).to_be_visible()
        await expect(viewer_page.get_by_text("Personal tempo")).to_have_count(0)
        await viewer_page.goto(fresh_copy)
        await expect(
            viewer_page.get_by_text("Archived Program", exact=True)
        ).to_be_visible()
        await expect(viewer_page.get_by_role("heading", name=name)).to_be_visible()
        await expect(viewer_page.get_by_text("Version one notes")).to_be_visible()
        await expect(viewer_page.get_by_text("Personal tempo")).to_have_count(0)
        await viewer_page.goto(f"{base_url}/discover/programs/{listing_id}")
        await expect(
            viewer_page.get_by_text("Update available", exact=False)
        ).to_have_count(0)
        await viewer_context.close()
        await author_page.context.close()


@pytest.mark.parametrize("width", [390, 1280])
async def test_exercise_bookmark_and_filtered_return(browser, browser_app, width):
    base = browser_app["base_url"]
    page = await browser.new_page(viewport={"width": width, "height": 800})
    detail = f"{base}/discover/exercises/{browser_app['exercise_id']}"
    assert (await page.goto(detail)).status == 403
    await sign_in_locally(page, base)
    assert (await page.goto(detail)).status == 200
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
    breadcrumb = page.get_by_role("dialog").get_by_role("navigation", name="Breadcrumb")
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
    page = await signed_in_page(browser, browser_app, 390)
    await page.goto(workout)
    anchor = await page.locator("[data-workout-exercise-id]").first.get_attribute(
        "data-workout-exercise-id"
    )
    for name in ("Pool swim", "Lake swim"):
        created = await page.request.post(
            base + "/exercises",
            max_redirects=0,
            form={
                "name": name,
                "exercise_type": "cardio",
                "activity_type": "swimming",
                "instructions": "Gentle kick",
            },
        )
        assert created.status == 303
        matches = await page.request.get(base + "/exercises/search?q=" + name)
        assert matches.status == 200
        [private] = await matches.json()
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


@pytest.mark.parametrize("width", [390, 1280])
async def test_program_filters_keep_multiple_goals_and_equipment(
    browser, browser_app, width
):
    page = await signed_in_page(browser, browser_app, width)
    catalog = browser_app["base_url"] + "/discover/programs"
    await page.goto(catalog)
    await page.get_by_label("Search Programs").fill("Beginner 5×5")
    filters = page.get_by_role("button", name="Filters", exact=True)
    dialog = page.get_by_role("dialog", name="Filter programs")
    goals = dialog.locator("summary").filter(has_text="Training goals")
    equipment = dialog.locator("summary").filter(has_text="Available equipment")
    apply = dialog.get_by_role("button", name="Apply filters")
    await filters.click()
    await expect(dialog.get_by_role("checkbox")).to_have_count(0)
    await expect(goals).to_contain_text("All")
    duration = await dialog.get_by_label("Planned duration").bounding_box()
    goal = await goals.bounding_box()
    assert duration["y"] + duration["height"] == goal["y"] + goal["height"]
    assert goal["x"] > duration["x"] + duration["width"]

    await goals.press("Enter")
    await dialog.get_by_label("Endurance").check()
    await expect(goals).to_contain_text("Endurance")
    await expect(apply).to_have_text("Show results (0)")
    await dialog.get_by_label("Strength").check()
    await expect(goals).to_contain_text("2 selected")
    await equipment.click()
    await expect(dialog.get_by_label("Strength")).to_be_hidden()
    await dialog.get_by_label("Barbell", exact=True).check()
    await dialog.get_by_label("Dumbbell", exact=True).check()
    await expect(equipment).to_contain_text("2 selected")
    await expect(apply).to_have_text("Show results (1)")
    await expect(apply).to_be_in_viewport()
    await apply.click()
    await expect(page.get_by_role("heading", name="Beginner 5×5")).to_be_visible()
    await expect(page.locator("#filter-count")).to_have_text("4")
    await page.get_by_role("button", name="Remove Endurance").click()
    await filters.click()
    await expect(goals).to_contain_text("Strength")
    await expect(equipment).to_contain_text("2 selected")
    await equipment.click()
    await dialog.get_by_label("Dumbbell", exact=True).uncheck()
    await expect(equipment).to_contain_text("Barbell")
    await page.keyboard.press("Escape")
    await filters.click()
    await expect(equipment).to_contain_text("2 selected")
    await expect(dialog.get_by_role("checkbox")).to_have_count(0)
    await dialog.get_by_role("link", name="Clear all").click()
    await expect(page).to_have_url(catalog)
    await filters.click()
    await expect(goals).to_contain_text("All")
    await expect(equipment).to_contain_text("All")


@pytest.mark.parametrize("width", [390, 1280])
async def test_exclude_isometrics_across_exercise_pages(browser, browser_app, width):
    page = await signed_in_page(browser, browser_app, width)
    catalog = browser_app["base_url"] + "/discover/exercises"
    await page.goto(catalog + "?limit=1&search=Playwright")
    filters = page.get_by_role("button", name="Filters", exact=True)
    dialog = page.get_by_role("dialog", name="Filter exercises")
    isometric = dialog.get_by_label("Isometric")
    await filters.click()
    await expect(dialog.locator("label")).to_have_text(
        [
            "Source",
            "Type",
            "Equipment",
            "Muscle",
            "Category",
            "Body area",
            "Tendon target",
            "Isometric",
            "Activity",
        ]
    )
    await dialog.get_by_label("Source").select_option("official")
    await isometric.select_option(label="Yes")
    apply = dialog.get_by_role("button", name="Apply filters")
    await expect(apply).to_have_text("Show results (0)")
    await isometric.select_option(label="No")
    await expect(apply).to_have_text("Show results (2)")
    await apply.click()
    await page.get_by_role("link", name="Next").click()
    await expect(
        page.get_by_role("heading", name="Playwright Bench Press")
    ).to_be_visible()
    await filters.click()
    await expect(isometric).to_have_value("false")
    await expect(dialog.get_by_label("Source")).to_have_value("official")
    await isometric.select_option(label="All")
    await dialog.get_by_role("button", name="Close").click()
    await page.get_by_role("button", name="Remove Isometric · No").click()
    await expect(page).to_have_url(
        catalog + "?limit=1&search=Playwright&source=official"
    )
    await filters.click()
    await expect(isometric).to_have_value("")
    await dialog.get_by_role("link", name="Clear all").click()
    await expect(page).to_have_url(catalog + "?limit=1")


@pytest.mark.parametrize("width", [390, 1280])
async def test_switch_exercise_type_from_filtered_results(browser, browser_app, width):
    page = await signed_in_page(browser, browser_app, width)
    catalog = browser_app["base_url"] + "/discover/exercises"
    filters = page.get_by_role("button", name="Filters", exact=True)
    dialog = page.get_by_role("dialog", name="Filter exercises")
    exercise_type = dialog.get_by_label("Type", exact=True)
    activity = dialog.get_by_label("Activity", exact=True)
    category = dialog.get_by_label("Category")
    apply = dialog.get_by_role("button", name="Apply filters")
    strength = ["Muscle", "Category", "Body area", "Tendon target", "Isometric"]

    await page.goto(catalog + "?search=Playwright&type=cardio&activity_type=walking")
    await filters.click()
    await exercise_type.select_option("strength")
    await expect(activity).to_be_hidden()
    for label in strength:
        await expect(dialog.get_by_label(label, exact=True)).to_be_visible()
    await category.select_option("strength")
    await expect(apply).to_have_text("Show results (2)")
    await apply.click()
    await expect(
        page.get_by_role("link", name="Playwright Bench Press")
    ).to_be_visible()
    await expect(page).to_have_url(
        catalog + "?search=Playwright&type=strength&category=strength"
    )
    await expect(
        page.get_by_role("button", name="Remove Category").locator("svg")
    ).to_be_visible()
    await expect(page.get_by_role("button", name="Remove Activity")).to_have_count(0)

    await page.goto(
        catalog + "?search=Planning&type=strength&category=strength&isometric=true"
    )
    await filters.click()
    await exercise_type.select_option("cardio")
    for label in strength:
        await expect(dialog.get_by_label(label, exact=True)).to_be_hidden()
    await activity.select_option("treadmill")
    await expect(apply).to_have_text("Show results (1)")
    await apply.click()
    await expect(
        page.get_by_role("link", name="Planning Treadmill Walk")
    ).to_be_visible()
    await expect(page).to_have_url(
        catalog + "?search=Planning&type=cardio&activity_type=treadmill"
    )
    await expect(page.get_by_role("button", name="Remove Activity")).to_be_visible()
    await expect(page.get_by_role("button", name="Remove Category")).to_have_count(0)
    await expect(page.get_by_role("button", name="Remove Isometric")).to_have_count(0)

    await filters.click()
    await exercise_type.select_option("strength")
    await exercise_type.select_option("")
    await expect(activity).to_have_value("")
    await expect(category).to_be_visible()
    await expect(apply).to_have_text("Show results (2)")
    await page.keyboard.press("Escape")
    await filters.click()
    await expect(exercise_type).to_have_value("cardio")
    await expect(activity).to_have_value("treadmill")
    await expect(category).to_be_hidden()
    await page.keyboard.press("Escape")
    await page.go_back()
    await filters.click()
    await expect(exercise_type).to_have_value("strength")
    await expect(category).to_have_value("strength")
    await expect(dialog.get_by_label("Isometric", exact=True)).to_have_value("true")
    await expect(activity).to_be_hidden()


@pytest.mark.parametrize("width", [390, 1280])
async def test_discover_scopes_and_return(browser, browser_app, width):
    page = await signed_in_page(browser, browser_app, width)
    page.set_default_timeout(4000)
    await page.goto(
        browser_app["base_url"] + "/discover/exercises?limit=1&search=Playwright"
    )
    await page.get_by_role("button", name="Strength", exact=True).click()
    await page.get_by_role("button", name="Filters", exact=True).click()
    await page.get_by_label("Source", exact=True).select_option("community")
    await expect(page.get_by_role("button", name="Apply filters")).to_contain_text(
        "Show results (0)"
    )
    await page.get_by_role("button", name="Apply filters").click()
    await expect(page.get_by_text("No exercises found")).to_be_visible()
    await page.get_by_role("button", name="Remove Source").click()
    await page.get_by_role("link", name="Next").click()
    await page.get_by_role("button", name="List view").click()
    result = page.get_by_role("link", name="Playwright Bench Press")
    await result.click()
    await (
        page.get_by_role("navigation", name="Breadcrumb")
        .get_by_role("link", name="Exercises")
        .click()
    )
    await expect(result).to_be_focused()
    await expect(page.get_by_role("button", name="List view")).to_have_attribute(
        "aria-pressed", "true"
    )
    await expect(
        page.get_by_role("button", name="Strength", exact=True)
    ).to_have_attribute("aria-pressed", "true")


@pytest.mark.parametrize("width", [390, 1280])
@pytest.mark.parametrize("collection", ["programs", "workouts"])
async def test_discover_source_bookmark_and_position(
    browser, browser_app, width, collection
):
    page = await signed_in_page(browser, browser_app, width)
    page.set_default_timeout(4000)
    await page.goto(browser_app["base_url"] + "/discover/" + collection)
    await page.get_by_role("button", name="Community", exact=True).click()
    await expect(
        page.get_by_text("Official", exact=True).and_(page.locator("article span"))
    ).to_have_count(0)
    await page.get_by_role("button", name="Official", exact=True).click()
    card = page.get_by_role("article").last
    await expect(card.get_by_text("Official", exact=True)).to_be_visible()
    title = (await card.get_by_role("heading").text_content()).strip()
    bookmark = card.get_by_role("button", name=f"Bookmark {title}", exact=True)
    await bookmark.click()
    await expect(bookmark).to_have_attribute("aria-pressed", "true")
    await page.reload()
    await expect(bookmark).to_have_attribute("aria-pressed", "true")
    await bookmark.click()
    await expect(bookmark).to_have_attribute("aria-pressed", "false")
    link = card.get_by_role("link", name=title)
    await page.evaluate("document.fonts.ready")
    # Playwright can scroll the link again while preparing the click.
    await link.evaluate(
        """link => {
            link.scrollIntoView({block: "center"});
            link.addEventListener("click", () => {
                window.scrollYAtClick = window.scrollY;
            }, {capture: true, once: true});
        }"""
    )
    await link.click()
    preview = page.get_by_role("dialog", name=title, exact=True)
    await expect(preview).to_be_visible()
    click_y = await page.evaluate("window.scrollYAtClick")
    assert click_y is not None and click_y > 0
    await (
        preview.get_by_role("navigation", name="Breadcrumb")
        .get_by_role("link", name=collection.title(), exact=True)
        .click()
    )
    await expect(link).to_be_focused()
    return_y = await page.evaluate("window.scrollY")
    assert abs(return_y - click_y) < 3, f"click={click_y}px, return={return_y}px"


@pytest.mark.parametrize(("width", "height"), [(320, 568), (390, 844)])
async def test_direct_preview_keyboard_focus(browser, browser_app, width, height):
    page = await signed_in_page(browser, browser_app, width, height=height)
    for path in (
        "programs/beginner-5x5",
        "workouts/beginner-5x5-1",
        f"exercises/{browser_app['exercise_id']}",
    ):
        await page.goto(f"{browser_app['base_url']}/discover/{path}")
        await page.evaluate("document.fonts.ready")
        trail = page.get_by_role("navigation", name="Breadcrumb")
        await trail.get_by_role("link").last.focus()
        preview = page.locator("main > [data-preview]")
        controls = [preview.locator(".preview-bookmark")]
        if path.startswith("workouts/"):
            controls.insert(0, preview.get_by_role("link", name="Back to results"))
        if path.startswith("programs/"):
            workouts = preview.locator(".preview-sequence > li > details > summary")
            controls.extend([workouts.nth(0), workouts.nth(1)])
        for control in controls:
            await page.keyboard.press("Tab")
            await expect(control).to_be_focused()
            await expect(control).to_be_in_viewport(ratio=1)
            box = await control.bounding_box()
            actions = await preview.locator(".preview-actions").bounding_box()
            nav = await page.get_by_role("navigation", name="Main").bounding_box()
            assert box["y"] + box["height"] <= min(actions["y"], nav["y"])


@pytest.mark.parametrize("width", [320, 390, 1280])
async def test_nested_program_return(browser, browser_app, width):
    page = await signed_in_page(browser, browser_app, width, height=568)
    page.set_default_timeout(3000)
    results = browser_app["base_url"] + "/discover/programs?source=official&q=Beginner"
    await page.goto(results)
    result = page.get_by_role("link", name=re.compile("Beginner 5×5"))
    await result.press("Enter")
    dialog = page.get_by_role("dialog")
    await expect(dialog).to_be_visible(timeout=1500)
    url = page.url
    await expect(dialog.get_by_text("Revision", exact=False)).to_be_visible()
    await expect(dialog.get_by_text("3 sessions per week", exact=False)).to_be_visible()
    await dialog.get_by_text("Workout 01", exact=True).click()
    await dialog.get_by_text("Show names", exact=True).first.click()
    await expect(dialog.get_by_role("definition").first).to_contain_text("Quads")
    exercise = dialog.get_by_role("link", name="Goblet Squat", exact=True)
    await exercise.scroll_into_view_if_needed()
    await exercise.focus()
    before = await exercise.bounding_box()
    await exercise.press("Enter")
    await expect(dialog.get_by_role("heading", level=1)).to_have_text("Goblet Squat")
    await page.go_back()
    await expect(page).to_have_url(url)
    await expect(exercise).to_be_focused()
    assert (await exercise.bounding_box())["y"] == pytest.approx(before["y"], abs=1)
    await expect(dialog.get_by_text("Hide names", exact=True).first).to_be_visible()
    await expect(
        dialog.get_by_role("button", name="Follow Program")
    ).to_be_in_viewport()
    assert await dialog.evaluate("d => d.scrollWidth <= d.clientWidth")
    await dialog.get_by_role("button", name="Back", exact=True).click()
    await expect(result).to_be_focused()
    await expect(page).to_have_url(results)
    await result.click()
    await expect(dialog).to_be_visible()
    await page.reload()
    await expect(page).to_have_url(url)
    await expect(page.get_by_role("heading", level=1)).to_have_text("Beginner 5×5")
    await expect(page.get_by_text("Strength", exact=True)).to_be_visible()
    await expect(page.get_by_role("heading", name="Progression")).to_be_visible()
    trail = page.get_by_role("navigation", name="Breadcrumb")
    await trail.get_by_role("link", name="Programs", exact=True).click()
    await expect(page).to_have_url(results)


async def open_saved_collection(page, base, collection):
    await page.goto(f"{base}/{collection}/saved")
    filters = page.get_by_role("navigation", name=f"{collection.title()[:-1]} filter")
    saved = filters.get_by_role("link", name="Saved", exact=True)
    await expect(saved).to_be_visible()
    await expect(saved).to_have_attribute("aria-current", "page")


@pytest.mark.parametrize(
    ("collection", "save", "remove"),
    [
        ("programs", "Save Program", "Remove from Saved"),
        ("workouts", "Save for later", "Remove bookmark"),
        ("exercises", "Save Exercise", "Remove from Saved"),
    ],
)
@pytest.mark.parametrize("width", [390, 1280])
async def test_forward_restores_current_bookmark(
    browser, browser_app, width, collection, save, remove
):
    page = await signed_in_page(browser, browser_app, width)
    base = browser_app["base_url"]
    await page.goto(f"{base}/discover/{collection}?source=official")
    card = page.get_by_role("article").first
    name = await card.get_by_role("heading").text_content()
    bookmark = card.get_by_role("button", name="Bookmark")
    dialog = page.get_by_role("dialog")
    await card.get_by_role("link").click()
    await expect(dialog.get_by_role("button", name=save)).to_be_visible()
    for pressed, label, action in [
        ("true", remove, "unsave"),
        ("false", save, "save"),
        ("true", remove, "unsave"),
    ]:
        await page.go_back()
        await bookmark.click()
        await expect(bookmark).to_have_attribute("aria-pressed", pressed)
        await page.go_forward()
        button = dialog.get_by_role("button", name=label)
        await expect(button).to_have_attribute("aria-pressed", pressed, timeout=1500)
        await expect(button.locator("..")).to_have_attribute(
            "action", re.compile(f"/{action}([?]|$)")
        )

    async def leave_before_removal(route):
        await page.go_back()
        await expect(dialog).to_be_hidden()
        await route.continue_()

    await page.route("**/unsave*", leave_before_removal, times=1)
    await dialog.get_by_role("button", name=remove).click()
    await expect(bookmark).to_have_attribute("aria-pressed", "false")
    await expect(card.get_by_role("link")).to_be_focused()
    await page.go_forward()
    restored = dialog.get_by_role("button", name=save)
    await expect(restored).to_be_enabled()
    await expect(restored).to_have_attribute("aria-pressed", "false")
    await open_saved_collection(page, base, collection)
    await expect(page.get_by_text(name.strip(), exact=True)).to_have_count(0)


@pytest.mark.parametrize("collection", ["workouts", "exercises"])
@pytest.mark.parametrize("origin", ["card", "preview", "preview after moving focus"])
async def test_author_removes_legacy_bookmark(browser, browser_app, collection, origin):
    page = await signed_in_page(browser, browser_app, 390)
    page.set_default_timeout(5000)
    base = browser_app["base_url"]
    name = "Old bookmark from " + origin
    if collection == "workouts":
        workout = await page.request.post(base + "/workouts", form={"name": name})
        await page.goto(workout.url + "/publish")
        publish = "Confirm publication"
        seed = "INSERT INTO saved_workouts SELECT author_id, id FROM workout_listings WHERE id=?"
        save, remove = "Save for later", "Remove bookmark"
    else:
        await page.request.post(
            base + "/exercises",
            form={
                "name": name,
                "exercise_type": "cardio",
                "activity_type": "swimming",
                "instructions": "Gentle kick",
            },
        )
        [exercise] = await (
            await page.request.get(base + "/exercises/search", params={"q": name})
        ).json()
        await page.goto(f"{base}/exercises/{exercise['id']}")
        publish = "Publish Exercise"
        seed = "INSERT INTO saved_exercises SELECT created_by, id FROM exercises WHERE id=?"
        save, remove = "Save Exercise", "Remove from Saved"
    await page.get_by_label("Public author name").fill("Coach Jo")
    await page.get_by_role("button", name="Preview publication").click()
    await page.get_by_role("button", name=publish).click()
    # Authors can no longer create this bookmark through Discover.
    with create_engine(browser_app["database_url"]).begin() as connection:
        connection.exec_driver_sql(seed, (page.url.split("/")[-1],))

    alerts = []

    async def dismiss(alert):
        alerts.append(alert.message)
        await alert.dismiss()

    page.on("dialog", dismiss)
    await page.goto(f"{base}/discover/{collection}?source=community")
    card = page.get_by_role("article").filter(has_text=name)
    bookmark = card.get_by_role("button", name="Bookmark")
    dialog = page.get_by_role("dialog")
    await card.get_by_role("link").click()
    button = dialog.get_by_role("button", name=remove)
    await expect(button).to_be_visible()
    if origin == "card":
        await page.go_back()
        await bookmark.press("Enter")
        await expect(bookmark).to_have_count(0)
        await expect(card.get_by_role("link")).to_be_focused()
        await page.go_forward()
    else:
        target = dialog.get_by_role("button", name="Close")
        if origin == "preview after moving focus":
            target = dialog.get_by_role("button", name="Back", exact=True)

            async def move_before_removal(route):
                await target.focus()
                await route.continue_()

            await page.route("**/unsave*", move_before_removal, times=1)
        await button.press("Enter")
        await expect(button).to_have_count(0)
        await expect(target).to_be_focused()
    await expect(dialog).to_be_visible()
    await expect(button).to_have_count(0)
    await expect(dialog.get_by_role("button", name=save)).to_have_count(0)
    await page.go_back()
    await expect(card).to_be_visible()
    await expect(bookmark).to_have_count(0)
    assert not alerts
    await open_saved_collection(page, base, collection)
    await expect(page.get_by_text(name, exact=True)).to_have_count(0)


@pytest.mark.parametrize("collection", ["Programs", "Workouts", "Exercises"])
async def test_catalog_draft_count_and_empty_reset(browser, browser_app, collection):
    page = await signed_in_page(browser, browser_app, 390)
    url = f"{browser_app['base_url']}/discover/{collection.lower()}"
    await page.goto(url)
    search = page.get_by_role("searchbox", name=f"Search {collection}")
    await search.fill("No such item")
    await page.get_by_role("button", name="Filters", exact=True).click()
    apply = page.get_by_role("button", name="Apply filters")
    await expect(apply).to_have_text("Show results (0)")
    await expect(page).to_have_url(url)
    await apply.click()
    await expect(page.get_by_role("heading", name="No matches")).to_be_visible()
    await page.get_by_role("button", name="Clear filters").click()
    await expect(page).to_have_url(url)
    await expect(search).to_have_value("")
    await expect(page.get_by_role("article").first).to_be_visible()
