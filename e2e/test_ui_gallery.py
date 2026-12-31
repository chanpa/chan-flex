import os
import shutil
import subprocess
import sys
from contextlib import contextmanager
from pathlib import Path

import pytest
from browser_helpers import signed_in_page
from jinja2 import ChoiceLoader, FileSystemLoader
from playwright.async_api import expect
from ui_probe import input_dialog_probe as input_dialog_probe

from app.frontend import templates

pytestmark = pytest.mark.asyncio(loop_scope="session")
ROOT = Path(__file__).resolve().parents[1]


@contextmanager
def serving(root):
    with subprocess.Popen(
        [sys.executable, "scripts/gallery.py", "--port", "0"],
        cwd=root,
        stdout=subprocess.PIPE,
        text=True,
        env={"PATH": os.environ["PATH"]},
    ) as server:
        try:
            url = server.stdout.readline().strip()
            assert url.startswith("http://127.0.0.1:")
            yield url
        finally:
            server.terminate()


@pytest.fixture
def gallery():
    with serving(ROOT) as url:
        yield url


async def test_gallery_search_and_focus(browser, gallery):
    page = await browser.new_page(viewport={"width": 1440, "height": 900})
    await page.goto(gallery)
    await page.get_by_role("searchbox").fill("submit")
    await page.get_by_role("link", name="primary-action").click()
    assert page.url == gallery + "#primary-action"
    await page.reload()
    await expect(page.get_by_role("link", name="Source", exact=True)).to_have_attribute(
        "href",
        "https://github.com/chanpa/chan-flex/blob/main/app/frontend/base.css#L153",
    )
    frame = page.frame_locator("iframe")
    button = frame.get_by_role("button", name="Save workout")
    colors = set()
    for theme in ("Dark", "Light"):
        await page.get_by_label("Theme").select_option(label=theme)
        for width in ("390", "1280"):
            await page.get_by_label("Width").select_option(width)
            await expect(button).to_be_visible()
            assert await button.evaluate("() => innerWidth") == int(width)
            colors.add(
                await button.evaluate("() => getComputedStyle(document.body).color")
            )
            await page.get_by_label("Width").focus()
            await page.keyboard.press("Tab")
            await expect(button).to_be_focused()
            await expect(button).to_have_css("outline-width", "2px")
    assert len(colors) == 2
    await page.get_by_label("Example state").select_option(label="Disabled")
    await expect(button).to_be_disabled()


@pytest.fixture
def gallery_copy(tmp_path):
    for folder in ("scripts", "docs", "app/frontend"):
        shutil.copytree(ROOT / folder, tmp_path / folder)
    return tmp_path


def template_phases(root, monkeypatch, component, before, after):
    """Serve the same disposable source to the application and gallery."""
    directory = root / "app/frontend/templates"
    source = directory / "components" / component
    original = source.read_text()
    assert original.count(before) == 1
    env = templates.env
    loader = ChoiceLoader([FileSystemLoader(directory), env.loader])
    for phase in ("baseline", "edit", "restore"):
        source.write_text(
            original.replace(before, after) if phase == "edit" else original
        )
        monkeypatch.setattr(templates, "env", env.overlay(loader=loader))
        with serving(root) as url:
            yield phase, url


DRAFT_TITLE = "<strong>{{ title }}"
MARKED_TITLE = "<strong>◆ {{ title }}"


async def check_prompt(scope, title, marker):
    prompt = scope.get_by_text(title).filter(visible=True)
    await expect(prompt).to_be_visible()
    actual = await prompt.inner_text()
    assert actual == marker + title, (
        f"{title}: expected {marker + title!r}, saw {actual!r}"
    )


