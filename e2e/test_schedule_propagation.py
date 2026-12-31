"""Exercise the same saved schedule across its three entry points."""

import asyncio

import pytest
from browser_helpers import signed_in_page
from jinja2 import ChoiceLoader, DictLoader
from playwright.async_api import expect
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from test_dashboard_training import finish_workout, seed_program
from ui_probe import build_by_source

from app.db.models import Program, ProgramRun
from app.frontend import templates

pytestmark = pytest.mark.asyncio(loop_scope="session")


def schedule_templates():
    loader = templates.env.loader
    for path, changes in {
        "components/choice_sheet.html": {
            "hint": "{{ hint }}</small",
            "confirm": '{{ sheet_heading(id ~ "-title",title) }}',
            "dialog": '<p class="schedule-description">{{ description }}</p>',
        },
        "home/_reminders.html": {
            "row": "{{ workout.name }}</a",
            "toggle": "{{ label }} ({{ entries|length }})",
        },
        "workouts/_reminder.html": {
            "weekday": "{{ day[:3] if public else day[0] }}",
            "frequency": '{{ "Frequency" if public else "Reminder cadence" }}',
            "summary": "{{ rule|schedule_label }}",
        },
        "home/_arrange.html": {
            "preview": "Visit order<span",
        },
        "sessions/_visit.html": {"handoff": "{{ visit.queue[0].label }}"},
        "sessions/_row.html": {
            "finish": '<time datetime="{{ finished_local.isoformat() }}"'
        },
        "home/_schedule.html": {"day": "{{ day[:3] }}"},
        "components/schedule.html": {
            "save": '{{ icon("check",18) }} Save schedule',
            "start": "Start visit",
        },
    }.items():
        source, _, _ = loader.get_source(templates.env, path)
        for marker, token in changes.items():
            assert source.count(token) == 1, (path, token)
            source = source.replace(token, f"★{marker} " + token)
        if path == "components/schedule.html":
            source = source.replace(
                'data-pair="{{ workout.name }}"', 'data-pair="★pair {{ workout.name }}"'
            )
            changes.update(pair=None, order=None)
            source = source.replace("order|capitalize", "'★order ' ~ order|capitalize")
        overlay = ChoiceLoader([DictLoader({path: source}), loader])
        yield set(changes), templates.env.overlay(loader=overlay)


async def visit_script(route):
    response = await route.fetch()
    source = (
        (await response.text())
        .replace('action.dataset.pair + " · "', 'action.dataset.pair + " ★ "')
        .replace('.join(" → ")', '.join(" ⇒ ")')
    )
    await route.fulfill(
        response=response,
        body=source,
        headers={**response.headers, "cache-control": "no-store"},
    )


