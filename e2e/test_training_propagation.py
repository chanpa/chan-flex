import re
from datetime import timedelta

import pytest
from browser_helpers import sign_in_locally, signed_in_page
from jinja2 import ChoiceLoader, DictLoader
from playwright.async_api import expect
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from test_dashboard_training import seed_program
from ui_probe import build_by_source

from app.db.models import (
    Exercise,
    Program,
    ProgramRun,
    Workout,
    WorkoutExercise,
    WorkoutSession,
)
from app.frontend import templates

pytestmark = pytest.mark.asyncio(loop_scope="session")


def training_templates():
    loader = templates.env.loader
    for path, changes in {
        "components/resume.html": {
            "resume": '{{ icon("play",16 if variant in ("shell", "suggestion") else 17) }}',
            "clock": "<time",
            "guard": "Finish or discard",
        },
        "components/create.html": {
            "create": '{{ icon("plus", 17 if primary else 16) }}',
        },
        "components/choice_sheet.html": {
            "choice": "{{ title }}</strong",
        },
        "home/_training.html": {"discover": 'Discover {{ glyph("arrow",16) }}'},
        "home/_suggestions.html": {"empty": "Choose a program"},
        "home/_program.html": {
            "done": "Completed today",
            "summary": "{{ program.name }}",
        },
        "home/_choices.html": {
            "more": '{{ glyph("more",17) }}',
            "plan": "View program",
        },
        "home/_workout_row.html": {
            "row": "{{ workout.name }}</a",
            "start": '{{ "Start early"',
        },
        "home/_rest.html": {"rest": "Suggested return"},
    }.items():
        source, _, _ = loader.get_source(templates.env, path)
        for marker, token in changes.items():
            assert source.count(token) == 1, (path, token)
            source = source.replace(token, f"★{marker} " + token)
        overlay = ChoiceLoader([DictLoader({path: source}), loader])
        yield set(changes), templates.env.overlay(loader=overlay)


@pytest.fixture(scope="module")
def training_styles(tmp_path_factory):
    cover = "\n.training-cover {"
    action = ".btn-primary[data-training]:not([data-training=row]) {"
    row = ".training-action[data-training=row] {"
    return build_by_source(
        tmp_path_factory,
        [
            ("dashboard.css", cover, cover + " outline: 3px dotted magenta;"),
            ("base.css", action, action + " outline: 4px dotted magenta;"),
            ("dashboard.css", row, row + " outline: 5px dotted magenta;"),
            ("base.css", "var(--program-title-size, 21px)", "29px"),
            ("base.css", "--run-action-size: 42px", "--run-action-size: 48px"),
        ],
    )


def seed_training_choices(app, ready):
    with Session(create_engine(app["database_url"])) as db:
        program = db.get(Program, app["program_id"])
        finish = db.get(WorkoutSession, app["current_session_id"])
        run = ProgramRun(program=program, started_on=finish.started_at)
        db.add(run)
        db.flush()
        finish.program_run_id = run.id
        finish.workout_role = "regular"
        weekday = app["current_session_local_label"].split(",")[0]
        program.rest_days = 2
        owner = program.user_id
        db.add(Workout(library_user_id=owner, name="Independent"))
        db.add_all(
            Exercise(name=name, created_by=owner, is_shared=False)
            for name in ("Reach", "Stretch")
        )
        for day, name in enumerate(("Next lift", "Mobility"), 2):
            program.workouts.append(
                Workout(
                    name=name,
                    day_number=day,
                    exercises=[
                        WorkoutExercise(exercise_id=app["exercise_id"], position=1)
                    ],
                )
            )
        db.flush()
        program.schedule = {
            weekday: program.workouts[2].id if ready else finish.workout_id
        }
        paused = Program(user_id=owner, name="Suspended")
        db.add(
            ProgramRun(
                program=paused,
                started_on=finish.started_at,
                paused_on=finish.finished_at.date(),
            )
        )
        seed_program(db, owner, app["exercise_id"], "Another", ("Push", "Pull"))


