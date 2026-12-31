"""Rehearse Workout editor changes in Chromium."""

import asyncio
import json

import pytest
from browser_helpers import signed_in_page
from jinja2 import ChoiceLoader, DictLoader
from playwright.async_api import expect
from ui_probe import build_probes

from app.frontend import templates

pytestmark = pytest.mark.asyncio(loop_scope="session")


async def open_draft(page, base, nested):
    if nested:
        await page.goto(base + "/programs/new")
        await page.get_by_role("button", name="New workout").click()
        return page.frame_locator("#child-editor iframe")
    await page.goto(base + "/workouts/new")
    return page


@pytest.mark.parametrize("nested", [False, True])
async def test_workout_save_retry(browser, browser_app, nested):
    page = await signed_in_page(browser, browser_app, 320, height=568)
    base = browser_app["base_url"]
    draft = await open_draft(page, base, nested)
    name = draft.get_by_label("Workout name")
    await expect(name).to_be_visible()
    root = draft.locator("html")
    await root.evaluate("el=>el.style.fontSize='150%'")
    actions = draft.locator(".draft-actions")
    await expect(actions).to_be_in_viewport(ratio=1)
    await expect(root).to_have_css("font-size", "24px")
    await name.fill("Retry workout")
    await draft.get_by_role("button", name="Add exercises").click()
    await draft.get_by_role("button", name="Playwright Bench Press").click()
    await draft.get_by_role("button", name="Add 1 exercise").click()
    reps = draft.get_by_label("Reps", exact=True)
    await reps.fill("12")
    identity = await draft.locator('[name="draft_id"]').input_value()
    save = draft.get_by_role(
        "button", name="Add to program" if nested else "Create workout"
    )
    url = base + ("/workouts/validate-draft" if nested else "/workouts")
    release = asyncio.Event()
    attempts = []

    async def hold(route):
        attempts.append(route.request.post_data)
        if len(attempts) == 1:
            await release.wait()
            await route.abort()
        else:
            await route.continue_()

    await expect(save).to_be_in_viewport(ratio=1)
    await page.route(url, hold)
    try:
        async with page.expect_request(url):
            await save.click()
        await expect(save).to_be_disabled()
        await expect(save).to_have_attribute("aria-busy", "true", timeout=1000)
        await expect(
            draft.get_by_role("status").filter(has_text="Saving…")
        ).to_be_visible()
        await save.evaluate("button => button.form.requestSubmit()")
    finally:
        release.set()
    await expect(draft.get_by_text("Unable to save. Please retry.")).to_be_visible()
    await expect(save).to_be_enabled()
    await expect(save).to_have_attribute("aria-busy", "false")
    await expect(actions).to_be_in_viewport(ratio=1)
    await expect(save).to_be_in_viewport(ratio=1)
    await reps.focus()
    await expect(reps).to_be_in_viewport(ratio=1)
    field = await reps.bounding_box()
    assert field["y"] + field["height"] <= (await actions.bounding_box())["y"]
    await expect(reps).to_have_value("12")
    await save.click()
    if nested:
        await expect(page.locator("#placements summary")).to_contain_text(
            "Retry workout"
        )
    else:
        await expect(page.get_by_role("button", name="Start workout")).to_be_visible()
    assert len(attempts) == 2
    assert identity and all(identity in body for body in attempts)


async def test_nested_edits_during_validation(browser, browser_app):
    page = await signed_in_page(browser, browser_app, 390)
    base = browser_app["base_url"]
    draft = await open_draft(page, base, nested=True)
    await draft.get_by_label("Workout name").fill("Evening training")
    await draft.get_by_role("button", name="Add exercises").click()
    await draft.get_by_role("button", name="Playwright Bench Press").click()
    await draft.get_by_role("button", name="Add 1 exercise").click()
    await draft.get_by_label("Reps", exact=True).fill("12")
    identity = draft.locator('[name="draft_id"]')
    original = await identity.input_value()
    save = draft.get_by_role("button", name="Add to program")
    role = draft.get_by_role("radio", name="Supplementary")
    notes = draft.get_by_label("Notes · optional")
    url = base + "/workouts/validate-draft"
    release = asyncio.Event()

    async def hold(route):
        response = await route.fetch()
        await release.wait()
        await route.fulfill(response=response)

    await page.route(url, hold, times=1)
    async with page.expect_response(url) as validation:
        try:
            async with page.expect_request(url):
                await save.click()
            await role.check()
            await notes.fill("Warm up first")
        finally:
            release.set()
    assert (await validation.value).ok
    await expect(save).to_be_enabled()
    await expect(draft.get_by_text("save again.", exact=False)).to_be_visible()
    placement = page.locator("#placements summary")
    await expect(placement).to_have_count(0)
    await save.click()
    await expect(placement).to_have_count(1)
    await expect(placement).to_contain_text("Supplementary")
    await placement.click()
    await page.get_by_role("button", name="Edit workout").click()
    await expect(identity).to_have_value(original)
    await expect(role).to_be_checked()
    await expect(notes).to_have_value("Warm up first")


