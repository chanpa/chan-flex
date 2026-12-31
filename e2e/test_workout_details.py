import asyncio
import re
from urllib.parse import parse_qs, urlsplit

import pytest
from browser_helpers import signed_in_page, submit_once
from jinja2 import ChoiceLoader, DictLoader
from playwright.async_api import expect
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from ui_probe import build_by_source

from app.db.models import Exercise, Workout, WorkoutSession
from app.db.models.exercise import ExerciseMuscle, MuscleGroup, MuscleRole
from app.frontend import templates

pytestmark = pytest.mark.asyncio(loop_scope="session")


async def test_exercise_search_keyboard(browser, browser_app):
    page = await signed_in_page(browser, browser_app, 390)
    page.set_default_timeout(4000)
    await page.goto(
        f"{browser_app['base_url']}/programs/{browser_app['program_id']}"
        f"/workouts/{browser_app['workout_id']}"
    )
    release = asyncio.Event()

    async def hold(route):
        response = await route.fetch()
        await release.wait()
        await route.fulfill(response=response)

    await page.route("**/exercises/search?q=Squat", hold)
    search = page.get_by_placeholder("Search exercises...")
    async with page.expect_request("**/exercises/search?q=Squat"):
        await search.fill("Squat")
    await search.fill("absent-exercise-name")
    await expect(page.get_by_text("No results", exact=True)).to_be_visible()
    async with page.expect_response("**/exercises/search?q=Squat"):
        release.set()
    await page.evaluate(
        "new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))"
    )
    await expect(page.get_by_text("No results", exact=True)).to_be_visible()
    await page.route(
        "**/exercises/search?q=Retry", lambda route: route.abort(), times=1
    )
    await search.fill("Retry")
    await expect(page.get_by_role("alert")).to_have_text(
        "Search unavailable. Try typing again."
    )
    await search.fill("Playwright Bench")
    match = page.get_by_role("button", name="Playwright Bench Press")
    await expect(match.get_by_text("barbell")).to_be_visible()
    await search.press("Tab")
    await expect(match).to_be_focused()
    await page.keyboard.press("Enter")
    await expect(page.get_by_label("Sets", exact=True)).to_be_focused()
    await page.get_by_role("button", name="Clear selected exercise").press("Enter")
    await expect(search).to_be_focused()
    await submit_once(page, "Save to Library")
    await expect(page.get_by_role("button", name="Add to program")).to_be_visible()
    await page.close()


def marked_templates():
    loader = templates.env.loader
    for name, changes in {
        "_details": {
            "cover": "{{ workout.name }}</h1>",
            "start": '{{ "Start independently"',
            "links": '{{ icon("Progress") }} Progress',
            "archive": "Archive Workout",
            "latest": "Last session</h2>",
            "scheduled": "Train a Supplementary copy",
            "assign": "Add editable copy",
            "publish": "Publish Workout",
        },
        "_positions": {
            "layout": "Exercise order",
            "position": '{{ "%02d"|format(position) }}',
            "dose": "{{ we.sets }}</p>",
            "actions": "Add alternative</a",
            "history": "{{ progress.summary }}",
        },
        "_settings": {"settings": "Edit Workout</span>", "metadata": "Save Workout"},
        "_prescribe": {
            "editor": "New private Exercise",
            "match": "<span data-source",
            "choice": "Selected:",
            "strength": "Sets</label",
            "cardio": "Enter a duration",
        },
        "next_targets": {
            "review": '{{ "Apply next targets?"',
            "name": "{{ row.prescribed_name }}</b>",
            "entry": "No results for this option yet.",
            "field": "{{ label }}\n",
            "confirm": "{{ entry.current }}</small>",
            "apply": "Apply changes",
            "last": "{{ last.date.strftime(",
            "step": '{{ "+" if sign == 1',
        },
        "review": {"version": "{{ workout.name }}", "decision": "Keep my copy"},
        "_muscles": {"anatomy": "Show names"},
        "_summary": {"template": "{{ workout.name }}"},
        "exercises/_source": {
            "label": '{{ name ~ " · By "',
            "link": "{{ name }}</a",
            "private": "Private</span>",
            "guidance": "{{ exercise.description }}",
        },
        "exercises/_management": {
            "details": "Edit details",
            "equipment": "Edit required equipment",
        },
        "_strength": {
            "target": "{{ item.seconds or item.reps }}",
        },
    }.items():
        path = (
            f"{name}.html"
            if "/" in name or name == "_strength"
            else f"workouts/{name}.html"
        )
        source, _, _ = loader.get_source(templates.env, path)
        for marker, token in changes.items():
            assert source.count(token) == 1, (name, token)
            source = source.replace(token, f"★{marker} " + token)
        overlay = ChoiceLoader([DictLoader({path: source}), loader])
        yield set(changes), templates.env.overlay(loader=overlay)


