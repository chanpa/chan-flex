from urllib.parse import urlsplit

import pytest
from browser_helpers import review_workout
from playwright.async_api import expect
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from test_dashboard_training import finish_workout, seed_program

from app.db.models import Program

pytestmark = pytest.mark.asyncio(loop_scope="session")


async def test_dashboard_visit(browser, browser_app):
    url = browser_app["base_url"]
    engine = create_engine(browser_app["database_url"])
    with Session(engine) as db:
        owner = db.get(Program, browser_app["program_id"]).user_id
        plan = seed_program(
            db, owner, browser_app["exercise_id"], "Rotation", ("Lift", "Pull")
        )
        regular = db.get(Program, plan).workouts[0].id

    try:
        page = await browser.new_page(viewport={"width": 390, "height": 844})
        page.set_default_timeout(4000)
        await page.context.add_cookies(
            [
                {
                    "name": "session",
                    "value": browser_app["session_cookie"],
                    "url": url,
                }
            ]
        )
        post = page.request.post
        await post(url + "/sessions/" + browser_app["active_session_id"] + "/abandon")
        base = f"{url}/programs/{plan}/workouts"
        source = (await post(f"{base}/{regular}/save")).url.split("/")[-1]
        copies = []
        for _ in range(2):
            path = (await post(base + "/copy", form={"source_id": source})).url
            copies.append(path)
            assert (
                await post(
                    path + "/edit",
                    form={"name": "Practice", "role": "supplementary"},
                )
            ).ok
            assert (
                await post(path + "/reminder", form={"mode": "days", "every": 3})
            ).ok
        await page.goto(copies[0])
        await expect(page.get_by_role("button", name="Pair workouts")).to_have_count(0)
        await page.goto(f"{base}/{regular}")
        await page.get_by_role("button", name="Pair workouts").click()
        planner = page.get_by_role("dialog", name="Plan this visit")
        await expect(planner.get_by_role("group")).to_have_count(2)
        await page.keyboard.press("Escape")
        reminders = page.get_by_role("region", name="Supplementary reminders")
        visit = page.get_by_role("region", name="This visit")
        dashboard_breadcrumb = page.locator(
            'main > nav[aria-label="Breadcrumb"]:first-child'
        )

        async def check_visit(breadcrumb, label):
            for width in (1280, 390):
                await page.set_viewport_size({"width": width, "height": 844})
                await expect(breadcrumb).to_be_visible()
                await expect(visit).to_be_visible()
                await expect(visit).to_contain_text(label)

        def button(label):
            return page.get_by_role("button", name=label, exact=True)

        async def qualify():
            row = page.locator(".set-row").first
            await row.locator('[name="weight_kg"]').fill("20")
            await row.locator('[name="reps_completed"]').fill("5")
            await page.get_by_role("button", name="Log set 1").click()
            await expect(row.get_by_role("status", include_hidden=True)).to_have_text(
                "Saved."
            )
            await finish_workout(page)
            return urlsplit(page.url).path

        async def arrange(name):
            await page.goto(url)
            await button("Pair workouts with " + name).click()
            return page.get_by_role("dialog", name="Plan this visit")

        def choice(group, number, order):
            return group.get_by_role(
                "group", name=f"Practice · Placement {number}"
            ).get_by_role("radio", name=order)

        await page.goto(f"{url}/workouts/{source}")
        for width in (1280, 390):
            await page.set_viewport_size({"width": width, "height": 844})
            await expect(button("Start independently")).to_be_visible()
        await button("Start independently").click()
        await qualify()
        await expect(page.get_by_text("Standalone Session", exact=True)).to_be_visible()
        await page.goto(url)
        await expect(
            reminders.get_by_role("article").filter(has_text="Due ")
        ).to_have_count(2)
        await expect(reminders.get_by_text("Upcoming")).to_have_count(0)
        fallback = await browser.new_context(java_script_enabled=False)
        await fallback.add_cookies(await page.context.cookies())
        plain = await fallback.new_page()
        await plain.goto(url)
        await plain.get_by_text("Pair workouts with Lift", exact=True).click()
        plain_visit = plain.locator(
            f'form[action="/programs/{plan}/workouts/{regular}/visit"]'
        )
        await expect(plain_visit.get_by_role("combobox")).to_have_count(2)
        await expect(
            plain_visit.get_by_role("button", name="Start visit")
        ).to_be_visible()
        await fallback.close()
        await button("Start next workout: Lift").click()
        await expect(
            page.get_by_role("heading", name="Lift", exact=True)
        ).to_be_visible()
        page.once("dialog", lambda dialog: dialog.accept())
        await review_workout(page)
        await button("Abandon").click()
        await expect(page).to_have_url(url + "/sessions")
        group = await arrange("Lift")
        await expect(group.get_by_text("Visit order · ~9 min")).to_be_visible()
        await expect(choice(group, 3, "After")).to_be_checked()
        await choice(group, 3, "Omit").check()
        await choice(group, 4, "Before").check()
        await expect(group.get_by_text("Visit order · ~6 min")).to_be_visible()
        await expect(group.get_by_role("status")).to_have_text(
            "Practice · Placement 4 → Lift"
        )
        await group.get_by_role("button", name="Start visit").click()
        await expect(
            page.get_by_role("heading", name="Practice", exact=True)
        ).to_be_visible()
        original = page.url
        await page.goto(url)
        active = page.get_by_role("region", name="Active Session")
        await expect(active.get_by_role("link", name="Resume")).to_have_count(1)
        await active.get_by_role("link", name="Resume").click()
        await expect(page).to_have_url(original)
        page.once("dialog", lambda dialog: dialog.accept())
        await review_workout(page)
        await button("Abandon").click()
        await check_visit(dashboard_breadcrumb, "Placement 4")
        await button("Retry Workout").click()
        await expect(page).not_to_have_url(original)
        first = await qualify()
        await page.reload()
        await check_visit(
            page.locator(
                "main > :first-child > .top-container:first-child > .breadcrumbs:first-child"
            ).get_by_role("link", name="Sessions", exact=True),
            "Lift",
        )
        await page.goto(url)
        await check_visit(dashboard_breadcrumb, "Lift")
        await expect(active).to_have_count(0)
        await expect(button("Start next workout: Lift")).to_be_visible()
        practice = reminders.get_by_role("link", name="Rotation · Practice", exact=True)
        await expect(practice).to_have_count(1)
        await expect(reminders.get_by_text("Upcoming (1)")).to_be_visible()
        await reminders.get_by_text("Upcoming (1)").click()
        await expect(practice).to_have_count(2)
        await post(
            f"{url}/programs/{plan}/schedule",
            form={
                day: regular
                for day in (
                    "Monday",
                    "Tuesday",
                    "Wednesday",
                    "Thursday",
                    "Friday",
                    "Saturday",
                    "Sunday",
                )
            },
        )
        await button("Continue").click()
        await expect(
            page.get_by_role("heading", name="Lift", exact=True)
        ).to_be_visible()
        second = await qualify()
        await expect(visit).to_have_count(0)
        await page.goto(url + "/progress?range=4w")
        await page.get_by_role("link", name="Show frequency table").click()
        week = (
            page.get_by_role("table", name="Training sessions by week")
            .get_by_role("row")
            .last
        )
        await expect(week.get_by_role("cell").first).to_have_text("4")
        await week.get_by_role("link").click()
        for session in (first, second):
            await expect(
                page.locator(f'#focused-sessions a[href="{session}"]')
            ).to_have_count(1)
        await page.goto(url)
        await expect(button("Start next workout: Pull")).to_be_visible()
        await expect(
            page.get_by_role("link", name="Completed today")
        ).to_have_attribute("href", second)
        await expect(
            page.get_by_role("article", name="Rotation").get_by_role(
                "link", name="Preview"
            )
        ).to_be_visible()
        group = await arrange("Pull")
        await choice(group, 3, "After").check()
        await expect(group.get_by_role("status")).to_have_text(
            "Pull → Practice · Placement 3"
        )
        await group.get_by_role("button", name="Start visit").click()
        await finish_workout(page)
        await expect(visit).to_contain_text("Placement 3")
        await button("End visit").click()
        await expect(visit).to_have_count(0)
        await expect(active).to_have_count(0)
        group = await arrange("Lift")
        await expect(choice(group, 3, "After")).to_be_checked()
        await choice(group, 3, "Omit").check()
        await expect(group.get_by_role("status")).to_have_text("Lift")
        await group.get_by_role("button", name="Start visit").click()
        await finish_workout(page)
        await expect(visit).to_have_count(0)
        group = await arrange("Pull")
        await expect(choice(group, 3, "After")).to_be_checked()
        await group.get_by_role("button", name="Start visit").click()
        await finish_workout(page)
        await button("Continue").click()
        await qualify()
        await page.goto(url)
        await expect(button("Start next workout: Lift")).to_be_visible()
        await expect(reminders.get_by_text("Upcoming (2)")).to_be_visible()
        for path, placement in zip(copies, ("after", "before"), strict=True):
            await page.goto(path)
            await expect(page.get_by_label("Preferred placement")).to_have_value(
                placement
            )

        names = [
            "Sports rehabilitation and long term tendon maintenance for " + area
            for area in ("Shoulders", "Ankles")
        ]
        for name in names:
            with Session(engine) as db:
                extra_plan = seed_program(
                    db, owner, browser_app["exercise_id"], name, ("Rehab",)
                )
            path = (
                await post(
                    f"{url}/programs/{extra_plan}/workouts/copy",
                    form={"source_id": source},
                )
            ).url
            assert (
                await post(
                    path + "/edit", form={"name": "Practice", "role": "supplementary"}
                )
            ).ok
            assert (
                await post(path + "/reminder", form={"mode": "days", "every": 3})
            ).ok
        await page.set_viewport_size({"width": 390, "height": 844})
        group = await arrange("Lift")
        for name, order in zip(names, ("Before", "After"), strict=True):
            option = group.get_by_role("group").filter(has_text=name)
            label = option.locator("p")
            await expect(label).to_be_visible()
            assert await label.evaluate("el => el.scrollWidth <= el.clientWidth")
            await option.get_by_role("radio", name=order).check()
        await expect(group.get_by_role("status")).to_have_text(
            f"Practice · Placement 2 · {names[0]} → Lift → Practice · Placement 2 · {names[1]}"
        )
    finally:
        engine.dispose()
