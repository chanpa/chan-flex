"""Rehearse shared Exercise editor changes in the running application."""

import asyncio

import pytest
from browser_helpers import signed_in_page
from jinja2 import ChoiceLoader, DictLoader
from playwright.async_api import expect
from ui_probe import build_by_source

from app.frontend import templates

pytestmark = pytest.mark.asyncio(loop_scope="session")


def editor_markup():
    loader = templates.env.loader
    edits = {
        "components/exercise_editor.html": (
            "}} Private",
            "New Exercise",
            "Exercise name",
            "Supported measurements",
            "Required equipment",
            "Muscle groups",
            "Role guide",
        ),
        "components/editor_fields.html": ("Set target", "Activity", "Instructions"),
        "components/forms.html": ("{{ legend }}",),
        "exercises/_requirements.html": ("Select all items needed",),
    }
    for path, labels in edits.items():
        source, _, _ = loader.get_source(templates.env, path)
        for label in labels:
            assert source.count(label) == 1, (path, label)
            source = source.replace(label, label + " ◆")
        overlay = ChoiceLoader([DictLoader({path: source}), loader])
        yield path, templates.env.overlay(loader=overlay)
    path = "components/ui.html"
    source, _, _ = loader.get_source(templates.env, path)
    source = source.replace(
        "{{ label }}\n    </label>",
        "{{ label }}{% if compact %} ◆{% endif %}\n    </label>",
    )
    yield (
        path,
        templates.env.overlay(
            loader=ChoiceLoader([DictLoader({path: source}), loader])
        ),
    )


