import re
from datetime import date, datetime

import pytest
from browser_helpers import signed_in_page, submit_once
from jinja2 import ChoiceLoader, DictLoader
from playwright.async_api import expect
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from ui_probe import build_by_source

from app.db.models import Exercise, Program, ProgramRun, Workout
from app.frontend import templates

pytestmark = pytest.mark.asyncio(loop_scope="session")


@pytest.mark.parametrize("width", [390, 1280])
async def test_program_preferences(browser, browser_app, width):
    page = await signed_in_page(browser, browser_app, width)
    page.set_default_timeout(4000)
    await page.goto(browser_app["base_url"] + "/discover/programs/beginner-5x5")
    await page.get_by_role("button", name="Follow Program").press("Enter")
    open_setup = page.get_by_role("button", name="Equipment")
    await expect(open_setup).to_be_enabled()
    await open_setup.press("Enter")
    field = page.get_by_role("combobox", name="My setup")
    await field.select_option("barbell")
    await submit_once(page, "Save setup")
    await expect(open_setup).to_be_enabled()
    await open_setup.press("Enter")
    await expect(field).to_have_value("barbell")
    await field.select_option("bodyweight")
    await page.keyboard.press("Escape")
    await expect(open_setup).to_be_focused()
    await expect(open_setup).to_be_enabled()
    await open_setup.press("Enter")
    await expect(field).to_have_value("barbell")
    await expect(page.get_by_role("progressbar")).to_be_visible()
    await page.keyboard.press("Escape")
    progression = page.get_by_role("button", name="Progression")
    await progression.press("Enter")
    notes = page.get_by_label("How will this Program change?")
    await notes.fill("One extra rep\nwhen ready")
    await submit_once(page, "Save progression")
    await expect(progression).to_be_enabled()
    await progression.press("Enter")
    await expect(notes).to_have_value("One extra rep\nwhen ready")
    await notes.fill("Discard this")
    await page.keyboard.press("Escape")
    await expect(progression).to_be_focused()
    await progression.press("Enter")
    await expect(notes).to_have_value("One extra rep\nwhen ready")
    await page.close()


def program_templates():
    loader = templates.env.loader
    for path, changes in {
        "components/choice_sheet.html": {
            "confirm": '{{ sheet_heading(id ~ "-title",title) }}'
        },
        "programs/_run.html": {"status": "{% if program_detail %}"},
        "programs/_pause.html": {"toggle": "{{ status.run_action|capitalize }}</span"},
        "programs/_details.html": {
            "placement": "{{ workout.name }}</h3>",
            "follow": '{{ action("Follow program"',
        },
        "programs/_preferences.html": {
            "setting": "{{ title }}</small>",
            "save": "{{ action(label,",
            "sheet": "{{ sheet_heading(",
        },
        "programs/_setup.html": {"setup": '<label class="grid gap-2">'},
        "programs/_setup_inventories.html": {"inventory": "What each setup includes"},
    }.items():
        source, _, _ = loader.get_source(templates.env, path)
        for marker, token in changes.items():
            assert source.count(token) == 1
            source = source.replace(token, f"★{marker} " + token)
        overlay = ChoiceLoader([DictLoader({path: source}), loader])
        yield set(changes), templates.env.overlay(loader=overlay)


