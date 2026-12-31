"""Rehearse the same training controls before, during and after shared edits."""

import asyncio
from pathlib import Path

import pytest
from browser_helpers import signed_in_page, start_workout
from jinja2 import ChoiceLoader, DictLoader
from playwright.async_api import expect
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from ui_probe import build_probe
from workout_helpers import prepare_workout

from app.db.models import Workout, WorkoutExercise
from app.frontend import templates

pytestmark = pytest.mark.asyncio(loop_scope="session")


def marked_templates():
    loader = templates.env.loader
    for name, changes in {
        "sessions/_sheet": {"sheet": '{{ icon("close",18) }}'},
        "sessions/start_conflict": {"conflict": "Workout in progress"},
        "components/resume": {
            "resume": '{{ icon("play",16 if variant in ("shell", "suggestion") else 17) }}',
        },
        "sessions/_training": {"close": '{{ icon("close",18) if exercise'},
        "sessions/_options": {"option": "{{ title }}"},
        "sessions/_exercise": {
            "dose": "{{ option.sets }}",
            "art": "{% if is_cardio %}",
            "guide": "Instructions</h3>",
            "source": "{% if not we.exercise.is_shared %}",
        },
        "sessions/_navigation": {"target": "{{ target.sets }}"},
        "_account": {"theme": '<span class="theme-mark">'},
    }.items():
        path = name + ".html"
        source, _, _ = loader.get_source(templates.env, path)
        for marker, token in changes.items():
            assert source.count(token) == 1, (name, token)
            source = source.replace(token, f"★{marker} " + token)
        overlay = ChoiceLoader([DictLoader({path: source}), loader])
        yield set(changes), templates.env.overlay(loader=overlay)


def other_plan(app, program):
    engine = create_engine(app["database_url"])
    with Session(engine) as db:
        other = Workout(program_id=program, name="Second", day_number=2)
        db.add(
            WorkoutExercise(
                workout=other,
                exercise_id=app["exercise_id"],
                position=1,
                sets=1,
                reps=8,
            )
        )
        db.commit()
        key = other.id
    engine.dispose()
    return key


