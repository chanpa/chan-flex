import re
from datetime import date, datetime

import pytest
from browser_helpers import signed_in_page, submit_once
from jinja2 import ChoiceLoader, DictLoader
from playwright.async_api import expect
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from ui_probe import build_probes

from app.db.models import Program, ProgramRun, Workout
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
    edited = {}
    for name, changes in {
        "_run": {"status": "{% if program_detail %}"},
        "_pause": {"toggle": "{{ status.run_action|capitalize }}</span"},
        "_details": {
            "placement": "{{ workout.name }}</h3>",
            "follow": '{{ action("Follow program"',
        },
        "_preferences": {
            "setting": "{{ title }}</small>",
            "save": "{{ action(label,",
            "sheet": "{{ sheet_heading(",
        },
        "_setup": {"setup": '<label class="grid gap-2">'},
        "_setup_inventories": {"inventory": "What each setup includes"},
    }.items():
        path = f"programs/{name}.html"
        source, _, _ = loader.get_source(templates.env, path)
        for marker, token in changes.items():
            assert source.count(token) == 1
            source = source.replace(token, f"★{marker} " + token)
        edited[path] = source
    return templates.env.overlay(loader=ChoiceLoader([DictLoader(edited), loader]))


@pytest.fixture(scope="module")
def program_styles(tmp_path_factory):
    edits = []
    for i, selector in enumerate(
        [
            ".plan-cover",
            ".plan-counts",
            ".plan-story",
            ".plan-link, .plan-add",
            ".plan-flag",
            ".run-actions",
            ".plan-close",
        ],
        3,
    ):
        token = "\n" + selector + " {"
        edits.append(("plans.css", token, token + f" outline: {i}px dotted magenta;"))
    return build_probes(tmp_path_factory, edits)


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
        owner = db.get(Program, browser_app["program_id"]).user_id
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
        db.add(solo)
        db.flush()
        standalone = f"{base}/workouts/{solo.id}"
        db.commit()
    response = await page.request.post(
        base + "/discover/programs/full-body-ab/follow", form={"setup": "barbell"}
    )
    assert response.ok
    followed = response.url

    async def journey(edited=False):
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
            assert actual == (sorted(expected) if edited else []), (page.url, text)
            controls.append(" ".join(re.sub("★[a-z]+", "", text.lower()).split()))

        async def styles(selector, width):
            await expect(page.locator(selector).first).to_be_attached()
            found = await page.locator(selector).evaluate_all("""nodes => nodes.map(n => {
                const style = getComputedStyle(n)
                return [style.outlineStyle,style.outlineWidth]
            })""")
            assert found, (page.url, selector)
            if edited:
                assert found == [["dotted", f"{width}px"]] * len(found), (
                    page.url,
                    selector,
                    found,
                )
            else:
                assert all(style != "dotted" for style, _ in found)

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
                await styles(".plan-link, .plan-add", 6)

        await visit(personal + "/workouts/archived?search=Probe")
        await marks(page.locator("#program-workouts"), "placement")
        await marks(page.locator(".plan-preferences"), "setting")
        await styles(".plan-link", 6)
        await visit(personal + "?search=Probe")
        await marks(page.locator("#program-workouts"), "placement", "placement")
        archive = page.get_by_role("link", name="Archived Workouts")
        async with page.expect_response("**/workouts/archived*") as exchange:
            await archive.press("Enter")
        response = await exchange.value
        assert response.ok and ("★placement" in await response.text()) == edited
        await expect(page.locator("#archived-list")).to_contain_text("Old")
        await marks(page.locator("#archived-list"), "placement")
        await archive.press("Enter")
        await archive.press("Enter")
        await marks(page.locator("#archived-list"), "placement")
        await marks(page.locator(".plan-preferences"), "setting", "setting", "setting")
        for name in ("Equipment", "Progression"):
            button = page.get_by_role("button", name=name)
            await button.press("Enter")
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
        await styles(".run-actions", 8)
        await page.keyboard.press("Escape")
        await visit(standalone)
        await styles(".plan-cover", 3)
        await styles(".plan-counts", 4)
        await page.get_by_role("button", name="Add to program").click()
        await styles(".plan-close", 9)
        await page.keyboard.press("Escape")
        await visit(followed)
        await marks(page.locator(".run-status"), "status")
        await styles(".plan-flag", 7)
        await styles(".plan-link, .plan-add", 6)
        await page.get_by_role("button", name="Run 1", exact=True).click()
        await styles(".run-actions:visible", 8)
        await page.get_by_role("button", name="Complete run", exact=True).click()
        await styles(".run-actions:visible", 8)
        await page.get_by_role("button", name="Cancel").press("Enter")
        await page.keyboard.press("Escape")
        await page.get_by_role("link", name="Full Body A · Squat and Bench").click()
        await styles(".plan-flag", 7)
        await styles(".plan-link, .plan-add", 6)
        await page.get_by_role("link", name="Review next targets").click()
        await styles(".plan-flag", 7)
        for route in [
            "/workouts/new",
            "/programs/" + browser_app["program_id"] + "/edit",
            "/sessions/" + browser_app["current_session_id"],
            "/sessions/" + browser_app["active_session_id"],
            "/discover/exercises/" + browser_app["exercise_id"],
        ]:
            await visit(base + route)
            await styles(".plan-link", 6)

        await visit(base + "/discover/programs/tendon-health")
        await marks(page.locator("main"), "setup", "inventory")
        await visit(base + "/discover/programs?setup=barbell")
        await page.get_by_role("button", name="Filters", exact=True).click()
        await marks(page.get_by_role("dialog"), "inventory")
        await page.keyboard.press("Escape")
        await page.locator('a[href*="/discover/programs/beginner-5x5"]').first.click()
        await expect(page.get_by_label("Private setup")).to_be_visible()
        await marks(page.get_by_role("dialog"), "setup", "inventory")
        await visit(page.url)
        await marks(page.locator("main"), "setup", "inventory")
        return controls

    baseline = await journey()
    with monkeypatch.context() as patch:
        patch.setattr(templates, "env", program_templates())
        await page.route(
            "**/static/styles.css*", lambda route: route.fulfill(path=program_styles)
        )
        assert await journey(True) == baseline
        await page.unroute("**/static/styles.css*")
    assert await journey() == baseline
    await page.close()