async def test_missed_draft_caller(browser, browser_app, gallery_copy, monkeypatch):
    # The registry and styles stay untouched. Freeze just the Workout caller
    # at its original markup before editing the live implementation.
    components = gallery_copy / "app/frontend/templates/components"
    original = (components / "draft_actions.html").read_text()
    (components / "frozen.html").write_text(original)
    caller = components / "workout_editor.html"
    caller.write_text(
        caller.read_text().replace(
            '"components/draft_actions.html" import draft_items',
            '"components/frozen.html" import draft_items',
        )
    )
    page = await signed_in_page(browser, browser_app, 390)
    for phase, _ in template_phases(
        gallery_copy, monkeypatch, "draft_actions.html", DRAFT_TITLE, MARKED_TITLE
    ):
        marker = "◆ " if phase == "edit" else ""
        await page.goto(browser_app["base_url"] + "/programs/new")
        await check_prompt(page, "Build your rotation", marker)
        await page.goto(browser_app["base_url"] + "/workouts/new")
        title = "Choose your first exercise"
        await expect(page.get_by_text(title)).to_have_css("font-size", "18px")
        if marker:
            with pytest.raises(
                AssertionError, match="Choose your first exercise: expected '◆"
            ):
                await check_prompt(page, title, marker)
        else:
            await check_prompt(page, title, marker)


@pytest.mark.parametrize("theme", ["Light", "Dark"])
@pytest.mark.parametrize("width", [390, 1280])
async def test_gallery_empty_drafts(
    browser, browser_app, gallery_copy, monkeypatch, theme, width
):
    page = await browser.new_page(viewport={"width": 1440, "height": 900})
    frame = page.frame_locator("iframe")
    editor = await signed_in_page(browser, browser_app, width)
    await editor.add_init_script(f"localStorage.setItem('theme','{theme.lower()}')")
    index = (
        (gallery_copy / "docs/ui.md")
        .read_text()
        .split("### draft-empty\n")[1]
        .split("### ")[0]
    )
    assert "Build a rotation" in index and "choose the first Exercise" in index
    assert "program_editor.html" in index and "workout_editor.html" in index
    assert "gallery/draft-empty.html" in index
    assert index.split("**Consumers**")[1].count("draft_actions.html#L") == 2

    controls = {}
    for phase, url in template_phases(
        gallery_copy, monkeypatch, "draft_actions.html", DRAFT_TITLE, MARKED_TITLE
    ):
        marker = "◆ " if phase == "edit" else ""
        await page.goto(url)
        await page.get_by_role("searchbox").fill("empty Program")
        await page.get_by_role("link", name="draft-empty", exact=True).click()
        await page.get_by_label("Theme").select_option(label=theme)
        await page.get_by_label("Width").select_option(str(width))
        for variant, title, action in (
            ("Program", "Build your rotation", "New workout"),
            ("Workout", "Choose your first exercise", "Add exercises"),
        ):
            await page.get_by_label("Example state").select_option(label=variant)
            await editor.goto(browser_app["base_url"] + f"/{variant.lower()}s/new")
            for scope in (editor, frame):
                await check_prompt(scope, title, marker)
                button = scope.get_by_role("button", name=action, exact=True)
                await expect(button).to_be_visible()
                assert await button.evaluate("() => innerWidth") == width
                await expect(scope.locator("html")).to_have_css(
                    "color-scheme", theme.lower()
                )
                style = await button.evaluate("""button => {
                    const {color,backgroundColor,font} = getComputedStyle(button);
                    return [button.innerText,color,backgroundColor,font];
                }""")
                if phase == "baseline":
                    controls[scope, variant] = style
                assert controls[scope, variant] == style

            if variant == "Program":
                await editor.get_by_role("button", name="New workout").click()
                await check_prompt(
                    editor.frame_locator("#child-editor iframe"),
                    "Choose your first exercise",
                    marker,
                )
        await editor.goto(
            browser_app["base_url"]
            + "/programs/"
            + browser_app["program_id"]
            + "/workouts/new"
        )
        await check_prompt(editor, "Choose your first exercise", marker)