@pytest.mark.parametrize("width, size", [(390, "20px"), (1280, "26px")])
@pytest.mark.parametrize("theme", ["light", "dark"])
async def test_single_current_program_title(
    browser, browser_app, training_styles, width, size, theme
):
    page = await signed_in_page(browser, browser_app, width)
    await page.add_init_script(f"localStorage.setItem('theme','{theme}')")
    title = page.get_by_role("heading", name="Browser Test Program")

    async def check(expected):
        await page.goto(browser_app["base_url"] + "/programs")
        await expect(page.locator("html")).to_have_css("color-scheme", theme)
        await expect(title).to_be_visible()
        await expect(title).to_have_css("font-size", expected)

    await check(size)
    await page.route(
        "**/static/styles.css*",
        lambda route: route.fulfill(path=training_styles["base.css"]),
    )
    await check("29px")
    await page.unroute("**/static/styles.css*")
    await check(size)


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [390, 1280])
@pytest.mark.parametrize("ready", [False, True], ids=["active", "ready"])
async def test_training_propagation(
    browser, browser_app, browser_now, theme, width, ready, monkeypatch, training_styles
):
    base = browser_app["base_url"]
    active = f"/sessions/{browser_app['active_session_id']}"
    plan = f"/programs/{browser_app['program_id']}"
    workout = f"{plan}/workouts/{browser_app['workout_id']}"
    seed_training_choices(browser_app, ready)
    page = await signed_in_page(browser, browser_app, width)
    page.set_default_timeout(4000)
    await page.add_init_script(f"localStorage.setItem('theme','{theme}')")
    await page.clock.set_fixed_time(browser_now + timedelta(minutes=10))
    if ready:
        empty = await browser.new_page(viewport={"width": width, "height": 844})
        await empty.add_init_script(f"localStorage.setItem('theme','{theme}')")
        await sign_in_locally(empty, base)
        assert (await page.request.post(base + active + "/abandon")).ok

    async def journey(markers=(), *, sheet=None):
        controls = []

        async def visit(path):
            assert (await page.goto(base + path)).ok
            await expect(page.locator("html")).to_have_css("color-scheme", theme)
            await page.evaluate("document.fonts.ready")
            controls.append(
                await page.get_by_role("navigation", name="Main").evaluate(
                    """nav => {
                    const {color, font, outlineStyle} = getComputedStyle(nav)
                    return [nav.innerText, color, font, outlineStyle, nav.offsetWidth]
                }"""
                )
            )

        async def marks(scope, *expected):
            await expect(scope).to_be_visible()
            text = (await scope.inner_text()).lower()
            found = sorted(re.findall("★([a-z]+)", text))
            assert found == sorted(mark for mark in expected if mark in markers), (
                scope.page.url,
                text,
            )
            controls.append(" ".join(re.sub("★[a-z]+", "", text).split()))

        async def outline(scope, pixels):
            edited = sheet == ("base.css" if pixels == 4 else "dashboard.css")
            await expect(scope).to_have_css(
                "outline-style", "dotted" if edited and pixels else "none"
            )
            if edited and pixels:
                await expect(scope).to_have_css("outline-width", f"{pixels}px")

        async def resume(scope, *, shell=False):
            link = scope.get_by_role("link", name="Resume")
            await expect(link).to_have_attribute("href", active)
            await marks(link, "resume", *(["clock"] if shell else []))

        async def guard(trigger):
            await trigger.press("Enter")
            dialog = page.get_by_role("dialog", name="Session in progress")
            await marks(dialog, "guard", "resume")
            await resume(dialog)
            await page.keyboard.press("Escape")
            await expect(trigger).to_be_focused()

        region = page.get_by_role("region", name="Active Session")

        async def clock():
            await expect(region.locator("time")).to_have_text("10:00")
            await marks(region, "clock", "resume")
            await resume(region, shell=page.url != base + "/")

        for path in ("/", "/programs"):
            if ready:
                await empty.goto(base + path)
                await expect(empty.locator("html")).to_have_css("color-scheme", theme)
                await marks(empty.get_by_text("Choose a program"), "empty")
                await expect(
                    empty.get_by_role("link", name="Create Program")
                ).to_have_attribute("href", "/programs/new")
            await visit(path)
            if path == "/":
                counts = page.get_by_role("navigation", name="Training counts")
                await expect(counts.get_by_role("link")).to_have_text(
                    ["3 Programs", "1 Workouts", "2 Exercises"]
                )
            discover = page.get_by_role("region", name="Followed Programs").get_by_role(
                "link", name="Discover"
            )
            await discover.focus()
            await marks(discover, "discover")
            await expect(discover).to_have_attribute("href", "/discover/programs")
            trigger = page.locator("summary").filter(has_text="Create")
            await marks(trigger, "create")
            await trigger.press("Enter")
            create = page.get_by_role("dialog", name="Create")
            for item in ("Program", "Workout", "Exercise"):
                choice = create.get_by_role("link", name=f"New {item}")
                await marks(choice, "choice")
                await expect(choice).to_have_attribute("href", f"/{item.lower()}s/new")
            await page.keyboard.press("Escape")
            await expect(trigger).to_be_focused()

            card = page.get_by_role("article", name="Browser Test Program")
            other = page.get_by_role("article", name="Another")
            paused = page.get_by_role("article", name="Suspended")
            if ready:
                await expect(region).to_have_count(0)
                if path == "/":
                    await card.get_by_label("Program options").click()
                    await expect(card).to_contain_text("Today’s workout")
                    await expect(card).to_contain_text("Next workout in rotation")
            else:
                await clock()
                done = card.get_by_role("link", name="Completed today")
                await expect(done).to_have_attribute(
                    "href", f"/sessions/{browser_app['current_session_id']}"
                )
                await marks(done, "done")
                await guard(card.get_by_title("Pause", exact=True))
                await resume(other)
            if path == "/":
                cover = page.locator(".training-cover")
                await outline(cover, 3)
                await outline(
                    cover.get_by_role("button", name="Start")
                    if ready
                    else cover.get_by_role("link", name="Resume"),
                    4,
                )
            for article in (card, other, paused):
                heading = article.get_by_role("heading")
                await marks(heading, "summary")
                size = 20 if path == "/programs" and width == 390 else 21
                await expect(heading).to_have_css(
                    "font-size", "29px" if sheet == "base.css" else f"{size}px"
                )
                await marks(article.get_by_role("link", name="View program"), "plan")
            for article, name in ((card, "Pause"), (paused, "Resume")):
                action = article.get_by_title(name, exact=True)
                await expect(action).to_be_visible()
                for dimension in ("width", "height"):
                    await expect(action).to_have_css(
                        dimension, "48px" if sheet == "base.css" else "42px"
                    )
            await expect(paused).to_contain_text("Paused")
            await expect(paused.get_by_role("button", name="Start")).to_have_count(0)
            for article in (card, other):
                more = article.get_by_title("Other Workouts")
                await marks(more, "more")
                if not (article is card and ready and path == "/"):
                    await more.press("Enter")
            await marks(card.locator(".rest-advice"), "rest")
            schedule = card.get_by_role("link", name="Schedule", exact=True)
            await schedule.press("Enter")
            await expect(
                page.get_by_role("dialog", name="Weekly schedule")
            ).to_be_visible()
            await page.keyboard.press("Escape")
            await expect(schedule).to_be_focused()
            for article, names in (
                (card, ("Browser Test Workout", "Next lift", "Mobility")),
                (other, ("Push", "Pull")),
            ):
                for name in names:
                    row = article.get_by_role("listitem").filter(
                        has=page.get_by_role("link").filter(has_text=name)
                    )
                    featured = path == "/" and ready and name == "Mobility"
                    if ready or name in ("Pull", "Mobility"):
                        await marks(
                            row, "row", "start", *(["rest"] if featured else [])
                        )
                        start = row.get_by_role("button", name="Start")
                        if not featured:
                            primary = ready and name in (
                                "Push",
                                "Next lift",
                                "Mobility",
                            )
                            await outline(start, 5 if primary else 0)
                    else:
                        await marks(row, "row", "resume")
                        await resume(row)
                        await outline(row.get_by_role("link", name="Resume"), 5)
        await visit(workout)
        await marks(page.locator(".rest-advice"), "rest")
        if not ready:
            await clock()
            await guard(page.get_by_role("button", name="Archive Workout"))
            await visit(plan)
            await clock()
            controls.append(
                await page.get_by_title("Pause", exact=True).evaluate(
                    "button => [button.offsetWidth, button.offsetHeight]"
                )
            )
            await guard(page.get_by_title("Pause", exact=True))
            for path in (
                "/programs/mine",
                "/workouts",
                "/exercises",
                "/discover/programs",
                "/sessions",
                "/progress",
            ):
                await visit(path)
                await clock()
        return controls

    baseline = await journey()
    for markers, env in training_templates():
        with monkeypatch.context() as patch:
            patch.setattr(templates, "env", env)
            assert await journey(markers) == baseline, markers
    for sheet, path in training_styles.items():
        await page.route(
            "**/static/styles.css*",
            lambda route: route.fulfill(
                path=path, headers={"cache-control": "no-store"}
            ),
        )
        assert await journey(sheet=sheet) == baseline, sheet
        await page.unroute("**/static/styles.css*")
    assert await journey() == baseline
