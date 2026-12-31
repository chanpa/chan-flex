"""Rehearse a shared edit through full Progress pages and live HTMX swaps."""

import re

import pytest
from browser_helpers import signed_in_page
from jinja2 import ChoiceLoader, DictLoader
from playwright.async_api import expect
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.db.models import (
    CardioResult,
    Exercise,
    SessionSet,
    WorkoutExercise,
    WorkoutSession,
)
from app.db.models.exercise import Equipment
from app.frontend import templates
from app.services.workout_prescriptions import capture_prescription

pytestmark = pytest.mark.asyncio(loop_scope="session")


def edited_templates(env):
    switch = '{{ short_labels.get(label,label) if name=="metric" else label }}'
    return overlay(
        env,
        {
            "progress/_controls_script.html": {"Apply range": "Apply dates"},
            "progress/_controls.html": {
                '"Choose " ~': '"Pick " ~',
                '"From",start_date': '"Starts on",start_date',
                "<span>Filter</span>": "<span>Scope</span>",
                switch: f"<u>{switch}</u>",
                "No results in this range": "•No results in this range",
            },
            "progress/_focused.html": {
                "{% if first != last %}": "•{% if first != last %}"
            },
        },
    )


def overlay(env, replacements):
    edits = {}
    for path, changes in replacements.items():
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
    requests = []
    page.on(
        "request",
        lambda r: requests.append(r.url) if "hx-request" in r.headers else None,
    )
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
            requests.clear()
            for index, period in enumerate(("1Y", "Custom", "4W")):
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
                await expect(page.locator("#progress-view")).to_have_count(1)
                await expect(
                    page.get_by_role(
                        "heading", name=re.compile("No results in this range")
                    )
                ).to_have_count(int(period == "Custom"))
                assert body.count("No results in this range") == int(period == "Custom")
                assert len(requests) == index, (phase, kind, period, requests)
                if index:
                    await expect(page).to_have_url(requests[-1])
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

            # Back must fetch fresh server HTML for the exact custom selection.
            assert len(requests) == 2, (phase, kind, requests)
            async with page.expect_response(requests[0]) as back:
                await page.go_back()
            restored = await back.value
            assert restored.ok and "<h1" in await restored.text()
            await expect(page).to_have_url(requests[0])
            await expect(switch.get_by_role("button", pressed=True)).to_have_text(
                "Custom"
            )
            await expect(
                page.get_by_role("heading", name=re.compile("No results in this range"))
            ).to_have_text(("•" if edited else "") + "No results in this range")
            await check_switch(switch, edited)


def result_templates(env, phase):
    if phase == "edit":
        return overlay(
            env,
            {
                "progress/_metrics.html": {
                    "{{ metric_glyph(key) }}{{ label }}": "{{ metric_glyph(key) }}<u>•{{ label }}</u>"
                }
            },
        )
    if phase == "details":
        return overlay(
            env,
            {
                "progress/_frequency_chart.html": {
                    "{{ tick }}": "{{ tick }}·",
                    'stroke-width="1"': 'stroke-width="3"',
                },
                "progress/_plan_chart.html": {"Select a {{": "Choose a {{"},
                "progress/_efforts.html": {
                    ">+{{ record.improvement": ">↑{{ record.improvement"
                },
                "progress/_history.html": {"<b>{{ value }}</b>": "<b>●{{ value }}</b>"},
                "progress/_attempt.html": {"<span></span": "◆<span></span"},
                "progress/_controls.html": {"{{ icon(glyph) }}": "{{ icon(glyph) }}•"},
                "progress/_direction.html": {"{{ item.label }}": "★{{ item.label }}"},
            },
        )
    return env