@pytest.fixture(scope="module")
def schedule_styles(tmp_path_factory):
    edits = []
    for source, selectors in [
        (
            "base.css",
            (
                ".input-field[data-schedule-field]",
                ".btn-primary[data-schedule-action]",
                ".btn-primary[data-reminder-start]",
                ".weekday-option",
            ),
        ),
        (
            "schedule.css",
            (
                ".schedule-description",
                ".schedule-actions",
                ".schedule-link",
                ".reminder-option",
                ".reminder-date",
            ),
        ),
        (
            "dashboard.css",
            (".training-title:not([data-featured]):focus-visible",),
        ),
    ]:
        for selector in selectors:
            token = selector + " {"
            edits.append(
                (source, token, token + f" outline: {len(edits) + 3}px dotted magenta;")
            )
    for token, changed in (
        ("width: clamp(52px, 12vw, 72px);", "width: 64px;"),
        ("width:46px; height:46px;", "width:40px; height:46px;"),
        (
            "gap: 14px;\n    padding-block: 14px;",
            "gap: 18px;\n    padding-block: 14px;",
        ),
        (
            ".history-attempt:not([hidden]) { gap:9px;",
            ".history-attempt:not([hidden]) { gap:7px;",
        ),
    ):
        edits.append(("sessions.css", token, changed))
    return build_by_source(tmp_path_factory, edits)


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [390, 1280])
async def test_schedule_propagation(
    browser, browser_app, theme, width, monkeypatch, schedule_styles
):
    base = browser_app["base_url"]
    page = await signed_in_page(browser, browser_app, width)
    page.set_default_timeout(4000)
    await page.add_init_script(f"localStorage.setItem('theme','{theme}')")
    assert (
        await page.request.post(
            f"{base}/sessions/{browser_app['active_session_id']}/abandon"
        )
    ).ok
    with Session(create_engine(browser_app["database_url"])) as db:
        owner = db.get(Program, browser_app["program_id"]).user_id
        plan = seed_program(
            db,
            owner,
            browser_app["exercise_id"],
            "Rotation",
            ("Lift", "Pull", "Practice", "Stretch", "Walk"),
        )
        lift, _, practice, stretch, walk = db.get(Program, plan).workouts
        for extra in (practice, stretch, walk):
            extra.role = "supplementary"
        db.add(ProgramRun(program_id=plan))
        db.flush()
        routine = f"/programs/{plan}/workouts"
        regular = f"{routine}/{lift.id}"
        private = f"{routine}/{practice.id}"
        upcoming = f"{routine}/{stretch.id}"
        db.commit()
    for path, first in ((private, ""), (upcoming, "2099-01-01")):
        assert (
            await page.request.post(
                base + path + "/reminder",
                form={"mode": "days", "every": 3, "first": first},
            )
        ).ok
    details = f"/programs/{plan}"
    card = page.get_by_role("article", name="Rotation")
    sheet = page.get_by_role("dialog")
    friday = sheet.get_by_role("combobox", name="Friday")
    save = sheet.get_by_role("button", name="Save schedule")

    plain = await browser.new_page(
        java_script_enabled=False, viewport={"width": width, "height": 844}
    )
    await plain.context.add_cookies(await page.context.cookies())

    async def journey(markers=(), *, stylesheet=None):
        controls = []

        async def marked(scope, marker, count=1):
            await expect(scope).to_be_visible()
            assert (await scope.inner_text()).count("★" + marker) == (
                count if marker in markers else 0
            )

        async def outlined(scope, pixels, count=1):
            styles = await scope.evaluate_all("""nodes => nodes.map(n => {
                const {outlineStyle, outlineWidth} = getComputedStyle(n)
                return outlineStyle === "dotted" ? parseFloat(outlineWidth) : 0
            })""")
            source = (
                "base.css"
                if pixels < 7
                else "schedule.css"
                if pixels < 12
                else "dashboard.css"
            )
            assert styles == [pixels if stylesheet == source else 0] * count, (
                page.url,
                scope,
                styles,
            )

        async def description(scope):
            await outlined(scope.locator(".schedule-description"), 7)

        async def actions(scope):
            await outlined(scope.locator(".schedule-actions"), 8)
            await outlined(scope.locator(".schedule-link"), 9)

        async def open_page(path):
            assert (await page.goto(base + path)).ok
            await expect(page.locator("html")).to_have_css("color-scheme", theme)
            await page.evaluate("document.fonts.ready")
            controls.append(
                await page.get_by_role("navigation", name="Main").evaluate(
                    """nav => {
                    const {color, font, outlineStyle} = getComputedStyle(nav)
                    return [nav.innerText, color, font, outlineStyle, nav.offsetWidth]
                }"""
                )
            )

        async def check_week(path, saved):
            await open_page(path)
            if path == "/":
                options = card.get_by_label("Program options")
                if await options.is_visible():
                    await outlined(options, 0)
                    await options.press("Enter")
                trigger = card.get_by_role("link", name="Schedule", exact=True)
            elif path == details:
                trigger = page.get_by_role("group", name="Training days").get_by_role(
                    "button", name=f"Friday {saved}"
                )
            else:
                trigger = card.get_by_role("link", name=f"Friday, {saved}")
            await trigger.press("Enter")
            if path != "/":
                await expect(friday).to_be_focused()
            await expect(friday.locator("option:checked")).to_have_text(saved)
            await expect(friday.locator("option")).to_have_text(
                ["Flexible", "Lift", "Pull"]
            )
            await marked(sheet, "day", 7)
            await description(sheet)
            await actions(sheet)
            await sheet.get_by_role("button", name="Close").focus()
            await outlined(sheet.get_by_role("combobox"), 3, 7)
            await outlined(save, 4)
            await marked(save, "save")
            return trigger

        await open_page("/")
        today = page.get_by_role("button", name="Today,")
        await today.press("Enter")
        session = f'a[href="/sessions/{browser_app["current_session_id"]}"]'
        await marked(sheet.locator(session), "finish")
        if width == 390:
            photo, gap = (
                ("40px", "7px") if stylesheet == "sessions.css" else ("46px", "9px")
            )
        else:
            photo, gap = (
                ("64px", "18px") if stylesheet == "sessions.css" else ("72px", "14px")
            )
        recent = page.get_by_role("region", name="Recent Sessions")
        for scope in (sheet, recent):
            row = scope.locator(session)
            await expect(row.locator(".history-photo")).to_have_css("width", photo)
            await expect(row).to_have_css("gap", gap)
            if scope == sheet:
                await page.keyboard.press("Escape")
                await expect(today).to_be_focused()
        await expect(recent).not_to_contain_text("★finish")

        for assign, change in (("/", details), (details, "/")):
            await check_week(assign, "Flexible")
            await friday.select_option(label="Lift")
            await save.press("Enter")
            await expect(sheet).to_be_hidden()
            if assign == "/":
                await open_page("/")
                day = page.get_by_role("button", name="Friday,")
                await day.press("Enter")
                await description(sheet)
                scheduled = sheet.get_by_role("link", name="Lift")
                await marked(scheduled, "hint")
                await expect(scheduled).to_have_attribute("href", regular)
                await page.keyboard.press("Escape")
                await expect(day).to_be_focused()
            link = await check_week("/programs", "Lift")
            await page.keyboard.press("Escape")
            await expect(link).to_be_focused()
            await check_week(change, "Lift")
            await friday.select_option(label="Pull")
            await save.press("Enter")
            await expect(sheet).to_be_hidden()
            await check_week(assign, "Pull")
            await sheet.get_by_role("button", name="Clear schedule").press("Enter")
            await expect(sheet).to_be_hidden()

        for path in ("/", "/programs"):
            await open_page(path)
            create = page.locator("summary").filter(has_text="Create")
            await create.press("Enter")
            for item in ("Program", "Workout", "Exercise"):
                await marked(sheet.get_by_role("link", name=f"New {item}"), "hint")
            await page.keyboard.press("Escape")
            await expect(create).to_be_focused()
            for name in ("Upcoming (1)", "On demand (1)"):
                toggle = page.locator("summary").filter(has_text=name)
                await marked(toggle, "toggle")
                await toggle.press("Enter")
            # Exercise each shared hover rule through the visible link, including
            # a Program heading, a Regular suggestion and all reminder states.
            for link in (
                page.locator(".dashboard-program-header a:visible").first,
                page.locator(
                    ".training-row:not(.training-lead) .training-title:visible"
                ).first,
            ):
                await link.hover()
                await outlined(link, 12)
            for name, count in (("Practice", 4), ("Stretch", 2), ("Walk", 0)):
                link = page.get_by_role("link", name=f"Rotation · {name}")
                await marked(link, "row")
                await link.hover()
                await outlined(link, 12)
                row = page.get_by_role("article").filter(has=link)
                await outlined(
                    row.get_by_role("button", name=f"Start {name} in Rotation"), 5
                )
                if count:
                    options = row.get_by_label("Reminder options")
                    await outlined(options, 10)
                    await options.press("Enter")
                    await expect(sheet).to_have_accessible_name(name)
                    await marked(sheet, "dialog")
                    await marked(sheet, "hint", count)
                    await description(sheet)
                    if count == 4:
                        await outlined(sheet.locator(".reminder-date"), 11)
                        await outlined(sheet.get_by_label("Defer to a date"), 3)
                        await outlined(
                            sheet.get_by_role("button", name="Defer reminder"), 4
                        )
                    await page.keyboard.press("Escape")
                    # The native dialog restores focus before its close event
                    # collapses the disclosure and explicitly refocuses the opener.
                    await expect(row.locator("details[open]")).to_have_count(0)
                    await expect(options).to_be_focused()
                else:
                    await outlined(
                        row.get_by_role("link", name="Edit reminder for Walk"), 10
                    )

        await open_page(details)
        await page.get_by_role("button", name="Run 1", exact=True).press("Enter")
        await marked(sheet.get_by_role("link", name="Run 1"), "hint")
        await page.keyboard.press("Escape")

        await open_page(private)
        for label, field in (
            ("Suggested schedule", "Frequency"),
            ("My schedule", "Reminder cadence"),
        ):
            toggle = page.locator("summary").filter(has_text=label)
            await marked(toggle, "summary")
            await toggle.press("Enter")
            scope = (
                sheet
                if label == "My schedule"
                else page.get_by_role("region", name="Workout settings")
            )
            if scope == sheet:
                await marked(sheet, "dialog")
                await description(sheet)
                await actions(sheet)
                await marked(save, "save")
                await outlined(save, 4)
                await sheet.get_by_label(field).select_option("count")
                for name in (
                    field,
                    "Interval size",
                    "First due date",
                    "Preferred placement",
                    "Count Regular finishes from",
                ):
                    await outlined(sheet.get_by_label(name), 3)
                await expect(sheet.get_by_label("Interval size")).to_have_value("3")
            else:
                await outlined(scope.get_by_label(field), 0)
                await outlined(
                    scope.get_by_role("button", name="Save suggested schedule"), 0
                )
            await marked(scope, "frequency")
            await scope.get_by_label(field).select_option("weekdays")
            await marked(scope.get_by_role("group", name="Repeat on"), "weekday", 7)
            monday = scope.get_by_role("checkbox", name="Monday")
            await outlined(
                scope.get_by_role("group", name="Repeat on").locator("label"), 6, 7
            )
            await monday.press("Space")
            await expect(monday).to_be_checked()
            if scope == sheet:
                reset = sheet.get_by_role("button", name="Reset schedule")
                await reset.press("Enter")
                confirmation = page.get_by_role("dialog", name="Reset reminder?")
                await marked(confirmation, "confirm")
                await description(confirmation)
                await outlined(confirmation.locator(".schedule-actions"), 8)
                await outlined(
                    confirmation.get_by_role("button", name="Reset reminder"), 4
                )
                await confirmation.get_by_role("button", name="Cancel").press("Enter")
                await expect(reset).to_be_focused()
                await page.keyboard.press("Escape")
                await expect(toggle).to_be_focused()

        for path in ("/", "/programs", regular):
            await open_page(path)
            pair = page.get_by_role("button", name="Pair workouts", exact=True)
            await pair.press("Enter")
            await marked(sheet, "order", 3)
            start = sheet.get_by_role("button", name="Start visit")
            await marked(start, "start")
            await outlined(start, 4)
            await marked(sheet, "preview")
            await description(sheet)
            prefix = "★pair " if "pair" in markers else ""
            if path != regular:
                picker = sheet.get_by_label("Regular workout")
                await outlined(picker, 3)
                separator = " ★ " if "script" in markers else " · "
                labels = await picker.locator("option").all_text_contents()
                assert sorted(labels) == sorted(
                    [
                        f"{prefix}Lift{separator}Rotation",
                        f"{prefix}Pull{separator}Rotation",
                        f"{prefix}Browser Test Workout{separator}Browser Test Program",
                    ]
                )
                await picker.select_option(label=f"{prefix}Lift{separator}Rotation")
            await sheet.get_by_role("radio", name="Omit").check()
            order = sheet.get_by_role("status", name="Visit order")
            await expect(order).to_have_text(prefix + "Lift")
            await sheet.get_by_role("radio", name="Before").check()
            arrow = "⇒" if "script" in markers else "→"
            await expect(order).to_have_text(
                f"Practice · Placement 3 {arrow} {prefix}Lift"
            )
            if path != regular:
                await page.keyboard.press("Escape")
                await expect(pair).to_be_focused()
                await plain.goto(base + path)
                await plain.get_by_text("Pair workouts with Lift", exact=True).press(
                    "Enter"
                )
                fallback = plain.get_by_role(
                    "combobox", name="Rotation · Practice · Placement 3"
                )
                option = "★order " if "order" in markers else ""
                await expect(fallback.locator("option")).to_have_text(
                    [option + item for item in ("Before", "After", "Omit")]
                )
                await fallback.select_option("omit")
                await expect(fallback).to_have_value("omit")
                await marked(plain.get_by_role("button", name="Start visit"), "start")

        await sheet.get_by_role("button", name="Start visit").press("Enter")
        await expect(
            page.get_by_role("heading", name="Practice", exact=True)
        ).to_be_visible()
        await finish_workout(page)
        finished = page.url.split("?")[0]
        visit = page.get_by_role("region", name="This visit")
        await marked(visit, "handoff")
        for path in ("/", "/programs"):
            await open_page(path)
            await marked(visit, "handoff")
            await expect(visit.get_by_role("heading")).to_contain_text("Lift")
        await visit.get_by_role("button", name="End visit").press("Enter")
        await expect(visit).to_be_hidden()
        # Leave the same recent history visible for the next independent edit.
        deleted = await page.request.post(
            finished + "/delete", form={"intent": "delete_finished"}, max_redirects=0
        )
        assert deleted.status == 303
        return controls

    baseline = await journey()
    for markers, env in schedule_templates():
        with monkeypatch.context() as patch:
            patch.setattr(templates, "env", env)
            assert await journey(markers) == baseline, markers
    await page.route("**/static/schedule.js*", visit_script)
    assert await journey({"script"}) == baseline
    await page.unroute("**/static/schedule.js*")
    for stylesheet, path in schedule_styles.items():
        await page.route(
            "**/static/styles.css*",
            lambda route: route.fulfill(
                path=path, headers={"cache-control": "no-store"}
            ),
        )
        assert await journey(stylesheet=stylesheet) == baseline, stylesheet
        await page.unroute("**/static/styles.css*")
    assert await journey() == baseline


