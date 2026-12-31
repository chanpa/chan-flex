"""Compare production picker markup before, during and after a disposable edit."""

import asyncio
import os
import subprocess
import sys

import pytest
from browser_helpers import signed_in_page
from jinja2 import ChoiceLoader, DictLoader
from playwright.async_api import expect
from ui_probe import build_probe

from app.frontend import templates

pytestmark = pytest.mark.asyncio(loop_scope="session")


async def press(scope, name):
    await scope.get_by_role("button", name=name, exact=True).press("Enter")


def probes():
    loader = templates.env.loader
    for phase, before, after in (
        ("title", "</b", " ★</b"),
        ("count", "{{ count }}", "✦ {{ count }}"),
        ("undo", "Undo replacement", "Undo replacement ◉"),
        ("heading", "</h2>", " ◆</h2>"),
        ("search", 'placeholder="Search ', 'placeholder="Find '),
        ("replace", "Replace draft", "Replace draft ●"),
    ):
        path = (
            "components/template_picker.html"
            if phase == "undo"
            else "components/picker.html"
        )
        source, _, _ = loader.get_source(templates.env, path)
        assert before in source
        overlay = ChoiceLoader(
            [DictLoader({path: source.replace(before, after, 1)}), loader]
        )
        yield phase, templates.env.overlay(loader=overlay)