def editor_markup():
    loader = templates.env.loader
    for path, labels in {
        "components/workout_editor.html": (
            "Use template",
            "Add from Library",
            '<p class="tag">',
            '{{ icon("down",17) }}',
        ),
        "workouts/_covers.html": ("Cover {{ i+1 }}",),
        "components/forms.html": ("Workout name",),
    }.items():
        source, _, _ = loader.get_source(templates.env, path)
        for label in labels:
            assert source.count(label) == 1, (path, label)
            source = source.replace(label, label + " ◆")
        if path == "components/workout_editor.html":
            source = source.replace("icon(symbol,17)", 'icon("check",17)')
        overlay = ChoiceLoader([DictLoader({path: source}), loader])
        yield path, templates.env.overlay(loader=overlay)


@pytest.fixture(scope="module")
def editor_styles(tmp_path_factory):
    return build_probes(
        tmp_path_factory,
        [
            (
                "editors.css",
                selector + " {",
                selector + " { outline:3px dotted magenta;",
            )
            for selector in (
                ".draft-hero",
                ".draft-covers label",
                ".draft-row",
                "#positions .draft-targets label",
            )
        ],
    )


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [390, 1280])
async def test_workout_editor_propagates_shared_designs(
    browser, browser_app, theme, width, editor_styles, monkeypatch
):
    page = await signed_in_page(browser, browser_app, width)
    await page.add_init_script(f"localStorage.setItem('theme','{theme}')")
    page.set_default_timeout(4000)
    base = browser_app["base_url"]
    program = f"{base}/programs/{browser_app['program_id']}"
    placement = f"{program}/workouts/{browser_app['workout_id']}"
    press = {"exercise_id": browser_app["exercise_id"], "sets": "2", "reps": "8"}
    personal = await page.request.post(
        base + "/workouts",
        form={
            "name": "Press twice",
            "positions": json.dumps([[press], [dict(press, reps="15")]]),
        },
    )
    assert personal.ok
    hold = await page.request.post(
        base + "/exercises",
        form={
            "name": "Midday hold",
            "equipment": "bodyweight",
            "category": "strength",
            "strength_unit": "seconds",
            "muscles[0][muscle]": "chest",
            "muscles[0][role]": "primary",
        },
    )
    assert hold.ok

    async def change_generated_controls(route):
        response = await route.fetch()
        source = await response.text()
        for original, changed in (
            ("label.textContent = title;", 'label.textContent = title + " ◆";'),
            (
                "title.textContent = selection.name;",
                'title.textContent = selection.name + " ◆";',
            ),
            ("Add a cue or note…", "Add a cue or note… ◆"),
            ("b.append(workoutIcon(symbol));", 'b.append(workoutIcon(symbol), "◆");'),
            ('"Position " + String', '"Position ◆ " + String'),
            ('"Varies by choice"', '"Varies by choice ◆"'),
            ('+ " min"', '+ " min ◆"'),
        ):
            source = source.replace(original, changed, 1)
        await route.fulfill(content_type="text/javascript", body=source)

    async def compare(phase=None):
        def suffix(source):
            return " ◆" if phase == source else ""

        markup = phase == "components/workout_editor.html"
        marker = suffix("script")
        controls = []

        async def outlined(nodes):
            values = await nodes.evaluate_all(
                "els=>els.map(el=>getComputedStyle(el).outlineStyle)"
            )
            assert values and all(
                (v == "dotted") == (phase == "styles") for v in values
            ), values

        async def marked(nodes, expected=None):
            if expected is None:
                expected = phase == "script"
            values = await nodes.evaluate_all(
                "els=>els.map(el=>el.textContent.includes('◆'))"
            )
            assert values and all(value == expected for value in values), (
                nodes,
                values,
            )

        async def symbols(scope):
            check = await scope.locator(
                ".draft-actions [type=submit] path"
            ).get_attribute("d")
            icons = scope.locator(
                "#toggle-targets path, #positions summary .tag path, "
                "#positions summary .draft-exercise > svg:last-child path, "
                "#positions button[aria-label='Replace exercise'] path, "
                "#positions details > button path"
            )
            paths = await icons.evaluate_all("nodes=>nodes.map(n=>n.getAttribute('d'))")
            assert paths and all((path == check) == markup for path in paths), paths

        async def rows(scope, *, plan=False):
            await outlined(scope.locator(".draft-row"))
            await marked(
                scope.locator(
                    ".draft-row button[data-up],.draft-row button[data-down]"
                ),
                markup,
            )
            if not plan:
                await symbols(scope)
                await marked(scope.locator("#positions summary .tag"))
                await outlined(scope.locator(".draft-targets label"))
                await marked(scope.locator(".draft-targets label"))
                await marked(scope.locator(".draft-exercise"))
                await marked(scope.get_by_role("button", name="Add alternative"))
                await marked(scope.get_by_role("button", name="Replace exercise"))
                notes = scope.get_by_label("Coaching notes")
                placeholders = await notes.evaluate_all(
                    "nodes=>nodes.map(n=>n.placeholder)"
                )
                assert placeholders and all(
                    text == "Add a cue or note…" + marker for text in placeholders
                )

        async def covers(scope):
            options = scope.get_by_role("radio", name="Cover")
            await expect(options).to_have_count(6)
            assert await options.evaluate_all("nodes=>nodes.map(n=>n.ariaLabel)") == [
                f"Cover {number}" + suffix("workouts/_covers.html")
                for number in range(1, 7)
            ]
            await scope.get_by_label("Cover 4").check()
            await outlined(scope.locator(".draft-covers label:not(:has(:checked))"))

        async def heading(scope, *, plan=False, editing=False):
            await expect(scope.locator("html")).to_have_css("color-scheme", theme)
            await outlined(scope.locator(".draft-hero"))
            await marked(scope.locator(".draft-hero .tag"), markup)
            await covers(scope)
            if not (plan and editing):
                await expect(
                    scope.get_by_role("button", name="Use template", exact=False)
                ).to_have_accessible_name(
                    "Use template" + suffix("components/workout_editor.html")
                )
            if not plan:
                await expect(
                    scope.get_by_label("Workout name")
                ).to_have_accessible_name(
                    "Workout name" + suffix("components/forms.html")
                )
            controls.append(
                await scope.locator(
                    ".draft-actions button[type=submit]"
                ).evaluate("""el=>{
                const style=getComputedStyle(el);
                return [el.innerHTML,style.color,style.backgroundColor,style.outlineStyle,style.borderRadius];
            }""")
            )

        await page.goto(program + "/edit")
        await heading(page, plan=True, editing=True)
        await rows(page, plan=True)
        await page.goto(program + "/workouts/new")
        await heading(page)
        await expect(
            page.get_by_role(
                "heading",
                name="Add from Library" + suffix("components/workout_editor.html"),
                exact=True,
            )
        ).to_be_visible()
        for url in (placement, personal.url):
            await page.goto(url)
            await page.locator("summary").filter(has_text="Edit Workout").click()
            await covers(page)
            await page.goto(url + "/draft")
            await heading(page, editing=True)
            await page.get_by_role("button", name="Expand all targets").click()
            await rows(page)
        await expect(
            page.get_by_label("Reps" + marker, exact=True).first
        ).to_have_value("8")
        await expect(page.get_by_label("Reps" + marker, exact=True).last).to_have_value(
            "15"
        )
        for nested in (False, True):
            draft = await open_draft(page, base, nested)
            await heading(draft)
            await draft.get_by_label("Workout name").fill("Midday training")
            await draft.get_by_role("button", name="Add exercises").click()
            await draft.get_by_role("button", name="Playwright Bench Press").click()
            await draft.get_by_role("button", name="Library", exact=True).click()
            await draft.get_by_role("button", name="Midday hold").click()
            await draft.get_by_role("button", name="Add 2 exercises").click()
            await draft.get_by_role("button", name="Expand all targets").click()
            await draft.get_by_label("Seconds" + marker, exact=True).fill("47")
            await draft.get_by_role("button", name="Add alternative").first.click()
            await draft.get_by_label("Search Exercises").fill("Planning Treadmill Walk")
            await draft.get_by_role("button", name="Planning Treadmill Walk").click()
            await rows(draft)
            await draft.get_by_role("button", name="Move choice up").last.press("Enter")
            await expect(draft.locator(".draft-choice :focus")).to_contain_text(
                "Planning Treadmill Walk"
            )
            await draft.get_by_label("Duration (hh:mm:ss)").fill("12:00")
            count = draft.locator("#draft-count")
            await expect(count).to_have_text("2 exercises · Varies by choice" + marker)
            await draft.get_by_role("button", name="Remove choice").last.press("Enter")
            await expect(count).to_have_text("2 exercises · 3 sets · 12 min" + marker)
            await draft.get_by_role("button", name="Undo removal").press("Enter")
            await draft.get_by_role("button", name="Collapse targets").click()
            await symbols(draft)
            await expect(draft.locator("#positions summary")).to_contain_text(
                ["12 min" + marker, "47s"]
            )
            if nested:
                await draft.get_by_role("button", name="Add to program").click()
                await expect(page.locator("#placements summary")).to_contain_text(
                    "Midday training"
                )
                await heading(page, plan=True)
                await rows(page, plan=True)
        return controls

    baseline = await compare()
    pattern = "**/static/styles.css*"
    script = "**/static/workout-draft.js*"
    for phase, env in editor_markup():
        with monkeypatch.context() as patch:
            patch.setattr(templates, "env", env)
            assert await compare(phase) == baseline, phase
    await page.route(pattern, lambda route: route.fulfill(path=editor_styles))
    assert await compare("styles") == baseline
    await page.unroute(pattern)
    await page.route(script, change_generated_controls)
    assert await compare("script") == baseline
    await page.unroute(script)
    assert await compare() == baseline