async def test_gallery_template_and_navigation(browser, gallery):
    page = await browser.new_page()
    frame = page.frame_locator("iframe")
    await page.goto(gallery + "#library-empty")
    await expect(frame.get_by_text("No saved Workouts yet.")).to_be_visible()
    await frame.get_by_role("link", name="Discover Workouts").click()
    await page.get_by_label("Example state").select_option(label="Filtered")
    await expect(frame.get_by_text("No matches", exact=True)).to_be_visible()
    await frame.get_by_role("button", name="Clear search").click()
    await expect(frame.get_by_text("No matches", exact=True)).to_be_visible()
    await page.goto(gallery + "#main-navigation")
    for width in ("390", "1280"):
        await page.get_by_label("Width").select_option(width)
        await expect(frame.get_by_role("link", name="Library")).to_be_visible()


async def test_gallery_picker(browser, gallery):
    page = await browser.new_page()
    frame = page.frame_locator("iframe")
    await page.goto(gallery + "#picker-row")
    state = page.get_by_label("Example state")
    await expect(state).to_be_visible()
    await state.select_option(label="Loading")
    await expect(frame.get_by_text("Searching…")).to_be_disabled()
    await state.select_option(label="Empty")
    await expect(frame.get_by_text("No matches.", exact=False)).to_be_visible()
    await state.select_option(label="Retry")
    await frame.get_by_role("button", name="Could not load workouts. Retry").click()
    await expect(frame.get_by_role("button", name="Select workouts")).to_be_disabled()
    await frame.get_by_role("button", name="Sample circuit").click()
    await page.locator("iframe").scroll_into_view_if_needed()
    await frame.get_by_role("button", name="Add 1 workout").click()
    await expect(frame.get_by_text("Added Sample circuit")).to_be_visible()


async def test_gallery_recovery_cannot_save(browser, gallery):
    page = await browser.new_page()
    requests = []
    page.on("request", lambda r: requests.append((r.method, r.url)))
    await page.goto(gallery + "#rest-preview")
    frame = page.frame_locator("iframe")
    field = frame.get_by_role("spinbutton")
    await expect(field).to_be_visible()
    await expect(frame.get_by_role("status")).to_contain_text("Return 4 Jun")
    await page.get_by_label("Example state").select_option(label="Validation error")
    await expect(field).to_have_value("-1")
    await expect(frame.get_by_role("status")).to_be_empty()
    await field.fill("0")
    await expect(frame.get_by_role("status")).to_contain_text("No delay")
    await page.locator("iframe").scroll_into_view_if_needed()
    await frame.get_by_role("button", name="Save rest days").click()
    await page.keyboard.press("Escape")
    await expect(frame.get_by_role("dialog")).to_have_count(0)
    await expect(frame.get_by_role("button", name="Recovery")).to_be_focused()
    assert all(method == "GET" and url.startswith(gallery) for method, url in requests)
    assert (await page.request.post(gallery + "programs/demo/rest")).status == 404


async def test_gallery_tracks_new_example_and_production_edit(browser, gallery_copy):
    registry = gallery_copy / "docs/ui.toml"
    with registry.open("a") as out:
        out.write("""
[component.preview]
purpose = "Choose how to display results"
scope = "Library"
status = "current"
source = "components/collections.html:113"
example = "components/collections.html:161"
consumer = "results("
verify = "e2e/test_ui_gallery.py::test_gallery_tracks_new_example_and_production_edit"
inputs = "collection and count"
variants = "library or catalog"
states = "Grid and List"
constraints = "Use plural collection names"
alternatives = "Collection tabs"
gallery = ["Three Workouts"]
""")
    (gallery_copy / "docs/gallery/preview.html").write_text(
        '{% from "components/collections.html" import results %}{{ results("Workouts", 3) }}'
    )
    component = gallery_copy / "app/frontend/templates/components/collections.html"
    page = await browser.new_page()
    for label in ("Grid view", "Mosaic view"):
        with serving(gallery_copy) as url:
            await page.goto(url)
            await page.get_by_role("searchbox").fill("display results")
            await page.get_by_role("link", name="preview", exact=True).click()
            state = page.get_by_label("Example state")
            await expect(state).to_be_visible()
            frame = page.frame_locator("iframe")
            await expect(frame.get_by_role("button", name=label)).to_be_visible()
            await page.get_by_role("searchbox").fill("submit")
            await page.get_by_role("link", name="primary-action").click()
            await expect(state).to_contain_text("Disabled")
            await state.select_option(label="Disabled")
            await expect(
                frame.get_by_role("button", name="Save workout")
            ).to_be_disabled()
        if label == "Grid view":
            component.write_text(
                component.read_text().replace(
                    '("Grid","Dashboard")', '("Mosaic","Dashboard")'
                )
            )