@pytest.fixture(scope="module")
def editor_styles(tmp_path_factory):
    def style(sheet, selector, declaration):
        start = selector + " {"
        return sheet, start, start + " " + declaration

    return build_by_source(
        tmp_path_factory,
        [
            style("base.css", '.form-feedback[role="alert"]', "letter-spacing:3px;"),
            (
                "base.css",
                "display:block; min-width:0; border-radius:10px;",
                "display:block; min-width:0; border-radius:21px;",
            ),
            style(
                "base.css", ".panel[data-density=draft]", "outline:2px dashed magenta;"
            ),
            style("base.css", ".checkbox-option[data-compact]", "letter-spacing:2px;"),
            (
                "editors.css",
                "max-height:none; border:none;",
                "max-height:none; border:3px dotted magenta;",
            ),
            style("editors.css", ".draft-role", "letter-spacing:1px;"),
        ],
    )


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [390, 1280])
async def test_exercise_editor_propagates_shared_designs(
    browser, browser_app, theme, width, editor_styles, monkeypatch
):
    page = await signed_in_page(browser, browser_app, width)
    await page.add_init_script(f"localStorage.setItem('theme','{theme}')")
    page.set_default_timeout(4000)
    base = browser_app["base_url"]

    workout = await page.request.post(base + "/workouts", form={"name": "Saved plan"})
    assert workout.ok

    async def compare(phase):
        edited = phase == "base.css"
        controls = []
        marker = " ◆" if phase == "components/forms.html" else ""

        async def labels(scope, *expected):
            visible = (await scope.locator("body").inner_text()).casefold()
            for label in expected:
                assert label.casefold() in visible, (phase, label)
                source = "components/exercise_editor.html"
                if label in ("Set target", "Activity", "Instructions"):
                    source = "components/editor_fields.html"
                if label == "Select all items needed":
                    source = "exercises/_requirements.html"
                assert ((label + " ◆").casefold() in visible) == (phase == source), (
                    phase,
                    label,
                )

        async def fields(editor, *names):
            for field in names:
                control = editor.locator(f'[name="{field}"]')
                await expect(control).to_be_visible()
                await expect(control).to_have_css(
                    "border-radius", "21px" if edited else "10px"
                )

        async def choices(scope, legend):
            group = scope.get_by_role("group", name=legend + marker, exact=True)
            await expect(group).to_be_visible()
            spacing = await group.evaluate("el => getComputedStyle(el).letterSpacing")
            assert (spacing == "1px") == (phase == "editors.css"), (legend, spacing)

        async def checkboxes(scope, name, compact):
            styles = await scope.locator(f'input[name="{name}"]:visible').evaluate_all("""boxes =>
                boxes.map(box => {
                    const label = box.labels[0];
                    return [label.innerText.endsWith("◆"), getComputedStyle(label).letterSpacing === "2px"];
                })""")
            changed = phase == "components/ui.html" and compact
            assert styles and all(
                pair == [changed, edited and compact] for pair in styles
            ), (
                name,
                styles,
            )

        async def requirements(scope, compact):
            await labels(scope, "Select all items needed")
            plates = scope.get_by_role("checkbox", name="Plates")
            await expect(plates).to_be_checked()
            await checkboxes(scope, "requirements", compact)

        async def exercise(editor, name):
            await expect(editor.locator("html")).to_have_css("color-scheme", theme)
            await labels(
                editor, "Private", "New Exercise", "Muscle groups", "Role guide"
            )
            panels = editor.locator("main .panel")
            await expect(panels).to_have_count(2)
            for panel in await panels.all():
                await expect(panel).to_have_css(
                    "outline-style", "dashed" if edited else "none"
                )
            await choices(editor, "Track by")
            title = editor.get_by_label("Exercise name")
            save = editor.get_by_role("button", name="Create exercise")
            controls.append(
                await save.evaluate("""button => {
                const style = getComputedStyle(button);
                return [button.innerHTML,style.color,style.backgroundColor,style.borderRadius];
            }""")
            )
            await title.fill(name)
            await editor.get_by_label("Instructions").fill("Steady pace")
            await editor.get_by_label("Set target").select_option("seconds")
            await editor.get_by_role("combobox", name="Equipment").select_option(
                "barbell"
            )
            await editor.get_by_role("button", name="Secondary", exact=True).click()
            arm = editor.get_by_role("button", name="Forearms")
            await arm.click()

            async def reject(message):
                await save.click()
                error = editor.get_by_role("alert")
                await expect(error).to_have_text(message)
                await expect(error).to_be_focused()
                spacing = await error.evaluate(
                    "node => getComputedStyle(node).letterSpacing"
                )
                assert (spacing == "3px") == edited, (name, message, spacing)
                await expect(editor.get_by_label("Instructions")).to_have_value(
                    "Steady pace"
                )

            await reject("At least one primary muscle is required")
            await labels(editor, "Set target", "Required equipment", "Role guide")
            await fields(editor, "strength_unit", "equipment", "category")
            await expect(arm).to_contain_text("Secondary")
            secondary = "rgb(255, 0, 255)" if phase == "script" else "rgb(250, 204, 21)"
            swatch = editor.get_by_role("button", name="Secondary", exact=True).locator(
                "i"
            )
            await expect(swatch).to_have_css("background-color", secondary)
            guide = editor.get_by_role("term").filter(has_text="Secondary")
            assert (
                await guide.evaluate(
                    "el => getComputedStyle(el, '::before').backgroundColor"
                )
                == secondary
            )
            arms = editor.locator('svg use[href$="#forearm_back"]')
            await expect(arms).to_have_count(2)
            for region in await arms.all():
                await expect(region).to_have_css("fill", secondary)
            await expect(editor.get_by_label("Set target")).to_have_value("seconds")
            await editor.get_by_role("radio", name="Cardio").check()
            await expect(editor.get_by_label("Set target")).to_be_hidden()
            await expect(arm).to_be_hidden()
            await labels(editor, "Activity")
            await fields(editor, "activity_type")
            await reject("Select an activity type")
            await expect(title).to_have_value(name)
            activity = editor.get_by_label("Activity")
            await activity.select_option("other")
            distance = editor.get_by_role("checkbox", name="Distance")
            await distance.check()
            await title.fill("")
            await reject("Name is required")
            await labels(
                editor,
                "Activity",
                "Supported measurements",
                "Exercise name",
                "Instructions",
            )
            await fields(
                editor,
                "activity_type",
                "name",
                "description",
                "instructions",
                "video_url",
            )
            await (
                editor.locator("summary").filter(has_text="Required equipment").click()
            )
            await requirements(editor, True)
            await checkboxes(editor, "measurements", True)
            await expect(activity).to_have_value("other")
            await expect(distance).to_be_checked()
            await expect(
                editor.get_by_role("combobox", name="Equipment")
            ).to_have_value("barbell")
            await title.fill(name)
            await save.click()

        async def embedded(parent, name):
            opener = parent.get_by_role("button", name="New private Exercise")
            await opener.click()
            editor = parent.frame_locator('iframe[title="New private Exercise"]')
            await expect(editor.get_by_label("Exercise name")).to_be_focused()
            dialog = parent.get_by_role("dialog", name="New private Exercise")
            await expect(dialog).to_have_css(
                "border-style", "dotted" if phase == "editors.css" else "none"
            )
            await editor.get_by_label("Exercise name").press("Escape")
            await expect(opener).to_be_focused()
            await opener.click()
            await exercise(editor, name)

        await page.goto(base + "/exercises/new")
        name = f"Library {phase}"
        await exercise(page, name)
        await page.get_by_role("link", name=name).click()
        await page.get_by_text("Edit required equipment").click()
        await requirements(page, False)

        await page.goto(workout.url)
        await page.locator("#exercise-search").fill("Outdoor Walk")
        await (
            page.locator("#exercise-results")
            .get_by_text("Planning Outdoor Walk")
            .click()
        )
        await page.locator("#target-duration").fill("12:00")
        await page.locator("#target-notes").fill("Steady")
        name = f"Saved plan {phase}"
        await embedded(page, name)
        await expect(page.locator("#selected-exercise-name")).to_have_text(name)
        await expect(page.locator("#target-duration")).to_have_value("12:00")
        await expect(page.locator("#target-notes")).to_have_value("Steady")

        await page.goto(f"{base}/programs/{browser_app['program_id']}/workouts/new")
        await choices(page, "Program role")
        for area in ("workouts", "programs"):
            await page.goto(f"{base}/{area}/new")
            draft = page
            if area == "programs":
                await page.get_by_role("button", name="New workout").click()
                draft = page.frame_locator("#child-editor iframe")
                await choices(draft, "Program role")
            await draft.get_by_label("Workout Name").fill("Unsaved work")
            add = draft.get_by_role("button", name="Add exercises")
            await add.click()
            for item in ("Playwright Bench Press", "Playwright Back Squat"):
                await draft.get_by_role("button", name=item).click()
            await draft.get_by_role("button", name="Add 2 exercises").click()
            load = draft.get_by_label("Load (kg)").first
            notes = draft.get_by_label("Coaching notes").first
            await load.fill("52.5")
            await notes.fill("Pause")
            await add.click()
            name = f"{area} {phase}"
            await embedded(draft, name)
            await expect(draft.locator(".draft-choice")).to_contain_text(
                ["Playwright Bench Press", "Playwright Back Squat", name]
            )
            await expect(draft.get_by_label("Workout Name")).to_have_value(
                "Unsaved work"
            )
            await expect(load).to_have_value("52.5")
            await expect(notes).to_have_value("Pause")
        await page.goto(base + "/exercises?search=" + name)
        await page.get_by_role("link", name=name).click()
        await expect(page.get_by_text("Distance (km)", exact=True)).to_be_visible()
        await expect(page.get_by_text("Steady pace").first).to_be_visible()
        await page.get_by_text("Edit required equipment").click()
        await requirements(page, False)
        return controls

    async def change_secondary_color(route):
        response = await route.fetch()
        source = await response.text()
        palette = "const colors = JSON.parse(editor.dataset.colors);"
        await route.fulfill(
            content_type="text/javascript",
            body=source.replace(palette, palette + ' colors.secondary = "#ff00ff";', 1),
        )

    baseline = await compare("original")
    pattern = "**/static/styles.css*"
    script = "**/static/exercise-editor.js*"
    for phase, env in editor_markup():
        with monkeypatch.context() as patch:
            patch.setattr(templates, "env", env)
            assert await compare(phase) == baseline, phase
    for sheet, path in editor_styles.items():
        await page.route(
            pattern,
            lambda route: route.fulfill(
                path=path, headers={"cache-control": "no-store"}
            ),
        )
        assert await compare(sheet) == baseline, sheet
        await page.unroute(pattern)
    await page.route(script, change_secondary_color)
    assert await compare("script") == baseline
    await page.unroute(script)
    assert await compare("restored") == baseline


