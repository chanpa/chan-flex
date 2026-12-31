"""Rehearse shared effort controls with production Jinja and disposable edits."""

from pathlib import Path

import pytest
from browser_helpers import confirm_finish, jump_to, signed_in_page, start_workout
from jinja2 import ChoiceLoader, DictLoader
from playwright.async_api import expect
from ui_probe import MEASUREMENT_SUFFIX, build_probe
from workout_helpers import prepare_workout

from app.frontend import templates

pytestmark = pytest.mark.asyncio(loop_scope="session")


@pytest.fixture(scope="module")
def timer_styles(tmp_path_factory):
    return {
        phase: build_probe(
            tmp_path_factory, rule, rule + " box-shadow:inset 0 0 0 3px magenta;", sheet
        )
        for phase, sheet, rule in (
            (
                "actions",
                "sessions.css",
                ".effort-timer [data-timer-action]:not([hidden]) {",
            ),
            ("fields", "base.css", '.input-field[data-density="cardio"] {'),
        )
    }


async def marked_controls(controls, edited):
    shadows = await controls.evaluate_all(
        "nodes => nodes.map(n => getComputedStyle(n).boxShadow)"
    )
    assert shadows and all(
        ("rgb(255, 0, 255)" in value) == edited for value in shadows
    ), shadows


async def exercise_timers(page, phase):
    for side in ("Left", "Right", None):
        if side:
            await page.get_by_role("button", name="Go to set 1 " + side).click()
        else:
            await jump_to(page.locator('[data-exercise-card][data-name="Rowing"]'))
        name = "Hold" if side else "Cardio"
        timer = page.get_by_role("region", name=name + " timer")
        await expect(timer).to_be_visible()
        assert ("★" in await timer.inner_text()) == (phase == "clock")
        await expect(timer.get_by_role("progressbar")).to_have_attribute(
            "max", "30" if side else "120"
        )
        kind = "hold" if side else "timer"
        if not side:
            await page.route("**/timer", lambda route: route.abort(), times=1)
            await timer.get_by_role("button", name="Start timer").press("Enter")
            error = timer.get_by_role("status")
            await expect(error).to_contain_text("Try again")
            await expect(error).to_have_css(
                "font-size", "20px" if phase == "status" else "14px"
            )
        for action, focus in (
            ("Start", "Pause"),
            ("Pause", "Resume"),
            ("Resume", "Pause"),
        ):
            button = timer.get_by_role("button", name=action + " " + kind)
            await marked_controls(button, phase == "actions")
            await button.click(trial=True)
            await button.press("Enter")
            await expect(
                timer.get_by_role("button", name=focus + " " + kind)
            ).to_be_focused()
        if not side:
            await confirm_finish(page)
            decision = page.get_by_role("dialog", name="Finish with a running timer?")
            keep = decision.get_by_role("button", name="Keep training")
            await expect(keep).to_be_focused()
            await page.route("**/finish", lambda route: route.abort(), times=1)
            await decision.get_by_role("button", name="Discard timer and finish").press(
                "Enter"
            )
            await expect(decision.get_by_role("status")).to_contain_text("Try again")
            await expect(decision.get_by_role("status")).to_have_css(
                "font-size", "20px" if phase == "status" else "14px"
            )
            await keep.press("Enter")
        stop = timer.get_by_role("button", name="Stop " + kind)
        await marked_controls(stop, phase == "actions")
        await stop.press("Enter")
        await expect(timer).to_contain_text("Stopped")
        assert ("✚" in await timer.inner_text()) == (phase == "script")


async def open_details(scope, phase):
    await expect(
        scope.get_by_text(
            ("◆ " if phase == "duration" else "") + "Duration", exact=True
        )
    ).to_be_visible()
    await scope.get_by_text(
        ("✎ " if phase == "details" else "") + "More details", exact=True
    ).click()
    await marked_controls(
        scope.locator("input:visible, textarea:visible"), phase == "fields"
    )
    minutes = scope.get_by_label("Minutes", exact=True)
    notes = scope.get_by_label("Effort notes")
    distance = scope.get_by_label("Distance · m")
    return minutes, notes, distance


async def check_recorded(row, duration, phase):
    await expect(row.get_by_text("Recorded result", exact=True)).to_be_visible()
    await expect(row.get_by_role("term").first).to_be_visible()
    for term in await row.get_by_role("term").all():
        assert ("✦" in await term.inner_text()) == (phase == "label")
    mark = "★" if phase == "value" else ""
    values = row.get_by_role("definition")
    await expect(values.nth(0)).to_have_text(duration + mark)
    await expect(values.nth(1)).to_have_text("500 m" + mark)
    for value in await values.all():
        assert (await value.inner_text()).endswith("★") == (phase == "value")
    await expect(
        row.get_by_text("Warmup", exact=True).filter(visible=True)
    ).to_be_visible()