async def check_result_edits(page, kind, body, changed):
    chart = page.locator("[data-trend-panel]")
    guide = chart.locator("svg line").first
    await expect(guide).to_have_css("stroke-width", "3px" if changed else "1px")
    ticks = chart.locator(".chart-axis[text-anchor=end]")
    assert all(t.endswith("·") == changed for t in await ticks.all_text_contents())
    assert ("Choose a " if changed else "Select a ") in await chart.locator(
        ".plot-hint"
    ).inner_text()
    for selector, mark in [
        ("a.chart-action", "•"),
        (".award-value small", "↑"),
        (".history-entry > b", "●"),
        ("#attempt-result", "◆"),
    ]:
        texts = await page.locator(selector).all_text_contents()
        if selector.startswith(".history") and kind == "overview":
            assert not texts
        elif selector.startswith("#attempt") and kind in ("overview", "program"):
            assert not texts
        else:
            assert texts and all((mark in text) == changed for text in texts)
        if mark != "•":
            assert body.count(mark) == (len(texts) if changed else 0)


async def check_metric_result(page, kind, session, value, total):
    series = page.locator("[data-trend-panel] svg a").last
    await expect(series).to_have_accessible_name(re.compile(re.escape(value)))
    selected = page.locator(".progress-metric button[aria-pressed=true]")
    await expect(selected).to_have_text(total)
    table = "Show frequency table" if kind == "overview" else "Show table"
    await page.get_by_role("link", name=table, exact=True).click()
    row = page.get_by_role("table").get_by_role("row").filter(has_text=value)
    await expect(row).to_be_visible()
    if kind in ("exercise", "workout"):
        await expect(row.locator(f'a[href="{session}"]').first).to_be_visible()
        assert await series.get_attribute("href") == "#" + await row.get_attribute("id")
    else:
        href = await row.get_by_role("link").get_attribute("href")
        assert href.split("#")[0] == await series.get_attribute("href")
    await page.get_by_role("link", name="Show chart", exact=True).click()
    await expect(series).to_be_visible()


async def metric_responses(page, url, kind, theme, phase, baseline):
    edited = phase == "edit"
    group, choices = (
        ("Frequency interval", ("Day", "Week", "Month"))
        if kind == "empty"
        else ("Period", ("1Y", "4W", "3M"))
    )
    periods = page.get_by_role("group", name=group)
    for period in choices:
        if period == choices[0]:
            response = await page.goto(url)
            await expect(page.locator("html")).to_have_css("color-scheme", theme)
        else:
            async with page.expect_response(
                lambda r: r.request.headers.get("hx-request") == "true"
            ) as request:
                await periods.get_by_role("button", name=period).click()
            response = await request.value
        assert response.ok
        body = await response.text()
        assert ("<h1" in body) == (period == choices[0])
        await expect(periods.get_by_role("button", pressed=True)).to_have_text(period)
        more = page.get_by_text("More totals", exact=True)
        if await more.count():
            await more.click()
        labels = page.locator(".metric-label")
        count = await labels.count()
        assert count >= 4, (kind, period)
        assert body.count("<u>•") == (count if edited else 0)
        heading = await page.get_by_role("heading", level=1).screenshot()
        text = await labels.all_inner_texts()
        if phase == "baseline":
            baseline[kind, period] = heading, text
        expected_heading, names = baseline[kind, period]
        assert heading == expected_heading
        assert text == [("•" if edited else "") + name for name in names]
        if edited:
            await expect(labels.locator("u")).to_have_count(count)
            assert await labels.locator("u").evaluate_all(
                """items => items.every(item => item.offsetWidth &&
                   getComputedStyle(item).textDecorationLine === "underline")"""
            )
        yield body