@pytest.fixture(scope="module")
def picker_styles(tmp_path_factory):
    start = ".draft-picker {"
    return build_probe(
        tmp_path_factory, start, start + " outline: 3px dotted magenta;", "editors.css"
    )


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [390, 1280])
async def test_picker_propagation(
    browser, browser_app, theme, width, monkeypatch, picker_styles
):
    base = browser_app["base_url"]
    url = browser_app["database_url"].replace("sqlite:", "sqlite+aiosqlite:")
    subprocess.run(
        [sys.executable, "-m", "seed_catalog", "default"],
        env={**os.environ, "DATABASE_URL": url},
        check=True,
    )
    page = await signed_in_page(browser, browser_app, width)
    page.set_default_timeout(4000)
    await page.add_init_script(f"localStorage.setItem('theme','{theme}')")
    for collection, name in (
        ("programs", "Beginner local"),
        ("workouts", "Full Body local"),
    ):
        assert (await page.request.post(f"{base}/{collection}", form={"name": name})).ok

    assert (
        await page.request.post(
            base + "/exercises",
            form={
                "exercise_type": "cardio",
                "activity_type": "swimming",
                "name": "Planning Treadmill Walk",
            },
        )
    ).ok

    async def compare(phase=None):
        records = []

        async def check(dialog, *, workouts=False):
            await expect(dialog).to_have_css(
                "outline-style", "dotted" if phase == "css" else "none"
            )
            titles = dialog.locator(".order-result:visible b")
            await expect(titles.first).to_be_visible()
            values = await titles.all_inner_texts()
            assert all(value.endswith("★") == (phase == "title") for value in values), (
                values
            )
            details = await dialog.locator(
                ".order-result:visible small"
            ).all_inner_texts()
            assert len(details) == len(values)
            assert all(
                ("✦" in detail) == (phase == "count" and workouts) for detail in details
            )
            records.append(
                await titles.evaluate_all("""nodes => nodes.map(node => {
                const style = getComputedStyle(node);
                return [style.color,style.fontSize,style.fontWeight];
            })""")
            )
            heading = dialog.get_by_role("heading").first
            assert (await heading.inner_text()).endswith("◆") == (phase == "heading")
            placeholder = await dialog.get_by_role("searchbox").get_attribute(
                "placeholder"
            )
            assert placeholder.startswith("Find " if phase == "search" else "Search ")
            records.append(
                await dialog.get_by_role(
                    "button", name="Cancel"
                ).evaluate("""button => {
               const style = getComputedStyle(button);
               return [button.innerHTML,style.width,style.backgroundColor,style.borderRadius];
            }""")
            )
            records.append([value.removesuffix(" ★") for value in values])

        await page.goto(base + "/programs/new")
        await expect(page.locator("html")).to_have_css("color-scheme", theme)
        dialog = page.get_by_role("dialog")
        await press(page, "Add existing")
        await check(dialog, workouts=True)
        local = dialog.get_by_role("button", name="Full Body local")
        await expect(local).to_contain_text("Library")
        await local.press("Enter")
        await press(dialog, "Discover")
        await dialog.get_by_role("searchbox").fill("Squat")
        await check(dialog, workouts=True)
        await dialog.get_by_role("button", name="Full Body A · Squat and Bench").press(
            "Enter"
        )
        await dialog.get_by_role("searchbox").fill("")
        await press(dialog, "Library")
        await expect(local).to_have_attribute("aria-pressed", "true")
        await local.press("Enter")
        await local.press("Enter")
        await expect(local.locator("i")).to_have_text("2")
        await press(dialog, "Cancel")
        await expect(page.locator("#placements summary")).to_have_count(0)
        await expect(page.get_by_role("button", name="Add existing")).to_be_focused()

        async def templates_for(editor, kind, query):
            name = editor.get_by_label(f"{kind} Name")
            await name.fill("Unsaved work")
            opener = editor.get_by_role("button", name="Use template")
            records.append(
                await opener.evaluate("""button => {
                const style = getComputedStyle(button);
                return [button.innerHTML,style.color,style.fontSize,style.outlineStyle];
            }""")
            )
            await opener.click()
            picker = editor.get_by_role("dialog")
            search = picker.get_by_role("searchbox")
            await search.fill("missing results")
            await expect(picker.get_by_role("status")).to_have_text(
                "No templates found."
            )
            await search.fill(query)
            for source in ("Discover", "Library"):
                await press(picker, source)
                await check(picker, workouts=kind == "Workout")
                result = picker.get_by_role("button", name=f"Preview {query}").first
                await result.press("Enter")
                label = "Replace draft ●" if phase == "replace" else "Replace draft"
                await expect(
                    picker.get_by_role("button", name=label, exact=True)
                ).to_be_visible()
                await expect(
                    picker.get_by_role("heading", name="Template preview")
                ).to_have_text(
                    "Template preview ◆" if phase == "heading" else "Template preview"
                )
                await press(picker, "Back")
                await expect(result).to_be_focused()
                await expect(search).to_have_value(query)
                await expect(name).to_have_value("Unsaved work")
            await result.press("Enter")
            await press(picker, label)
            await expect(name).not_to_have_value("Unsaved work")
            await press(
                editor, "Undo replacement ◉" if phase == "undo" else "Undo replacement"
            )
            await expect(name).to_have_value("Unsaved work")

        async def exercises(editor):
            picker = editor.get_by_role("dialog")
            await press(editor, "Add exercises")
            rows = picker.locator("[data-key]")
            await expect(rows).to_have_count(20)
            await check(picker)
            await rows.first.press("Enter")
            await page.route(
                "**/exercises/search?*", lambda route: route.abort(), times=1
            )
            await press(picker, "Show more")
            await picker.get_by_role("button", name="Retry").press("Enter")
            await expect(rows).to_have_count(40)
            await expect(rows.first).to_have_attribute("aria-pressed", "true")
            await check(picker)
            await rows.first.press("Enter")
            search = picker.get_by_role("searchbox")
            await search.fill("Playwright Bench")
            bench = picker.get_by_role("button", name="Playwright Bench Press")
            await expect(bench).to_be_visible()
            await check(picker)
            await bench.press("Enter")
            await press(picker, "Library")
            await expect(picker.get_by_text("No matches", exact=False)).to_be_visible()
            await search.fill("Planning Treadmill Walk")
            walk = picker.get_by_role("button", name="Planning Treadmill Walk")
            await expect(walk).to_contain_text("Private")
            await check(picker)
            await walk.press("Enter")
            await press(picker, "Discover")
            await expect(walk).to_contain_text("Incline")
            await expect(walk).to_have_attribute("aria-pressed", "false")
            await check(picker)
            await walk.press("Enter")
            await press(picker, "Library")
            await expect(walk).to_have_attribute("aria-pressed", "true")
            await walk.press("Enter")
            await expect(
                picker.get_by_role("button", name="Add 2 exercises")
            ).to_be_enabled()
            await walk.press("Enter")
            await expect(walk.locator("i")).to_have_text("3")
            await press(picker, "Add 3 exercises")
            choices = editor.locator(".draft-choice")
            await expect(choices).to_have_count(3)
            await expect(choices.first).to_contain_text("Playwright Bench Press")
            await expect(choices.nth(1)).to_contain_text("Incline")
            await expect(choices.last).to_contain_text("Private")
            await editor.get_by_role("button", name="Add alternative").first.click()
            await search.fill("Planning Treadmill Walk")
            await expect(walk).to_be_visible()
            await check(picker)
            await walk.press("Enter")
            await expect(picker).to_be_hidden()
            await expect(choices).to_have_count(4)
            await choices.first.get_by_role("button", name="Replace exercise").click()
            await search.fill("Playwright Bench")
            await expect(bench).to_be_visible()
            await check(picker)
            await press(picker, "Cancel")
            await expect(choices).to_have_count(4)
            await expect(choices.first).to_contain_text("Playwright Bench Press")

        await templates_for(page, "Program", "Beginner")
        await press(page, "New workout")
        child = page.frame_locator("#child-editor iframe")
        await templates_for(child, "Workout", "Full Body")
        await exercises(child)
        await page.goto(base + "/workouts/new")
        await templates_for(page, "Workout", "Full Body")
        await exercises(page)
        return records

    baseline = await compare()
    for phase, env in probes():
        with monkeypatch.context() as patch:
            patch.setattr(templates, "env", env)
            assert await compare(phase) == baseline, phase
    pattern = "**/static/styles.css*"
    await page.route(pattern, lambda route: route.fulfill(path=picker_styles))
    assert await compare("css") == baseline
    await page.unroute(pattern)
    assert await compare() == baseline