@pytest.fixture(scope="module")
def program_styles(tmp_path_factory):
    edits = [
        ("create.css", "width: 460px;", "width: 320px;"),
        ("plans.css", "font-size: calc(15px -", "font-size: calc(23px -"),
    ]
    for i, selector in enumerate(
        [
            ".plan-cover",
            ".plan-counts",
            ".plan-story",
            ".plan-flag",
            ".run-actions",
            ".plan-close",
        ],
        3,
    ):
        token = "\n" + selector + " {"
        edits.append(("plans.css", token, token + f" outline: {i}px dotted magenta;"))
    return build_by_source(tmp_path_factory, edits)


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [390, 1280])
async def test_program_propagation(
    browser, browser_app, theme, width, monkeypatch, program_styles
):
    base = browser_app["base_url"]
    page = await signed_in_page(browser, browser_app, width)
    page.set_default_timeout(4000)
    await page.add_init_script(f"localStorage.setItem('theme','{theme}')")
    with Session(create_engine(browser_app["database_url"])) as db:
        training = db.get(Program, browser_app["program_id"])
        training.schedule = {"Monday": browser_app["workout_id"]}
        owner = training.user_id
        bench = db.get(Exercise, browser_app["exercise_id"])
        bench.video_url = "https://example.org/demo"
        plan = Program(user_id=owner, name="Probe", description="Training notes")
        stopped = Program(user_id=owner, name="Kept", following_paused=True)
        for item in (plan, stopped):
            item.workouts.append(Workout(name="Push", notes="Move slowly"))
        plan.workouts.extend(
            [
                Workout(name="Old", is_archived=True),
                Workout(name="Stretch", role="supplementary"),
            ]
        )
        db.add_all(
            [
                plan,
                stopped,
                ProgramRun(
                    program=plan,
                    started_on=datetime(2026, 1, 1),
                    paused_on=date(2026, 1, 9),
                ),
            ]
        )
        db.flush()
        personal, kept = [f"{base}/programs/{item.id}" for item in (plan, stopped)]
        child, other = [
            f"{path}/workouts/{item.workouts[0].id}"
            for path, item in ((personal, plan), (kept, stopped))
        ]
        solo = Workout(library_user_id=owner, name="Solo")
        private = Exercise(name="Solo reach", created_by=owner, is_shared=False)
        db.add_all([solo, private])
        db.flush()
        standalone = f"{base}/workouts/{solo.id}"
        exercise = f"{base}/exercises/{private.id}"
        db.commit()
    response = await page.request.post(
        base + "/discover/programs/full-body-ab/follow", form={"setup": "barbell"}
    )
    assert response.ok
    followed = response.url

    async def journey(markers=(), *, sheet=None):
        controls = []

        async def visit(path):
            await page.goto(path)
            await expect(page.locator("html")).to_have_css("color-scheme", theme)
            await page.evaluate("document.fonts.ready")
            controls.append(
                await page.locator(
                    '.skip-content, nav[aria-label="Main"]'
                ).evaluate_all(
                    """nodes => nodes.map(nav => {
                        const {color, font, outlineStyle} = getComputedStyle(nav)
                        return [nav.innerText, color, font, outlineStyle, nav.offsetWidth]
                    })"""
                )
            )

        async def marks(scope, *expected):
            text = await scope.inner_text()
            actual = sorted(re.findall("★([a-z]+)", text.lower()))
            assert actual == sorted(mark for mark in expected if mark in markers), (
                page.url,
                text,
            )
            controls.append(" ".join(re.sub("★[a-z]+", "", text.lower()).split()))

        async def link_sizes(*required, scope=page, program=False):
            links = scope.locator(".plan-link")
            await expect(links.first).to_be_attached()
            sizes = await links.evaluate_all("""nodes => nodes.map(node =>
                [node.textContent.trim(), parseFloat(getComputedStyle(node).fontSize)]
            )""")
            assert set(required) <= {label for label, _ in sizes}, (page.url, sizes)
            compact = {"Track personal progress"}
            if width <= 600 or program:
                compact.add("Use template")
            if width <= 430:
                compact.update(
                    {"Assign days", "Edit week", "New workout", "Review next targets"}
                )
            for label, size in sizes:
                expected = 14 if label in compact else 15
                assert size == expected + (8 if sheet == "plans.css" else 0), (
                    page.url,
                    label,
                    size,
                )

        async def styles(selector, width):
            await expect(page.locator(selector).first).to_be_attached()
            found = await page.locator(selector).evaluate_all("""nodes => nodes.map(n => {
                const style = getComputedStyle(n)
                return [style.outlineStyle,style.outlineWidth]
            })""")
            assert found, (page.url, selector)
            if sheet == "plans.css":
                assert found == [["dotted", f"{width}px"]] * len(found), (
                    page.url,
                    selector,
                    found,
                )
            else:
                assert all(style != "dotted" for style, _ in found)

        async def confirmation(label, scope=page):
            opener = scope.get_by_role("button", name=label, exact=True)
            await opener.press("Enter")
            await marks(
                page.get_by_role("dialog").filter(
                    has=page.get_by_role("button", name="Cancel", exact=True)
                ),
                "confirm",
            )
            await styles(".run-actions:visible", 7)
            await page.get_by_role("button", name="Cancel", exact=True).press("Enter")
            await expect(opener).to_be_focused()

        for path in (base + "/", base + "/programs", personal, child):
            await visit(path)
            status = page.locator(".run-status").filter(has_text="Paused")
            await marks(status, "status", *([] if path == personal else ["toggle"]))
            if path == personal:
                await marks(page.locator("button[title=Resume]"), "toggle")
            if path in (child, personal):
                await styles(".plan-cover", 3)
                await styles(".plan-counts", 4)
                await styles(".plan-story", 5)
                if path == personal:
                    await link_sizes("Edit Program", "Publish")
                    await confirmation("Archive program")
                else:
                    await link_sizes("Edit workout")

        await confirmation("Remove from Program")
        await confirmation("Archive Workout")
        await visit(exercise)
        await link_sizes("Edit Exercise")
        await confirmation("Archive Exercise")
        await visit(personal + "/workouts/archived?search=Probe")
        await marks(page.locator("#program-workouts"), "placement")
        await marks(page.locator(".plan-preferences"), "setting")
        await link_sizes("Active Workouts")
        await visit(personal + "?search=Probe")
        await marks(page.locator("#program-workouts"), "placement", "placement")
        archive = page.get_by_role("link", name="Archived Workouts")
        async with page.expect_response("**/workouts/archived*") as exchange:
            await archive.press("Enter")
        response = await exchange.value
        assert response.ok and ("★placement" in await response.text()) == (
            "placement" in markers
        )
        await expect(page.locator("#archived-list")).to_contain_text("Old")
        await marks(page.locator("#archived-list"), "placement")
        await archive.press("Enter")
        await archive.press("Enter")
        await marks(page.locator("#archived-list"), "placement")
        await marks(page.locator(".plan-preferences"), "setting", "setting", "setting")
        for name in ("Equipment", "Progression"):
            button = page.get_by_role("button", name=name)
            await button.press("Enter")
            limit = (
                520 if name == "Equipment" else (320 if sheet == "create.css" else 460)
            )
            dialog = page.get_by_role("dialog")
            await expect(dialog).to_be_visible()
            measured = await dialog.evaluate(
                "node => parseFloat(getComputedStyle(node).width)"
            )
            assert measured == pytest.approx(min(width * 0.94, limit), abs=0.02), name
            await marks(
                page.get_by_role("dialog"),
                "sheet",
                "save",
                *(["setup"] if name == "Equipment" else []),
            )
            await page.keyboard.press("Escape")
            await expect(button).to_be_focused()

        for path in (kept, other):
            await visit(path)
            await marks(page.locator(".plan-cover"), "follow")
        await visit(kept)
        await page.get_by_role("button", name="Run history").press("Enter")
        await marks(page.get_by_role("dialog"), "follow")
        await styles(".run-actions", 7)
        await page.keyboard.press("Escape")
        await visit(standalone)
        await confirmation("Archive Workout")
        await link_sizes()
        await styles(".plan-cover", 3)
        await styles(".plan-counts", 4)
        await page.get_by_role("button", name="Add to program").click()
        await styles(".plan-close", 8)
        await page.keyboard.press("Escape")
        await visit(followed)
        await marks(page.locator(".run-status"), "status")
        await styles(".plan-flag", 6)
        await link_sizes("Assign days", "New workout")
        await page.get_by_role("button", name="Run 1", exact=True).click()
        await styles(".run-actions:visible", 7)
        await confirmation(
            "Stop following", page.get_by_role("dialog", name="Program runs")
        )
        await confirmation("Complete run")
        await page.keyboard.press("Escape")
        await page.get_by_role("link", name="Full Body A · Squat and Bench").click()
        await styles(".plan-flag", 6)
        await link_sizes("Review next targets")
        await page.get_by_role("link", name="Review next targets").click()
        await styles(".plan-flag", 6)
        program = base + "/programs/" + browser_app["program_id"]
        await visit(program)
        await link_sizes("Edit week")
        await visit(program + "/workouts/" + browser_app["workout_id"])
        await link_sizes(
            "View details", "Edit targets", "Review next targets", "Add Exercise"
        )
        await visit(program + "/edit")
        await link_sizes("Edit workout")
        await visit(base + "/sessions/" + browser_app["current_session_id"])
        await link_sizes("Back to Sessions")
        await visit(base + "/sessions/" + browser_app["active_session_id"])
        await page.get_by_role("button", name="How to").first.click()
        await link_sizes("Exercise progress", "Watch demonstration", "Back")
        await page.keyboard.press("Escape")
        await visit(base + "/discover/exercises/" + browser_app["exercise_id"])
        await link_sizes("Track personal progress")

        for nested in (False, True):
            await visit(base + ("/programs/new" if nested else "/workouts/new"))
            await link_sizes("Use template", program=nested)
            draft = page
            if nested:
                await page.get_by_role("button", name="New workout").click()
                draft = page.frame_locator("#child-editor iframe")
                await expect(draft.locator("html")).to_have_css("color-scheme", theme)
            add = draft.get_by_role("button", name="Add exercises")
            await add.click()
            await draft.get_by_label("Search Exercises").fill("Playwright Bench Press")
            await draft.get_by_role("button", name="Playwright Bench Press").click()
            await draft.get_by_role("button", name="Add 1 exercise").click()
            alternative = draft.get_by_role("button", name="Add alternative")
            await expect(alternative).to_be_visible()
            await link_sizes("Use template", "Add alternative", scope=draft)
            controls.append(await add.evaluate("el => getComputedStyle(el).font"))
            await alternative.click()
            await expect(draft.get_by_label("Search Exercises")).to_be_visible()

        await visit(base + "/discover/exercises?search=Playwright+Bench")
        await page.get_by_role("link", name="Playwright Bench Press").click()
        await expect(page.get_by_role("dialog")).to_be_visible()
        await link_sizes("Track personal progress")

        await visit(base + "/discover/programs/tendon-health")
        await marks(page.locator("main"), "setup", "inventory")
        await visit(base + "/discover/programs?setup=barbell")
        await page.get_by_role("button", name="Filters", exact=True).click()
        filters = page.get_by_role("dialog")
        await expect(filters.get_by_role("button", name="Apply filters")).to_have_text(
            re.compile(r"^\s*Show results \(\d+\)\s*$")
        )
        await marks(filters, "inventory")
        await page.keyboard.press("Escape")
        await page.locator('a[href*="/discover/programs/beginner-5x5"]').first.click()
        await expect(page.get_by_label("Private setup")).to_be_visible()
        await marks(page.get_by_role("dialog"), "setup", "inventory")
        await visit(page.url)
        await marks(page.locator("main"), "setup", "inventory")
        return controls

    baseline = await journey()
    for markers, env in program_templates():
        with monkeypatch.context() as patch:
            patch.setattr(templates, "env", env)
            assert await journey(markers) == baseline, markers
    for sheet, path in program_styles.items():
        await page.route(
            "**/static/styles.css*",
            lambda route: route.fulfill(
                path=path, headers={"cache-control": "no-store"}
            ),
        )
        assert await journey(sheet=sheet) == baseline, sheet
        await page.unroute("**/static/styles.css*")
    assert await journey() == baseline
    await page.close()
