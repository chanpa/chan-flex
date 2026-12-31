"""Rehearse review changes in both training dialogs and the logged summary."""

from pathlib import Path

import pytest
from browser_helpers import signed_in_page, start_workout
from jinja2 import ChoiceLoader, DictLoader
from playwright.async_api import expect
from ui_probe import build_probe
from workout_helpers import prepare_workout

from app.frontend import templates

pytestmark = pytest.mark.asyncio(loop_scope="session")


@pytest.fixture(scope="module")
def decision_styles(tmp_path_factory):
    return build_probe(
        tmp_path_factory,
        ".finish-actions { display:grid;",
        ".finish-actions { display:grid; outline:3px dotted magenta;",
        "sessions.css",
    )


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [390, 1280])
async def test_training_review_propagation(
    browser, browser_app, theme, width, monkeypatch, decision_styles
):
    program, workout, cookie = prepare_workout(
        browser_app["database_url"],
        "Training review",
        personal=True,
        positions=[{"Goblet Squat": dict(sets=1, reps=8)}],
    )
    page = await signed_in_page(
        browser, {**browser_app, "session_cookie": cookie}, width
    )
    page.set_default_timeout(4000)
    await page.add_init_script(f"localStorage.setItem('theme','{theme}')")
    url = f"{browser_app['base_url']}/programs/{program}/workouts/{workout}"
    dialog = page.get_by_role("dialog")
    options = page.get_by_role("button", name="Workout options")

    async def visit(edited=False, *, script=False, styled=False):
        async def totals(scope):
            term = scope.get_by_role("term").filter(has_text="Duration")
            await expect(term).to_be_visible()
            assert ("★" in await term.inner_text()) == edited

        async def cancel(opener, expected):
            await expect(dialog.locator("[data-results]")).to_have_text(expected)
            keep = dialog.get_by_role("button", name="Keep training")
            assert ("◆" in await keep.inner_text()) == edited
            await expect(dialog.locator(".finish-actions")).to_have_css(
                "outline-style", "dotted" if styled else "none"
            )
            await keep.press("Enter")
            await expect(opener).to_be_focused()

        await page.goto(url)
        await start_workout(page.get_by_role("button", name="Start"))
        await expect(page.locator("html")).to_have_class(
            "light" if theme == "light" else ""
        )
        control = await page.get_by_role("button", name="Order", exact=True).screenshot(
            animations="disabled"
        )
        await options.press("Enter")
        await dialog.get_by_role("button", name="Workout notes").press("Enter")
        notes = dialog.get_by_role("textbox", name="Session notes")
        await expect(notes).to_be_focused()
        assert ("✎" in await dialog.inner_text()) == edited
        await notes.fill("Steady")
        await dialog.get_by_role("button", name="Done").press("Enter")
        await expect(options).to_be_focused()

        finish = page.get_by_role("button", name="Finish Workout", exact=True)
        await finish.press("Enter")
        await totals(dialog)
        assert ("✎" in await dialog.inner_text()) == edited
        await expect(notes).to_have_value("Steady")
        await notes.fill("Steady tempo")
        await cancel(finish, "0 saved results" + (" ✚" if script else ""))
        await page.get_by_role("spinbutton", name="Weight").fill("10")
        await page.get_by_role("spinbutton", name="Reps").fill("8")
        await page.get_by_role("button", name="Log set 1").press("Enter")
        logged = page.get_by_role("region", name="All exercises logged")
        await totals(logged)
        await expect(logged).to_contain_text("80 kg")
        entry = logged.get_by_role("button", name="Review Goblet Squat")
        assert ("✦" in await entry.inner_text()) == edited
        await entry.press("Enter")
        await expect(dialog).to_contain_text("10 kg · 8 reps")
        await page.keyboard.press("Escape")
        await expect(entry).to_be_focused()

        await page.get_by_role("button", name="Order", exact=True).press("Enter")
        await dialog.get_by_role("link", name="Jump to Goblet Squat").press("Enter")
        await page.get_by_role("button", name="Back to review").press("Enter")
        await expect(logged).to_be_focused()
        assert ("✦" in await entry.inner_text()) == edited

        count = "1 saved result" + (" ✚" if script else "")
        await options.press("Enter")
        await dialog.get_by_role("button", name="Discard workout").press("Enter")
        await cancel(options, count)
        dock = page.locator("#log-effort")
        await dock.press("Enter")
        await totals(dialog)
        await expect(dialog).to_contain_text("80 kg")
        await expect(notes).to_have_value("Steady tempo")
        assert ("✎" in await dialog.inner_text()) == edited
        await cancel(dock, count)
        await options.press("Enter")
        await dialog.get_by_role("button", name="Discard workout").press("Enter")
        async with page.expect_navigation():
            await dialog.get_by_role("button", name="Discard workout").press("Enter")
        return control

    baseline = await visit()
    loader = templates.env.loader
    name = "sessions/_review.html"
    source, _, _ = loader.get_source(templates.env, name)
    for token, replacement in {
        "Duration</dt>": "Duration ★</dt>",
        "Keep training": "◆ Keep training",
        "Session notes · optional": "✎ Session notes · optional",
        "<b></b>": "✦<b></b>",
    }.items():
        assert source.count(token) == 1
        source = source.replace(token, replacement)
    with monkeypatch.context() as patch:
        overlay = ChoiceLoader([DictLoader({name: source}), loader])
        patch.setattr(templates, "env", templates.env.overlay(loader=overlay))
        assert await visit(True) == baseline
    script = Path("app/frontend/static/active-session.js").read_text()
    token = '" saved results");'
    assert script.count(token) == 1
    await page.route(
        "**/static/active-session.js*",
        lambda route: route.fulfill(
            body=script.replace(token, '" saved results") + " ✚";'),
            content_type="text/javascript",
            headers={"cache-control": "no-store"},
        ),
    )
    assert await visit(script=True) == baseline
    await page.unroute("**/static/active-session.js*")
    await page.route(
        "**/static/styles.css*",
        lambda route: route.fulfill(
            path=decision_styles, headers={"cache-control": "no-store"}
        ),
    )
    assert await visit(styled=True) == baseline
    await page.unroute("**/static/styles.css*")
    assert await visit() == baseline
    await page.close()