async def test_reminder_open_before_enhancement(browser, browser_app):
    """Opening the disclosure while the script loads keeps the form reachable."""
    page = await signed_in_page(browser, browser_app, 390)
    base = browser_app["base_url"]
    workout = f"{base}/programs/{browser_app['program_id']}/workouts/{browser_app['workout_id']}"
    await page.request.post(
        f"{base}/sessions/{browser_app['active_session_id']}/abandon"
    )
    assert (
        await page.request.post(
            workout + "/edit", form={"name": "Practice", "role": "supplementary"}
        )
    ).ok
    assert (
        await page.request.post(
            workout + "/reminder", form={"mode": "days", "every": 2}
        )
    ).ok
    release = asyncio.Event()

    async def delayed(route):
        await release.wait()
        await route.continue_()

    submissions = []
    page.on(
        "request",
        lambda request: (
            submissions.append(request) if request.method == "POST" else None
        ),
    )
    await page.route("**/static/schedule.js*", delayed)
    try:
        await page.goto(workout, wait_until="commit")
        await page.locator("summary").filter(has_text="My schedule").press("Enter")
        await page.get_by_label("Reminder cadence").select_option("days")
        await page.get_by_label("Interval size").fill("3")
        reset = page.get_by_role("button", name="Reset schedule")
        await expect(reset).to_have_count(0, timeout=1500)
        release.set()
        await page.wait_for_load_state()
        await reset.press("Enter")
        confirmation = page.get_by_role("dialog", name="Reset reminder?")
        await confirmation.get_by_role("button", name="Cancel").press("Enter")
        await expect(reset).to_be_focused()
        assert not submissions
        await expect(
            page.locator("summary").filter(has_text="My schedule")
        ).to_contain_text("Every 2 days")
        sheet = page.get_by_role("dialog", name="Workout reminder")
        await expect(sheet.get_by_label("Interval size")).to_have_value("3")
        await sheet.get_by_role("button", name="Save schedule").press("Enter")
        await expect(
            page.locator("summary").filter(has_text="My schedule")
        ).to_contain_text("Every 3 days")
        assert [request.url for request in submissions] == [workout + "/reminder"]
    finally:
        release.set()
        await page.close()