@pytest.fixture
def mixed_results(browser_app):
    engine = create_engine(browser_app["database_url"])
    with Session(engine) as db:
        session = db.get(WorkoutSession, browser_app["current_session_id"])
        walk = db.scalar(
            select(Exercise).where(Exercise.name == "Planning Outdoor Walk")
        )
        hold = Exercise(
            name="Plank hold", strength_unit="seconds", equipment=Equipment.BODYWEIGHT
        )
        pullup = Exercise(name="Weighted pull-up", equipment=Equipment.BODYWEIGHT)
        rows = [
            WorkoutExercise(
                exercise=walk,
                position=3,
                targets={"duration": 600},
                sets=None,
                reps=None,
            ),
            WorkoutExercise(exercise=hold, position=4, sets=1, seconds=30, reps=None),
            WorkoutExercise(exercise=pullup, position=5, sets=1, reps=8),
        ]
        for row in rows:
            row.workout_id = session.workout_id
        db.add_all(rows)
        walking, plank, pullups = rows
        db.flush()
        # Reading the earlier Exercises must not flush a partial prescription.
        with db.no_autoflush:
            capture_prescription(session, session.workout.exercises)
        db.add_all(
            [
                CardioResult(
                    session_id=session.id,
                    workout_exercise=walking,
                    duration_seconds=600,
                    measurements={"distance": 1.25, "calories": 85},
                    completed_at=session.finished_at,
                ),
                SessionSet(
                    session_id=session.id,
                    workout_exercise=plank,
                    set_number=1,
                    completed=True,
                    duration_seconds=35,
                ),
                SessionSet(
                    session_id=session.id,
                    workout_exercise=pullups,
                    set_number=1,
                    completed=True,
                    weight_kg=5.5,
                    reps_completed=9,
                ),
            ]
        )
        ids = {"walk": walk.id, "hold": hold.id, "pullup": pullup.id}
        db.commit()
    engine.dispose()
    return ids


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [390, 1280])
async def test_conditional_metric_propagation(
    browser, browser_app, theme, width, monkeypatch, mixed_results
):
    page = await signed_in_page(browser, browser_app, width)
    await page.add_init_script(f"localStorage.setItem('theme','{theme}')")
    original = templates.env
    base = browser_app["base_url"] + "/progress"
    baseline = {}
    for phase in ("baseline", "edit", "restore"):
        monkeypatch.setattr(templates, "env", result_templates(original, phase))
        url = base + "?range=custom&start=2000-01-03&end=2000-01-09&bucket=daily"
        async for _ in metric_responses(page, url, "empty", theme, phase, baseline):
            prefix = "•" if phase == "edit" else ""
            await expect(page.locator(".metric-label")).to_have_text(
                [
                    prefix + label
                    for label in (
                        "Sessions",
                        "Training time",
                        "Volume",
                        "Personal records",
                    )
                ]
            )
            await expect(page.locator(".progress-metric button")).to_have_count(0)
            await expect(page.locator(".progress-metric strong")).to_have_text(
                ["0", "0s", "0 kg", "0"]
            )
            await expect(
                page.get_by_role("heading", name="No results in this range")
            ).to_be_visible()
        session = f"/sessions/{browser_app['current_session_id']}"
        for kind, metric, selected, cards in [
            (
                "hold",
                "hold_time",
                "35 seconds",
                {"Total hold time": "35 seconds", "Completed sets": "1"},
            ),
            (
                "pullup",
                "weight",
                "5.5 kg",
                {"Max reps": "9", "Best added weight": "5.5 kg"},
            ),
            (
                "walk",
                "distance",
                "1.25 km",
                {"Best pace": "8:00 min/km", "Furthest": "1.25 km"},
            ),
            (
                "overview",
                "cardio_distance",
                "1.25 km",
                {"Cardio time": "10 min", "Distance": "1.25 km", "Calories": "85 kcal"},
            ),
        ]:
            overview = kind == "overview"
            path = "?" if overview else f"/exercises?exercise_id={mixed_results[kind]}&"
            url = base + path + f"metric={metric}&range=1y"
            async for _ in metric_responses(page, url, kind, theme, phase, baseline):
                group = "Cardio statistics" if overview else "Exercise summary"
                section = page.get_by_role("region", name=group)
                for label, value in cards.items():
                    await expect(
                        section.get_by_role(
                            "button", name=f"{label} · {value}", exact=True
                        )
                    ).to_have_text(value)
                await check_metric_result(
                    page,
                    "overview" if overview else "exercise",
                    session,
                    selected,
                    selected,
                )
    await page.close()


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [390, 1280])
async def test_metric_propagation(browser, browser_app, theme, width, monkeypatch):
    page = await signed_in_page(browser, browser_app, width)
    await page.add_init_script(f"localStorage.setItem('theme','{theme}')")
    original = templates.env
    base = browser_app["base_url"] + "/progress"
    session = f"/sessions/{browser_app['current_session_id']}"
    baseline = {}
    for phase in ("baseline", "edit", "details", "restore"):
        monkeypatch.setattr(templates, "env", result_templates(original, phase))
        for kind in ("overview", "exercise", "workout", "program"):
            path = (
                "?"
                if kind == "overview"
                else f"/{kind}s?{kind}_id={browser_app[kind + '_id']}&"
            )
            metric = "weight" if kind == "exercise" else "volume"
            url = base + path + f"metric={metric}&range=1y"
            async for body in metric_responses(page, url, kind, theme, phase, baseline):
                await check_result_edits(page, kind, body, phase == "details")
                value, total = (
                    ("62 kg", "62 kg") if kind == "exercise" else ("682 kg", "1,162 kg")
                )
                await check_metric_result(page, kind, session, value, total)
        workout = f"/programs/{browser_app['program_id']}/workouts/{browser_app['workout_id']}"
        for path in (workout, session):
            await page.goto(browser_app["base_url"] + path)
            changes = await page.locator(".progress-up").all_text_contents()
            assert changes and all(
                ("★" in change) == (phase == "details") for change in changes
            )
            await expect(page.get_by_role("heading", level=1)).not_to_contain_text("★")
    await page.close()