async def test_latest_picker_query(browser, browser_app):
    page = await signed_in_page(browser, browser_app, 390)
    await page.goto(browser_app["base_url"] + "/workouts/new")
    await press(page, "Add exercises")
    picker = page.get_by_role("dialog")
    search = picker.get_by_role("searchbox")
    bench = picker.get_by_role("button", name="Playwright Bench Press")
    walk = picker.get_by_role("button", name="Planning Treadmill Walk")
    slow = asyncio.get_running_loop().create_future()
    await page.route(
        "**/exercises/search?*q=Treadmill&*",
        lambda route: slow.set_result(route),
        times=1,
    )
    await search.fill("Treadmill")
    route = await asyncio.wait_for(slow, timeout=5)
    response = await route.fetch()
    assert any(
        item["name"] == "Planning Treadmill Walk"
        for item in (await response.json())["items"]
    )
    await expect(picker.get_by_text("Searching…")).to_be_visible()
    await search.fill("Playwright Bench")
    await expect(bench).to_be_visible()
    await route.fulfill(response=response)
    await page.evaluate(
        "new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)))"
    )
    await expect(walk).to_have_count(0)
    await bench.press("Enter")
    await press(picker, "Add 1 exercise")
    await press(page, "Add alternative")
    await search.fill("New private test")
    await press(picker, "New private Exercise")
    editor = page.frame_locator('iframe[title="New private Exercise"]')
    await expect(editor.get_by_label("Exercise Name")).to_have_value("New private test")
    await press(editor, "Cancel")
    await expect(page.get_by_role("dialog", name="New private Exercise")).to_be_hidden()
    await expect(search).to_have_value("New private test")
    await search.fill("Treadmill")
    await expect(walk).to_be_visible()
    await expect(walk).not_to_have_attribute("aria-pressed")
    await walk.press("Enter")
    await expect(page.locator(".draft-choice")).to_have_count(2)