async def save_and_correct(page, phase):
    row = page.locator('[data-exercise-card][data-name="Rowing"]')
    minutes, notes, distance = await open_details(row, phase)
    await row.get_by_label("Seconds", exact=True).fill("00")
    await page.get_by_role("button", name="Save effort").press("Enter")
    invalid = row.get_by_text("Duration must be greater than zero.")
    await expect(invalid).to_have_css(
        "font-size", "20px" if phase == "status" else "14px"
    )
    await minutes.fill("2")
    await distance.fill("500")
    await notes.fill("Warmup")
    await page.get_by_role("button", name="Save effort").press("Enter")
    last = page.get_by_title("Edit last result")
    await expect(last).to_contain_text("02:00")
    await jump_to(row)
    await check_recorded(row, "2:00", phase)
    await last.click()
    dialog = page.get_by_role("dialog")
    minutes, notes, distance = await open_details(dialog, phase)
    await expect(minutes).to_have_value("02")
    await expect(distance).to_have_value("500")
    await expect(notes).to_have_value("Warmup")
    await minutes.fill("3")
    await page.route("**/cardio/*/edit", lambda route: route.abort(), times=1)
    await dialog.get_by_role("button", name="Save changes").press("Enter")
    await expect(dialog.get_by_role("alert")).to_contain_text("Try again")
    retry = dialog.get_by_role("button", name="Retry changes")
    await expect(retry).to_be_focused()
    await expect(minutes).to_have_value("3")
    await expect(distance).to_have_value("500")
    await page.keyboard.press("Enter")
    await expect(dialog).to_be_hidden()
    await check_recorded(row, "3:00", phase)
    await page.reload()
    await jump_to(row)
    await check_recorded(row, "3:00", phase)


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [390, 1280])
async def test_effort_timer_propagation(
    browser, browser_app, theme, width, monkeypatch, timer_styles
):
    program, workout, cookie = prepare_workout(
        browser_app["database_url"],
        "Effort timers",
        personal=True,
        positions=[
            {"Side Plank": dict(sets=1, seconds=30, side="separate")},
            {"Rowing": dict(sets=None, reps=None, targets={"duration": 120})},
        ],
    )
    page = await signed_in_page(
        browser, {**browser_app, "session_cookie": cookie}, width
    )
    page.set_default_timeout(4000)
    await page.add_init_script(f"localStorage.setItem('theme','{theme}')")
    url = f"{browser_app['base_url']}/programs/{program}/workouts/{workout}"

    async def visit(phase=False):
        await page.goto(url)
        await start_workout(page.get_by_role("button", name="Start"))
        await expect(page.locator("html")).to_have_class(
            "light" if theme == "light" else ""
        )
        order = page.get_by_role("button", name="Order", exact=True)
        control = await order.screenshot(animations="disabled")
        await exercise_timers(page, phase)
        await save_and_correct(page, phase)
        assert (await page.request.post(page.url + "/abandon")).ok
        return control

    baseline = await visit()
    loader = templates.env.loader
    for phase, (token, change) in {
        "clock": ("<strong></strong>", "<strong></strong><span>★</span>"),
        "duration": ("Duration</legend>", "◆ Duration</legend>"),
        "details": (" More details ", " ✎ More details "),
        "label": ('<dt class="text-faint">', '<dt class="text-faint">✦ '),
        "value": next(iter(MEASUREMENT_SUFFIX.items())),
        "status": (
            'class="block text-sm" role="status"',
            'class="block text-xl" role="status"',
        ),
    }.items():
        name = "components/forms.html" if phase == "status" else "sessions/_cardio.html"
        source, _, _ = loader.get_source(templates.env, name)
        assert source.count(token) == 1
        overlay = ChoiceLoader(
            [DictLoader({name: source.replace(token, change)}), loader]
        )
        with monkeypatch.context() as patch:
            patch.setattr(templates, "env", templates.env.overlay(loader=overlay))
            assert await visit(phase) == baseline
    for phase, stylesheet in timer_styles.items():
        await page.route(
            "**/static/styles.css*",
            lambda route: route.fulfill(
                path=stylesheet, headers={"cache-control": "no-store"}
            ),
        )
        assert await visit(phase) == baseline
        await page.unroute("**/static/styles.css*")
    script = Path("app/frontend/static/cardio-timers.js").read_text()
    token = 'clock.querySelector("strong").textContent = '
    assert script.count(token) == 1
    await page.route(
        "**/static/cardio-timers.js*",
        lambda route: route.fulfill(
            body=script.replace(token, token + '"✚" + ', 1),
            content_type="text/javascript",
            headers={"cache-control": "no-store"},
        ),
    )
    assert await visit("script") == baseline
    await page.unroute("**/static/cardio-timers.js*")
    assert await visit() == baseline
    await page.close()