@pytest.mark.parametrize("embedded", [False, True])
async def test_exercise_save_once(browser, browser_app, embedded):
    page = await signed_in_page(browser, browser_app)
    base = browser_app["base_url"]
    if embedded:
        workout = await page.request.post(base + "/workouts", form={"name": "Walk"})
        await page.goto(workout.url)
        await page.get_by_role("button", name="New private Exercise").click()
        editor = page.frame_locator('iframe[title="New private Exercise"]')
    else:
        await page.goto(base + "/exercises/new")
        editor = page
    await editor.get_by_role("radio", name="Cardio").check()
    await editor.get_by_label("Activity").select_option("walking")
    await editor.get_by_label("Exercise name").fill("Quiet walk")
    save = editor.get_by_role("button", name="Create exercise", exact=True)
    url = await save.evaluate("button => button.form.action")
    # Keep the native form observable while Chromium awaits its response.
    if not embedded:
        await save.evaluate("""button => {
            const target = document.createElement("iframe");
            target.hidden = true;
            target.name = button.form.target = "exercise-result";
            document.body.append(target);
        }""")
    attempts = []
    release = asyncio.Event()

    async def hold(route):
        attempts.append(route.request.method)
        await release.wait()
        await route.fulfill(status=503 if embedded else 204)

    await page.route(url, hold)
    try:
        async with page.expect_request(url):
            await save.evaluate("button => button.click()")
        await expect(save).to_be_disabled()
        await expect(save).to_have_accessible_name("Create exercise")
        await expect(save).to_have_attribute("aria-busy", "true")
        assert await save.evaluate("""button => {
            let prevented = false;
            button.ownerDocument.defaultView.addEventListener("submit", event => {
                prevented = event.defaultPrevented;
            }, {once: true});
            button.form.requestSubmit();
            return prevented;
        }""")
        saving = editor.get_by_role("status").filter(has_text="Saving…")
        await expect(saving).to_be_visible()
        assert attempts == ["POST"]
    finally:
        release.set()
    if embedded:
        await expect(
            editor.get_by_text("Unable to save. Please retry.")
        ).to_be_focused()
        await expect(saving).to_have_count(0)
        await expect(save).to_be_enabled()
        await expect(save).to_have_attribute("aria-busy", "false")
        await expect(editor.get_by_label("Exercise name")).to_have_value("Quiet walk")
        await page.unroute(url, hold)
        await save.click()
        await expect(page.locator("#selected-exercise-name")).to_have_text("Quiet walk")
    await page.close()