async def test_gallery_busy_action(browser, gallery):
    page = await browser.new_page()
    await page.goto(gallery + "#primary-action")
    state = page.get_by_label("Example state")
    await expect(state).to_contain_text("Busy")
    await state.select_option(label="Busy")
    frame = page.frame_locator("iframe")
    button = frame.get_by_role("button", name="Save workout")
    await expect(button).to_be_disabled()
    await expect(button).to_have_attribute("aria-busy", "true")
    await expect(frame.get_by_role("status")).to_have_text("Saving…")


async def test_gallery_examples_load(browser, gallery):
    page = await browser.new_page()
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("response", lambda r: errors.append(r.url) if r.status >= 400 else None)
    await page.goto(gallery)
    entries = (
        page.get_by_role("list", name="Registered components")
        .get_by_role("listitem")
        .filter(has_not_text="No live example")
    )
    for link in await entries.get_by_role("link").all():
        await link.click()
        await expect(
            page.get_by_role("heading", name=await link.inner_text())
        ).to_be_visible()
        state = page.get_by_label("Example state")
        for name in await state.locator("option").all_text_contents():
            case = f"{await link.inner_text()} / {name}"
            async with page.expect_event("framenavigated") as navigation:
                await state.select_option(label=name)
            frame = await navigation.value
            await frame.wait_for_load_state()
            assert await frame.locator("body").inner_text(), case
            assert not errors, (case, errors)


async def test_gallery_form_actions(browser, gallery):
    page = await browser.new_page()
    frame = page.frame_locator("iframe")
    await page.goto(gallery + "#action")
    state = page.get_by_label("Example state")
    button = frame.get_by_role("button", name="Preview")
    await expect(button).to_have_attribute("type", "button")
    await button.press("Enter")
    await expect(frame.get_by_role("status")).to_be_empty()
    await state.select_option(label="Submit")
    await frame.get_by_role("button", name="Save").press("Enter")
    await expect(frame.get_by_role("status")).to_have_text("Submitted")
    await state.select_option(label="Link")
    await expect(frame.get_by_role("link", name="Return")).to_have_attribute(
        "href", "#return"
    )
    await state.select_option(label="Cancel")
    await frame.get_by_role("button", name="Cancel").press("Enter")
    await expect(frame.get_by_role("dialog")).to_have_count(0)
    await page.goto(gallery + "#checkbox")
    box = frame.get_by_role("checkbox", name="Equipment")
    await box.press("Space")
    await expect(box).not_to_be_checked()
    await page.goto(gallery + "#feedback")
    await state.select_option(label="Retry")
    await expect(frame.get_by_role("alert")).to_contain_text("retry")
    await state.select_option(label="Success")
    await expect(frame.get_by_role("status")).to_have_text("Saved")