@pytest.fixture(scope="module")
def workout_styles(tmp_path_factory):
    edits = []
    for width, (file, token) in enumerate(
        (
            ("base.css", ".workout-fields {"),
            ("base.css", ".workout-action {"),
            ("catalog.css", ".personal-movement {"),
            ("plans.css", ".exercise-measurements span {"),
        ),
        3,
    ):
        edits.append((file, token, token + f" outline:{width}px dotted magenta;"))
    edits.append(
        (
            "base.css",
            "calc(0.625rem + var(--field-extra",
            "calc(1.375rem + var(--field-extra",
        )
    )
    edits.append(("base.css", "background: var(--field);", "background: magenta;"))
    return build_by_source(tmp_path_factory, edits)


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [390, 1280])
async def test_workout_propagation(
    browser, browser_app, theme, width, monkeypatch, workout_styles
):
    page = await signed_in_page(browser, browser_app, width)
    page.set_default_timeout(4000)
    await page.add_init_script(f"localStorage.setItem('theme','{theme}')")
    collection = (
        f"{browser_app['base_url']}/programs/{browser_app['program_id']}/workouts"
    )
    base = browser_app["base_url"]
    engine = create_engine(browser_app["database_url"])
    with Session(engine) as db:
        workout = db.get(Workout, browser_app["workout_id"])
        workout.name = "Long " + "W" * 85
        bench = db.get(Exercise, browser_app["exercise_id"])
        bench.is_shared = False
        bench.created_by = workout.program.user_id
        bench.description = "Follow the bar"
        bench.muscles.append(
            ExerciseMuscle(muscle=MuscleGroup.CHEST, role=MuscleRole.PRIMARY)
        )
        report = db.get(WorkoutSession, browser_app["current_session_id"])
        report.prescription = db.get(
            WorkoutSession, browser_app["active_session_id"]
        ).prescription
        db.commit()
    engine.dispose()
    saved = await page.request.post(f"{collection}/{browser_app['workout_id']}/save")
    assert saved.ok
    source = saved.url
    copied = await page.request.post(
        collection + "/copy",
        form={"source_id": source.split("/")[-1], "destination_role": "supplementary"},
    )
    assert copied.ok and copied.url.startswith(collection + "/")

    reminder = await page.request.post(
        copied.url + "/reminder", form={"mode": "days", "every": "1"}
    )
    assert reminder.ok
    followed = await page.request.post(
        base + "/discover/programs/full-body-ab/follow", form={"setup": "barbell"}
    )
    assert followed.ok

    async def journey(markers=(), *, sheet=None):
        controls = []

        async def outlines(selector, width):
            nodes = page.locator(selector + ":visible")
            await expect(nodes.first).to_be_visible()
            styles = await nodes.evaluate_all("""nodes => nodes.map(n => {
                const s = getComputedStyle(n)
                return [s.outlineStyle, s.outlineWidth]
            })""")
            for style, size in styles:
                source = {
                    3: "base.css",
                    4: "base.css",
                    5: "catalog.css",
                    6: "plans.css",
                }[width]
                if sheet == source:
                    assert (style, size) == ("dotted", f"{width}px"), (
                        page.url,
                        selector,
                    )
                else:
                    assert style != "dotted"

        async def target_spacing():
            fields = page.locator(".targets-fields input:visible")
            await expect(fields.first).to_be_visible()
            spacing = await fields.evaluate_all("""nodes => nodes.map(n => {
                const s = getComputedStyle(n)
                return [s.paddingTop, s.paddingBottom, s.paddingInlineStart]
            })""")
            vertical = "22px" if sheet == "base.css" else "10px"
            assert spacing == [[vertical, vertical, "12px"]] * len(spacing)

        async def field_backgrounds():
            fields = page.locator(
                ".workout-fields :is(input, select, textarea):visible"
            )
            await expect(fields.first).to_be_visible()
            styles = await fields.evaluate_all("""nodes => nodes.map(n => {
                const s = getComputedStyle(n)
                return [s.backgroundColor, s.minHeight, s.fontWeight]
            })""")
            normal = "rgb(255, 255, 255)" if theme == "light" else "rgb(13, 16, 17)"
            color = "rgb(255, 0, 255)" if sheet == "base.css" else normal
            assert styles == [[color, "44px", "400"]] * len(styles)

        async def marks(scope, *expected):
            text = (await scope.inner_text()).lower()
            actual = sorted(re.findall("★([a-z]+)", text))
            assert actual == sorted(mark for mark in expected if mark in markers), (
                page.url,
                text,
            )

        for url in (source, copied.url):
            await page.goto(url)
            await expect(page.locator("html")).to_have_css("color-scheme", theme)
            await page.evaluate("document.fonts.ready")
            nav = page.locator('nav[aria-label="Main"]')
            controls.append(
                await nav.evaluate("""n => [n.innerText, getComputedStyle(n).font,
                getComputedStyle(n).color, getComputedStyle(n).outlineStyle, n.offsetWidth]""")
            )
            await expect(
                page.get_by_text(
                    "Library workout" if url == source else "Supplementary Workout",
                    exact=True,
                )
            ).to_be_visible()
            progress = page.get_by_role("link", name="View Workout Progress")
            href = await progress.get_attribute("href")
            assert parse_qs(urlsplit(href).query) == {
                "workout_id": [url.split("/")[-1]],
                "return_to": [urlsplit(url).path],
            }
            await marks(page.locator(".routine-cover"), "cover", "start", "links")
            await marks(page.locator(".plan-management"), "archive")
            assert await page.evaluate(
                "document.documentElement.scrollWidth <= innerWidth"
            )
            if url == source:
                await marks(
                    page.get_by_role("heading", name="Train a Supplementary copy"),
                    "scheduled",
                )
                await marks(page.get_by_role("link", name="Publish Workout"), "publish")
                opener = page.get_by_role("button", name="Add to program")
                await opener.press("Enter")
                await marks(page.get_by_role("dialog"), "assign")
                await page.keyboard.press("Escape")
                await expect(opener).to_be_focused()
            await page.locator(".routine-option summary").first.press("Enter")
            await marks(
                page.locator(".routine-layout"),
                "layout",
                "position",
                "position",
                "dose",
                "dose",
                "actions",
                "guidance",
                "label",
                "label",
                "link",
                "link",
                "private",
                "anatomy",
            )
            settings = page.get_by_role("region", name="Workout settings")
            await (
                settings.locator("summary")
                .filter(has_text="Edit Workout")
                .press("Enter")
            )
            await marks(settings, "settings", "metadata")
            await outlines(".workout-fields", 3)
            await field_backgrounds()
            if url == copied.url:
                suggested = settings.locator("summary").filter(
                    has_text="Suggested schedule"
                )
                await suggested.press("Enter")
                await expect(settings.get_by_label("Frequency")).to_be_visible()
                await field_backgrounds()
                await suggested.press("Enter")
                await (
                    settings.locator("summary")
                    .filter(has_text="My schedule")
                    .press("Enter")
                )
                await outlines("dialog .workout-fields", 3)
                await page.keyboard.press("Escape")
                await expect(page.locator("#workout-reminder")).to_have_js_property(
                    "open", False
                )
                await expect(
                    settings.locator("summary").filter(has_text="My schedule")
                ).to_be_focused()
            search = page.get_by_placeholder("Search exercises...")
            await search.fill("Playwright Bench")
            hit = page.get_by_role(
                "button", name=re.compile("^Playwright Bench Press", re.I)
            )
            await expect(hit).to_be_visible()
            await marks(hit, "match")
            await hit.press("Enter")
            await marks(
                page.locator("#exercise-editor"), "editor", "choice", "strength"
            )
            await search.fill("Planning Outdoor")
            await page.get_by_role(
                "button", name=re.compile("^Planning Outdoor", re.I)
            ).press("Enter")
            await marks(page.locator("#exercise-editor"), "editor", "choice", "cardio")
            link = page.get_by_role("link", name="Review next targets")
            async with page.expect_response(url + "/targets") as response:
                await link.press("Enter")
            assert ("★review" in await (await response.value).text()) == (
                "review" in markers
            )
            dialog = page.get_by_role("dialog", name="Next targets")
            await expect(dialog).to_be_visible()
            await marks(
                dialog,
                "review",
                "name",
                "name",
                "entry",
                "field",
                "field",
                "step",
                "step",
            )
            reps = dialog.get_by_label("Playwright Bench Press Reps")
            await target_spacing()
            await reps.fill("9")
            await dialog.get_by_role("button", name="Review 1 change").press("Enter")
            confirmation = page.get_by_role("dialog", name="Apply next targets?")
            await expect(confirmation).to_be_visible()
            await marks(confirmation, "review", "name", "confirm", "apply")
            await page.keyboard.press("Escape")
            await expect(link).to_be_focused()
            await expect(progress).to_have_attribute("href", href)
            await page.goto(url + "/targets")
            await target_spacing()
            await expect(
                page.get_by_label("Playwright Bench Press Reps")
            ).to_have_value("8")
            await marks(
                page.locator("main"),
                "review",
                "name",
                "name",
                "entry",
                "field",
                "field",
                "step",
                "step",
            )
        await page.goto(copied.url + "/review")
        for version in ("Your placement", "Library source"):
            await marks(
                page.get_by_role("region", name=version),
                "version",
                "label",
                "label",
                "private",
                "guidance",
                "target",
                "target",
            )
        await marks(page.locator(".publication-actions"), "decision")
        await page.goto(f"{collection}/{browser_app['workout_id']}")
        await marks(page.locator(".routine-latest"), "latest")
        first = page.locator(".routine-option").first
        await first.locator("summary").press("Enter")
        await marks(first, "label", "private", "link", "dose", "actions", "history")
        await page.goto(f"{base}/exercises/{browser_app['exercise_id']}")
        await marks(
            page.get_by_role("region", name="Exercise settings"), "details", "equipment"
        )
        await outlines(".personal-movement", 5)
        await page.goto(base + "/discover/exercises?search=Planning+Outdoor")
        await page.get_by_role("link", name="Planning Outdoor Walk").click()
        await outlines(".exercise-measurements span", 6)
        await page.goto(page.url)
        await outlines(".exercise-measurements span", 6)
        await page.goto(f"{base}/sessions/{browser_app['active_session_id']}")
        await marks(page.locator(".live-name").first, "link", "label")
        await page.goto(f"{base}/sessions/{browser_app['current_session_id']}")
        await marks(
            page.locator(".report-exercise").first, "label", "private", "target"
        )
        await page.get_by_role("link", name="Next targets").press("Enter")
        await marks(page.locator(".targets-last").first, "last")
        await page.goto(base + "/progress/exercises?range=all&q=Playwright+Bench")
        await marks(page.locator(".progress-option").first, "label", "private")
        await page.locator(".progress-option a").first.click()
        await marks(page.locator(".progress-choice").first, "label", "private")
        await page.get_by_role("button", name="Choose exercise", exact=True).press(
            "Enter"
        )
        await marks(
            page.locator(".progress-options button").filter(
                has_text="Playwright Bench"
            ),
            "label",
            "private",
        )
        await page.goto(base + "/progress?range=all")
        await marks(page.locator(".progress-awards li").first, "label")
        await page.goto(source + "/publish")
        await page.get_by_label("Public author name").fill("Test coach")
        await page.get_by_role("button", name="Preview publication").click()
        await marks(page.locator("a[data-replacement]").first, "label")
        await page.goto(base + "/workouts/new")
        await page.get_by_role("button", name="Use template").click()
        await page.locator('[data-template="full-body-ab-1"]').click()
        await marks(
            page.locator("#template-preview .workout-overview"), "template", "anatomy"
        )
        await page.goto(base + "/discover/workouts/full-body-ab-1")
        await outlines(".workout-action", 4)
        doses = await page.locator("main").inner_text()
        assert ("★target" in doses.lower()) == ("target" in markers)
        await page.goto(followed.url)
        await page.get_by_role("button", name="Equipment").click()
        await (
            page.get_by_text("Preselected exercises").filter(visible=True).first.click()
        )
        await marks(
            page.locator(".equipment-row")
            .filter(has_text="Bench Press")
            .filter(visible=True)
            .first,
            "target",
        )
        return controls

    baseline = await journey()
    for markers, env in marked_templates():
        with monkeypatch.context() as patch:
            patch.setattr(templates, "env", env)
            assert await journey(markers) == baseline, markers
    for sheet, path in workout_styles.items():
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
