from urllib.parse import urlsplit

from playwright.async_api import async_playwright, expect
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db.models import Program, Workout, SessionSet, WorkoutSession
from test_dashboard_training import seed_program, finish_workout


async def test_dashboard_visit(browser_app):
    url = browser_app["base_url"]
    engine = create_engine(browser_app["database_url"])
    with Session(engine) as db:
        owner = db.get(Program, browser_app["program_id"]).user_id
        plan = seed_program(
            db, owner, browser_app["exercise_id"], "Rotation", ("Lift", "Pull")
        )
        regular = db.get(Program, plan).workouts[0].id

    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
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
            await post(
                url + "/sessions/" + browser_app["active_session_id"] + "/abandon"
            )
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
                await row.get_by_role("button", name="Complete set 1").click()
                await expect(row.get_by_role("status")).to_have_text("Saved.")
                await finish_workout(page)
                return urlsplit(page.url).path

            async def arrange(name):
                await page.goto(url)
                await page.get_by_text("Arrange visit with " + name, exact=True).click()
                return page.get_by_role("group").filter(
                    has_text="Arrange visit with " + name
                )

            with Session(engine) as db:
                library = db.get(Workout, source)
                independent = WorkoutSession(
                    user_id=owner,
                    workout_id=source,
                    sets=[
                        SessionSet(
                            workout_exercise_id=library.exercises[0].id, set_number=1
                        )
                    ],
                )
                db.add(independent)
                db.commit()
                await page.goto(f"{url}/sessions/{independent.id}")
            await qualify()
            await page.goto(url)
            await expect(reminders.get_by_text("Due ", exact=False)).to_have_count(2)
            await expect(reminders.get_by_text("Upcoming")).to_have_count(0)
            await button("Start next workout: Lift").click()
            await expect(
                page.get_by_role("heading", name="Lift", exact=True)
            ).to_be_visible()
            page.once("dialog", lambda dialog: dialog.accept())
            await button("Abandon").click()
            await expect(page).to_have_url(url + "/sessions")
            group = await arrange("Lift")
            await group.get_by_label("Day 4").select_option("before")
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
            await button("Abandon").click()
            await check_visit(dashboard_breadcrumb, "Day 4")
            await button("Retry Workout").click()
            await expect(page).not_to_have_url(original)
            first = await qualify()
            await page.reload()
            await check_visit(
                page.locator("main > :first-child > .breadcrumbs:first-child"), "Lift"
            )
            await page.goto(url)
            await check_visit(dashboard_breadcrumb, "Lift")
            await expect(active).to_have_count(0)
            await expect(button("Start next workout: Lift")).to_be_visible()
            await expect(
                reminders.get_by_text("Rotation · Practice · Day 3")
            ).to_be_visible()
            await expect(reminders.get_by_text("Upcoming (1)")).to_be_visible()
            await reminders.get_by_text("Upcoming (1)").click()
            await expect(
                reminders.get_by_text("Rotation · Practice · Day 4")
            ).to_be_visible()
            await button("Start next session").click()
            await expect(
                page.get_by_role("heading", name="Lift", exact=True)
            ).to_be_visible()
            second = await qualify()
            await expect(visit).to_have_count(0)
            await page.goto(url + "/progress?range=4w")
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
            group = await arrange("Pull")
            await group.get_by_label("Day 3").select_option("after")
            await group.get_by_role("button", name="Start visit").click()
            await finish_workout(page)
            await expect(visit).to_contain_text("Day 3")
            await button("End visit").click()
            await expect(visit).to_have_count(0)
            await expect(active).to_have_count(0)
            group = await arrange("Lift")
            await expect(group.get_by_label("Day 3")).to_have_value("after")
            await group.get_by_label("Day 3").select_option("omit")
            await group.get_by_role("button", name="Start visit").click()
            await finish_workout(page)
            await expect(visit).to_have_count(0)
            group = await arrange("Pull")
            await expect(group.get_by_label("Day 3")).to_have_value("after")
            await group.get_by_role("button", name="Start visit").click()
            await finish_workout(page)
            await button("Start next session").click()
            await qualify()
            await page.goto(url)
            await expect(button("Start next workout: Lift")).to_be_visible()
            await expect(reminders.get_by_text("Upcoming (2)")).to_be_visible()
            for path, placement in zip(copies, ("after", "before"), strict=True):
                await page.goto(path)
                await expect(page.get_by_label("Preferred placement")).to_have_value(
                    placement
                )
        finally:
            await browser.close()
            engine.dispose()