@pytest.mark.parametrize("theme", ["Light", "Dark"])
@pytest.mark.parametrize("width", ["390", "1280"])
async def test_input_dialog_examples(
    browser, gallery, rounder_input_dialog, theme, width
):
    page = await browser.new_page(viewport={"width": 1440, "height": 900})
    frame = page.frame_locator("iframe")
    pattern = "**/static/styles.css*"
    for radius in ("20px", "32px", "20px"):
        if radius == "32px":
            await page.route(
                pattern, lambda route: route.fulfill(path=rounder_input_dialog)
            )
        else:
            await page.unroute(pattern)
        await page.goto(gallery + "#input-dialog")
        await page.reload()
        await page.get_by_label("Theme").select_option(label=theme)
        await page.get_by_label("Width").select_option(width)
        for state, title, role, label, value, invalid in (
            ("Text", "Name a group", "textbox", "Group name", "Saturday", ""),
            ("Number", "Set a limit", "spinbutton", "Participants", "8", "0"),
        ):
            await page.get_by_label("Example state").select_option(label=state)
            trigger = frame.get_by_role("button", name=title)
            await trigger.click()
            dialog = frame.get_by_role("dialog", name=title)
            assert await dialog.evaluate("() => innerWidth") == int(width)
            assert await dialog.evaluate(
                "() => document.documentElement.classList.contains('light')"
            ) == (theme == "Light")
            await expect(dialog).to_have_css("border-radius", radius)
            field = dialog.get_by_role(role, name=label)
            await expect(field).to_be_focused()
            await expect(field).to_have_value(value)
            await field.fill(invalid)
            await dialog.get_by_role("button", name="Save").click()
            await expect(field).to_be_focused()
            await dialog.get_by_role("button", name="Close").click()
            await expect(trigger).to_be_focused()
            await trigger.click()
            await expect(field).to_have_value(value)
            await page.keyboard.press("Escape")
            await expect(trigger).to_be_focused()


@pytest.mark.parametrize("theme", ["Light", "Dark"])
@pytest.mark.parametrize("width", [390, 1280])
async def test_input_dialog_dismissal(
    browser, browser_app, gallery_copy, monkeypatch, theme, width
):
    editor = await signed_in_page(browser, browser_app, width)
    await editor.add_init_script(f"localStorage.setItem('theme','{theme.lower()}')")
    page = await browser.new_page(viewport={"width": 1440, "height": 900})
    frame = page.frame_locator("iframe")

    async def dismiss(surface, scope, trigger, changed):
        await trigger.click()
        dialog = scope.get_by_role("dialog")
        field = dialog.locator("input")
        await expect(field).to_be_focused()
        value = await field.input_value()
        await field.fill("17")
        box = await scope.locator("html").bounding_box()
        await surface.mouse.click(box["x"] + 2, box["y"] + 2)
        await expect(dialog).to_be_visible(visible=changed)
        if changed:
            await expect(field).to_have_value("17")
            await surface.keyboard.press("Escape")
        await expect(trigger).to_be_focused()
        await trigger.click()
        await expect(field).to_have_value(value)
        await dialog.get_by_role("button", name="Close").click()
        await expect(trigger).to_be_focused()

    for phase, url in template_phases(
        gallery_copy,
        monkeypatch,
        "input_dialog.html",
        'closedby="any"',
        'closedby="closerequest"',
    ):
        changed = phase == "edit"
        await editor.goto(
            browser_app["base_url"] + "/programs/" + browser_app["program_id"]
        )
        await dismiss(
            editor, editor, editor.get_by_role("button", name="Recovery"), changed
        )
        progression = editor.get_by_role("button", name="Progression")
        await progression.click()
        await editor.mouse.click(2, 2)
        await expect(progression).to_be_focused()
        await page.goto(url + "#input-dialog")
        await page.get_by_label("Theme").select_option(label=theme)
        await page.get_by_label("Width").select_option(str(width))
        for state, title in (("Text", "Name a group"), ("Number", "Set a limit")):
            await page.get_by_label("Example state").select_option(label=state)
            await dismiss(page, frame, frame.get_by_role("button", name=title), changed)