async def test_retry_exercise_metric_with_attempt_selected(browser, browser_app):
    page = await signed_in_page(browser, browser_app, 390)
    base = browser_app["base_url"]
    subject = browser_app["exercise_id"]
    await page.goto(
        f"{base}/progress/exercises?exercise_id={subject}&range=4w&metric=weight"
    )
    await page.locator("[data-trend-panel] svg a").last.press("Enter")
    selected = page.url
    result = page.locator("#attempt-details")
    await expect(result).to_contain_text("62 kg")
    volume = page.get_by_role("group", name="Chart measure").get_by_role(
        "button", name="Training volume"
    )
    await page.route(
        "**/progress/exercises?*", lambda route: route.fulfill(status=503), times=1
    )
    await volume.press("Enter")
    await expect(page.get_by_role("alert")).to_contain_text("Could not update")
    await expect(page).to_have_url(selected)
    await expect(result).to_contain_text("62 kg")
    await expect(page.locator("select[name=metric]")).to_have_value("weight")
    await volume.press("Enter")
    await expect(volume).to_have_attribute("aria-pressed", "true")
    await expect(page.get_by_role("alert")).to_be_hidden()
    await page.locator("[data-trend-panel] svg a").last.press("Enter")
    await expect(result).to_contain_text("682 kg")
    await page.close()


@pytest.mark.parametrize("kind", ["exercise", "workout"])
async def test_attempt_without_javascript(browser, browser_app, kind):
    page = await browser.new_page(
        java_script_enabled=False, viewport={"width": 390, "height": 844}
    )
    base = browser_app["base_url"]
    await page.context.add_cookies(
        [{"name": "session", "value": browser_app["session_cookie"], "url": base}]
    )
    await page.goto(
        f"{base}/progress/{kind}s?{kind}_id={browser_app[kind + '_id']}&metric=volume&range=4w"
    )
    series = page.locator("[data-trend-panel] svg a").last
    await series.press("Enter")
    row = page.get_by_role("table").get_by_role("row").filter(has_text="682 kg")
    await expect(row).to_be_visible()
    session = f"/sessions/{browser_app['current_session_id']}"
    await row.locator(f'a[href="{session}"]').first.press("Enter")
    await expect(page).to_have_url(base + session)
    await page.go_back()
    await expect(row).to_be_visible()
    await page.close()