@pytest.fixture(scope="module")
def session_controls(tmp_path_factory):
    rule = ".btn-ghost[data-session-control] { display:grid;"
    return build_probe(tmp_path_factory, rule, rule + " outline:3px dotted magenta;")


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [390, 1280])
async def test_active_navigation_propagation(
    browser, browser_app, theme, width, monkeypatch, session_controls
):
    press, choice = "Barbell Bench Press", "Dumbbell Bench Press"
    strength = dict(sets=1, reps=5)
    program, workout, cookie = prepare_workout(
        browser_app["database_url"],
        "Navigation",
        personal=True,
        positions=(
            {press: strength, choice: strength},
            {"Goblet Squat": strength},
            {"Deadlift": strength},
        ),
    )
    other = other_plan(browser_app, program)
    account = {**browser_app, "session_cookie": cookie}
    page = await signed_in_page(browser, account, width)
    page.set_default_timeout(4000)
    await page.add_init_script(f"localStorage.setItem('theme','{theme}')")
    base = f"{browser_app['base_url']}/programs/{program}/workouts"
    dialog = page.get_by_role("dialog")
    close = dialog.get_by_role("button", name="Close", exact=True)
    options = page.get_by_role("button", name="Workout options")

    async def visit(markers=(), *, edited=False):
        async def marks(loc, marker, count=1):
            await expect(loc).to_have_count(count)
            for item in await loc.all():
                await expect(item).to_be_visible()
                assert ("★" + marker in (await item.inner_text()).lower()) == (
                    marker in markers
                ), (
                    marker,
                    await item.inner_text(),
                )

        async def dismiss():
            await marks(close, "close")
            await page.keyboard.press("Escape")
            await expect(dialog).to_have_count(0)

        await page.goto(f"{base}/{workout}")
        await expect(page.locator("html")).to_have_class(
            "light" if theme == "light" else ""
        )
        pending = asyncio.Queue()
        await page.route("**/targets", pending.put_nowait, times=1)
        await page.get_by_role("link", name="Review next targets").press("Enter")
        await expect(dialog.get_by_role("status")).to_have_text("Loading…")
        await marks(close, "sheet")
        await (await pending.get()).continue_()
        await expect(dialog.get_by_role("heading", name="Next targets")).to_be_visible()
        await marks(close, "sheet")
        await page.keyboard.press("Escape")
        await expect(dialog).to_have_count(0)
        await start_workout(page.get_by_role("button", name="Start workout"))
        url = page.url
        for button in (options, page.get_by_role("link", name="Minimize workout")):
            await expect(button).to_have_css(
                "outline-style", "dotted" if edited else "none"
            )
        await marks(page.locator("[data-pending-choice] .option-dose"), "dose", 2)
        await marks(page.locator("[data-pending-choice] .option-art"), "art", 2)
        await page.get_by_role("button", name=press, exact=True).press("Enter")
        switch = page.get_by_role("button", name="Switch", exact=True)
        await switch.press("Enter")
        await marks(dialog.locator(".option-dose"), "dose", 2)
        await marks(dialog.locator(".option-art"), "art", 2)
        await marks(close, "close")
        await dialog.get_by_role("button", name=choice).press("Enter")
        await expect(page.get_by_role("link", name=choice, exact=True)).to_be_visible()
        await marks(page.locator(".target-line:visible"), "target")
        await marks(page.locator(".live-move .live-anatomy:visible"), "art")
        await page.get_by_role("button", name="How to").press("Enter")
        await marks(dialog.locator(".guide-source"), "source")
        await marks(dialog.locator("h3").filter(has_text="Instructions"), "guide")
        await dismiss()

        controls = await page.locator("h1, #finish-form button").evaluate_all(
            "nodes => nodes.map(n => [n.innerText, getComputedStyle(n).color, getComputedStyle(n).fontSize, getComputedStyle(n).outlineStyle])"
        )
        await options.press("Enter")
        await marks(close, "close")
        await marks(dialog.locator("[data-option]"), "option", 4)
        await marks(dialog.locator("[data-theme-action]"), "theme")
        await dialog.get_by_role("button", name="Training preferences").press("Enter")
        await expect(
            dialog.get_by_role("heading", name="Training preferences")
        ).to_be_visible()
        await dismiss()
        await options.press("Enter")
        await dialog.get_by_role("button", name="Discard workout").press("Enter")
        await expect(dialog.get_by_role("button", name="Keep training")).to_be_visible()
        await dismiss()
        await page.get_by_role("button", name="Finish Workout", exact=True).press(
            "Enter"
        )
        await dismiss()
        await page.get_by_role("button", name="Log set 1").press("Enter")
        await expect(page.locator(".queue-complete")).to_have_count(1)
        await page.get_by_title("Edit last result").press("Enter")
        await dismiss()
        links = page.locator("#session-order a")
        if width == 1280:
            await marks(links, "row", 3)
        await page.get_by_role("button", name="Order", exact=True).press("Enter")
        await marks(links, "row", 3)
        await dialog.get_by_role("button", name="Reorder").press("Enter")
        await marks(links, "row", 3)
        await expect(dialog.get_by_role("button", name="Move ")).to_have_count(2)
        await dismiss()
        await page.goto(f"{base}/{other}")
        start = page.get_by_role("button", name="Start workout")
        await page.route("**/start", lambda route: route.abort(), times=1)
        await start.press("Enter")
        await expect(dialog.get_by_role("alert")).to_contain_text("Check Sessions")
        await marks(close, "sheet")
        await close.press("Enter")
        await start.press("Enter")
        await marks(close, "sheet")
        await marks(dialog.locator("h1"), "conflict")
        await marks(dialog.get_by_role("link", name="Resume"), "resume")
        await dialog.get_by_role("link", name="Resume").press("Enter")
        await expect(page).to_have_url(url)
        await page.goto(f"{base}/{other}")
        async with page.expect_navigation() as response:
            await start.evaluate("button => button.form.submit()")
        assert (await response.value).status == 409
        await marks(page.locator("main h1"), "conflict")
        await marks(page.locator("main").get_by_role("link", name="Resume"), "resume")
        await expect(
            page.locator("main").get_by_role("link", name="Dashboard")
        ).to_be_visible()
        assert (await page.request.post(url + "/abandon")).ok
        return controls

    baseline = await visit()
    for markers, env in marked_templates():
        with monkeypatch.context() as patch:
            patch.setattr(templates, "env", env)
            assert await visit(markers) == baseline, markers
    script = Path("app/frontend/static/active-session.js").read_text()
    edited = script.replace(
        "title.textContent = card.dataset.name;",
        'title.textContent = "★row " + card.dataset.name;',
    )
    path = "**/static/active-session.js*"
    await page.route(
        path,
        lambda route: route.fulfill(
            body=edited,
            content_type="text/javascript",
            headers={"cache-control": "no-store"},
        ),
    )
    assert await visit({"row"}) == baseline
    await page.unroute(path)
    await page.route(
        "**/static/styles.css*",
        lambda route: route.fulfill(
            path=session_controls, headers={"cache-control": "no-store"}
        ),
    )
    assert await visit(edited=True) == baseline
    await page.unroute("**/static/styles.css*")
    assert await visit() == baseline
    await page.close()
