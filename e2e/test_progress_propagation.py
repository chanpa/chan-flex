"""Rehearse a shared edit through full Progress pages and live HTMX swaps."""

import re

import pytest
from browser_helpers import signed_in_page
from jinja2 import ChoiceLoader, DictLoader
from playwright.async_api import expect

from app.frontend import templates

pytestmark = pytest.mark.asyncio(loop_scope="session")


def edited_templates(env):
    edits = {}
    switch = '{{ short_labels.get(label,label) if name=="metric" else label }}'
    for path, changes in {
        "progress/_controls_script.html": {"Apply range": "Apply dates"},
        "progress/_controls.html": {
            '"Choose " ~': '"Pick " ~',
            '"From",start_date': '"Starts on",start_date',
            "<span>Filter</span>": "<span>Scope</span>",
            switch: f"<u>{switch}</u>",
            "No results in this range": "•No results in this range",
        },
        "progress/_focused.html": {"{% if first != last %}": "•{% if first != last %}"},
    }.items():
        source, _, _ = env.loader.get_source(env, path)
        for token, replacement in changes.items():
            assert source.count(token) == 1, (path, token)
            source = source.replace(token, replacement)
        edits[path] = source
    return env.overlay(loader=ChoiceLoader([DictLoader(edits), env.loader]))


async def check_switch(group, edited):
    labels = group.get_by_role("button").locator("u")
    if edited:
        await expect(labels).to_have_count(await group.get_by_role("button").count())
        await expect(labels.first).to_have_css("text-decoration-line", "underline")
    else:
        await expect(labels).to_have_count(0)


async def check_controls(page, kind, period, edited, width):
    mark = "•" if edited else ""
    if kind in ("overview", "program") and period == "1Y":
        focused = page.locator("#focused-sessions")
        await expect(focused.get_by_role("heading", level=2)).to_have_text(
            re.compile(r"^\s*" + mark + r"\s*\w")
        )
    if period == "Custom":
        empty = page.get_by_role("heading", name=re.compile("No results in this range"))
        await expect(empty).to_have_text(mark + "No results in this range")
    if kind != "overview":
        await page.get_by_role("button", name=f"Choose {kind}", exact=True).click()
        picker = page.get_by_role("dialog")
        title = ("Pick" if edited else "Choose") + (
            " an " if kind == "exercise" else " a "
        )
        await expect(picker.get_by_role("heading")).to_have_text(title + kind)
        await page.keyboard.press("Escape")
        if kind != "workout":
            toggle = page.get_by_role("button", name="Filter", exact=True)
            if width == 390:
                await expect(toggle).to_have_text("Scope" if edited else "Filter")
                await toggle.click()
                await expect(toggle).to_have_attribute("aria-expanded", "true")
            else:
                await expect(toggle).to_be_hidden()

    if kind == "overview" or period != "Custom":
        group = "Frequency interval" if kind == "overview" else "Chart measure"
        await check_switch(page.get_by_role("group", name=group), edited)


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [390, 1280])
async def test_progress_propagation(browser, browser_app, theme, width, monkeypatch):
    page = await signed_in_page(browser, browser_app, width)
    await page.add_init_script(f"localStorage.setItem('theme','{theme}')")
    base = browser_app["base_url"] + "/progress"
    day = browser_app["current_session_local_date"]
    original = templates.env
    headings = {}
    for phase in ("baseline", "edit", "restore"):
        edited = phase == "edit"
        monkeypatch.setattr(
            templates, "env", edited_templates(original) if edited else original
        )
        for kind in ("overview", "program", "workout", "exercise"):
            path = (
                "?"
                if kind == "overview"
                else f"/{kind}s?{kind}_id={browser_app[kind + '_id']}&"
            )
            if kind in ("overview", "program"):
                path += f"focus_start={day}&focus_end={day}&"
            response = await page.goto(base + path + "range=1y")
            await expect(page.locator("html")).to_have_css("color-scheme", theme)
            for period in ("1Y", "Custom", "4W"):
                assert response.ok
                body = await response.text()
                assert body.count("Apply dates") == int(edited)
                assert body.count("Apply range") == int(not edited)
                # The native GET and the dialog share one pair of date fields.
                assert body.count("Starts on") == 2 * int(edited)
                assert 'id="progress-view"' in body
                assert ("<h1" in body) == (period == "1Y")
                switch = page.get_by_role("group", name="Period")
                await expect(switch.get_by_role("button", pressed=True)).to_have_text(
                    period
                )
                await check_switch(switch, edited)
                heading = await page.get_by_role(
                    "heading", level=1, name="Progress"
                ).screenshot()
                if phase == "baseline":
                    headings[kind, period] = heading
                else:
                    assert heading == headings[kind, period], (phase, kind, period)

                await check_controls(page, kind, period, edited, width)
                custom = switch.get_by_role("button", name="Custom")
                await custom.click()
                dates = page.get_by_role("dialog", name="Custom dates")
                apply = dates.get_by_role(
                    "button", name="Apply dates" if edited else "Apply range"
                )
                await expect(apply).to_be_visible()
                start = dates.get_by_label("Starts on" if edited else "From")
                await expect(start).to_be_visible()
                if period == "Custom":
                    await expect(start).to_have_value("2000-01-03")
                    await expect(dates.get_by_label("Through")).to_have_value(
                        "2000-01-09"
                    )
                if period == "1Y":
                    await start.fill("2000-01-03")
                    await dates.get_by_label("Through").fill("2000-01-09")
                    action = apply
                else:
                    await page.keyboard.press("Escape")
                    await expect(custom).to_be_focused()
                    if period == "4W":
                        break
                    action = switch.get_by_role("button", name="4W")
                async with page.expect_response(
                    lambda r: r.request.headers.get("hx-request") == "true"
                ) as swap:
                    await action.click()
                response = await swap.value
