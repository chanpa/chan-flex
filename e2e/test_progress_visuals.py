import asyncio
import re
from datetime import date, datetime, timedelta

import pytest
from browser_helpers import signed_in_page
from playwright.async_api import expect
from progress_helpers import assert_breadcrumb_spacing
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db.models import Program, SessionSet, Workout, WorkoutSession

pytestmark = pytest.mark.asyncio(loop_scope="session")


@pytest.mark.parametrize("width", [320, 390, 780, 781, 1280, 1934])
async def test_progress_header_matches_library_and_discover(
    browser, browser_app, width
):
    page = await signed_in_page(browser, browser_app, width)

    async def title_metrics(path):
        await page.goto(browser_app["base_url"] + path)
        await page.evaluate("document.fonts.ready")
        title = page.get_by_role("heading", level=1)
        box = await title.bounding_box()
        size = await title.evaluate("el => getComputedStyle(el).fontSize")
        return box["x"], box["y"], box["height"], size

    async def positions(path):
        title = await title_metrics(path)
        tabs = await page.locator(".progress-tabs").bounding_box()
        first = page.locator(".progress-tab").first
        return (
            title,
            tabs,
            await first.evaluate("link => getComputedStyle(link).fontSize"),
        )

    library = await positions("/programs")
    assert await positions("/discover/programs") == library
    assert await positions("/progress") == library
    period = page.get_by_role("group", name="Period", exact=True)
    await expect(period).to_be_in_viewport(ratio=1)
    await expect(period.get_by_role("button", name="Custom")).to_be_in_viewport(ratio=1)

    title, tabs, _ = library
    assert await title_metrics("/sessions") == title
    search = await page.get_by_role(
        "searchbox", name="Search session history"
    ).bounding_box()
    assert search["x"] == tabs["x"]
    assert search["width"] == tabs["width"]


async def assert_svg_tooltips(page):
    titles = await page.locator("svg title").all_text_contents()
    assert titles, page.url
    for title in titles:
        assert title and title == " ".join(title.split()), (page.url, title)


@pytest.mark.parametrize("width", [390, 1280])
@pytest.mark.parametrize("theme", ["light", "dark"])
async def test_progress_visuals(browser, browser_app, width, theme, tmp_path):
    base = browser_app["base_url"]
    views = {
        "Overview": "",
        "Exercises": f"/exercises?exercise_id={browser_app['exercise_id']}",
        "Workouts": f"/workouts?workout_id={browser_app['workout_id']}",
        "Programs": f"/programs?program_id={browser_app['program_id']}",
    }
    page = await browser.new_page(viewport={"width": width, "height": 900})
    await page.context.add_cookies(
        [
            {
                "name": "session",
                "value": browser_app["session_cookie"],
                "url": base,
            }
        ]
    )
    await page.add_init_script(f"localStorage.setItem('theme', '{theme}')")
    await page.route(
        "**/*",
        lambda route: (
            route.continue_() if route.request.url.startswith(base) else route.abort()
        ),
    )
    await page.goto(base)
    week = await page.locator(".week-days > button").evaluate_all(
        "buttons => buttons.map(button => button.title)"
    )
    assert len(week) == 7
    assert all(title and title == " ".join(title.split()) for title in week)
    for label, path in views.items():
        separator = "&" if path else "?"
        await page.goto(f"{base}/progress{path}{separator}range=1y")
        await assert_svg_tooltips(page)
        tabs = page.get_by_role("navigation", name="Progress views")
        await expect(tabs.locator('[aria-current="page"]')).to_have_text(label)
        await assert_breadcrumb_spacing(page)
        # Compare the same strip across pages, masking only selected styling.
        image = await tabs.screenshot(
            path=tmp_path / f"{label}.png",
            animations="disabled",
            style="""
                    body.training, .progress-tabs { background: var(--bg-elevated); }
                    .progress-head .progress-tabs .progress-tab.is-active {
                        color: var(--muted); border-color: transparent;
                    }
                    """,
        )
        if label == "Overview":
            titles = await page.locator(".activity-date-link title").all_text_contents()
            assert len(titles) == 365
            today = next(
                i for i, title in enumerate(week) if title.startswith("Today, ")
            )
            assert titles[-today - 1 :] == [
                title.removeprefix("Today, ").removesuffix(", scheduled")
                for title in week[: today + 1]
            ]
            baseline = image
            colors = await page.locator(".activity-legend").evaluate_all(
                "els => els.map(el => getComputedStyle(el).backgroundColor)"
            )
            assert len(set(colors)) == 4
            assert "rgba(0, 0, 0, 0)" not in colors
            await page.locator(".activity-day").first.hover()
            assert (
                await page.locator(".activity-day").evaluate_all(
                    "els => els.filter(el => getComputedStyle(el).strokeWidth === '2px').length"
                )
                == 1
            )
        else:
            assert image == baseline, f"{label} tabs differ from Overview"
        if label in ("Overview", "Programs"):
            ticks = page.locator(".frequency-chart .chart-date")
            boxes = await ticks.evaluate_all(
                "els => els.map(el => el.getBoundingClientRect().toJSON())"
            )
            assert len(boxes) >= 2
            for left, right in zip(boxes, boxes[1:]):
                assert left["right"] < right["left"]
        if label == "Exercises":
            star = page.locator("svg a:has(polygon.record-gold)").first
            await expect(star.locator("polygon.record-gold")).to_be_visible()
            await expect(star.locator('circle[r="5"]')).to_have_count(0)
            tooltip = await star.locator("title").text_content()
            assert tooltip == " ".join(tooltip.split()) and "Personal record" in tooltip
            gold = "rgb(255, 204, 114)" if theme == "dark" else "rgb(134, 80, 0)"
            await expect(page.locator("svg .record-gold").first).to_have_css(
                "fill", gold
            )

            await star.focus()
            await expect(
                page.locator(".progress-tip").filter(has_text="62 kg")
            ).to_be_visible()
            await star.press("Enter")
            panel = page.locator("#attempt-details")
            await expect(panel).to_be_in_viewport()
            await expect(panel).to_be_focused()
            await expect(star.locator(".selection-mark")).to_be_visible()
            await expect(star.locator("polygon.record-gold")).to_have_css("fill", gold)
            await expect(
                panel.get_by_role("group", name="Heaviest weight")
            ).to_contain_text("Max weight · 62 kg")
            await expect(panel).to_contain_text("62 kg · 11 reps")
            selected = page.url
            await panel.get_by_role("link").click()
            await expect(page).to_have_url(
                f"{base}/sessions/{browser_app['current_session_id']}"
            )
            await page.go_back()
            await expect(page).to_have_url(selected)
            await expect(panel).to_be_in_viewport()
            await expect(star).to_have_attribute("aria-current", "true")


async def assert_chart_labels_fit(chart):
    await chart.page.evaluate("document.fonts.ready")
    await chart.scroll_into_view_if_needed()
    await expect(chart).to_be_in_viewport()
    # Check rendered positions directly. WebKit's intersection ratio for a
    # transformed SVG text node can be zero even when its glyphs are visible.
    assert await chart.evaluate(
        """svg => {
            const frame = svg.parentElement;
            const plot = svg.getBoundingClientRect();
            const ticks = [...svg.querySelectorAll('.chart-axis[text-anchor="end"]')];
            const dates = [...svg.querySelectorAll(".chart-date")].filter(
                date => getComputedStyle(date).visibility === "visible"
            );
            return plot.left >= 0 && plot.right <= innerWidth &&
                frame.scrollWidth <= frame.clientWidth && ticks.length >= 4 &&
                dates.length > 0 && ticks.every(tick => {
                    const line = tick.previousElementSibling.getBoundingClientRect();
                    const label = tick.getBoundingClientRect();
                    return label.top < line.y && label.bottom > line.y &&
                        label.right < line.x && label.left >= plot.left;
                }) && dates.every(date => {
                    const label = date.getBoundingClientRect();
                    return label.left >= plot.left && label.right <= plot.right &&
                        label.bottom <= plot.bottom && label.top > plot.top;
                });
        }"""
    )


@pytest.mark.parametrize("width", [320, 781])
async def test_frequency_chart_fits_sixteen_weeks(browser, browser_app, width):
    page = await signed_in_page(browser, browser_app, width)
    end = date.fromisoformat(browser_app["current_session_local_date"])
    start = end - timedelta(weeks=15)
    filters = f"range=custom&start={start}&end={end}&metric=volume"
    for path in ("?", f"/programs?program_id={browser_app['program_id']}&"):
        await page.goto(f"{browser_app['base_url']}/progress{path}{filters}")
        chart = page.locator(".frequency-chart")
        await expect(chart).to_be_visible()
        await expect(chart.locator("a")).to_have_count(16)
        if path.startswith("/programs"):
            await expect(page.locator(".history-entry").first).to_contain_text(
                end.strftime("%-d %b %Y")
            )
        await assert_chart_labels_fit(chart)
        ticks = chart.locator('.chart-axis[text-anchor="end"]')
        values = [
            float(label.replace(",", "")) for label in await ticks.all_text_contents()
        ]
        assert 4 <= len(values) <= 5
        assert values[0] == 0 and values[-1] > 0
        assert values == pytest.approx([values[1] * i for i in range(len(values))])
        # A long date at either edge must not shift a hit area into a neighboring week.
        assert await chart.locator("a").evaluate_all(
            """links => links.every(link => {
                const {x, y, width, height} = link.getBoundingClientRect();
                return document.elementFromPoint(x + width / 2, y + height / 2)?.closest("a") === link;
            })"""
        )
        latest = chart.locator("a").last
        selected_url = await latest.get_attribute("href")
        await latest.click()
        await expect(page).to_have_url(browser_app["base_url"] + selected_url)
        await expect(latest).to_have_attribute("aria-current", "true")
        focused = page.locator("#focused-sessions")
        await expect(focused).to_be_focused()
        await expect(latest.locator(".selection-mark")).to_be_visible()
        # The results focus can scroll the page between separate measurements.
        bounds, column = await latest.evaluate(
            """link => [".selection-mark", ".period-target"].map(
                selector => link.querySelector(selector).getBoundingClientRect().toJSON()
            )"""
        )
        assert bounds["height"] == pytest.approx(3, abs=0.1)
        assert bounds["y"] == pytest.approx(column["y"] + column["height"] + 2, abs=0.1)
        assert bounds["x"] + bounds["width"] / 2 == pytest.approx(
            column["x"] + column["width"] / 2, abs=0.1
        )
        await expect(focused.get_by_role("heading", level=2)).to_contain_text(
            end.strftime("%-d %b %Y")
        )
        await expect(focused.get_by_role("link")).to_contain_text("682 kg")
    await page.close()


async def test_clustered_chart_dates(
    browser,
):
    from pathlib import Path

    from jinja2 import Environment, FileSystemLoader

    frontend = Path(__file__).resolve().parents[1] / "app/frontend"
    env = Environment(loader=FileSystemLoader(frontend / "templates/progress"))
    axis = env.get_template("_dates.html").module
    frequency = env.get_template("_frequency_chart.html").module
    end = date(2026, 12, 17)
    points = [
        {"date": end - timedelta(days=i), "chart_x": 700 - index * 130}
        for index, i in enumerate((0, 16, 17, 19, 180))
    ][::-1]
    attempts = [
        {"chart_x": 48 + i * 8, "local_date": end - timedelta(days=(78 - i) // 2)}
        for i in range(79)
    ]
    charts = [
        (axis.session_dates(points, "date"), "17 Dec"),
        (axis.session_dates(attempts, "local_date"), "17 Dec"),
        (
            "".join(
                frequency.date_label(i, 55, end - timedelta(days=54 - i))
                for i in range(55)
            ),
            "17 Dec",
        ),
    ]
    page = await browser.new_page()
    await page.set_content(
        "".join(
            f'<svg viewBox="0 0 720 240" width="720">{svg}</svg>' for svg, _ in charts
        )
    )
    await page.add_style_tag(path=frontend / "static/styles.css")
    for i, (_, latest) in enumerate(charts):
        labels = page.locator("svg").nth(i).locator("text")
        assert latest in await labels.all_text_contents()
        boxes = await labels.evaluate_all(
            "els => els.map(el => el.getBBox()).sort((a,b) => a.x-b.x).map(b => [b.x,b.x+b.width])"
        )
        assert len(boxes) >= 2
        assert boxes[-1][1] <= 720
        for left, right in zip(boxes, boxes[1:]):
            assert left[1] < right[0]


async def test_overview_selection_survives_session_visit(browser, browser_app):
    base = browser_app["base_url"]
    page = await browser.new_page(
        viewport={"width": 390, "height": 844}, has_touch=True
    )
    await page.context.add_cookies(
        [{"name": "session", "value": browser_app["session_cookie"], "url": base}]
    )
    await page.goto(base + "/progress?range=4w")
    today = page.locator('.activity-date-link[aria-current="date"]')
    await expect(today).to_have_accessible_name(re.compile("Today. Completed"))
    await today.tap()
    await expect(today).to_have_accessible_name(re.compile("Selected"))
    await page.locator(".frequency-chart a").first.tap()
    await expect(page.locator("#focused-sessions")).to_contain_text("No qualifying")
    await expect(
        page.locator(".frequency-chart a").first.locator(".selection-mark")
    ).to_be_visible()
    await expect(page.locator(".progress-table tr[aria-current]")).to_have_count(0)
    period = page.locator(".frequency-chart a").last
    await period.press("Enter")
    await page.get_by_role("link", name="Show frequency table").click()
    row = page.get_by_role("table", name="Training sessions by week").locator(
        'tr[aria-current="true"]'
    )
    await expect(row).to_contain_text("1")
    await expect(period).to_be_hidden()
    await page.get_by_role("link", name="Show chart").click()
    await expect(period).to_be_visible()
    await expect(row).to_be_hidden()
    await page.get_by_role("link", name="Show frequency table").click()
    await row.get_by_role("link").press("Enter")
    await page.locator("#focused-sessions a").click()
    await expect(page).to_have_url(
        base + "/sessions/" + browser_app["current_session_id"]
    )
    await page.go_back()
    await expect(period).to_have_attribute("aria-current", "true")
    await expect(row).to_be_visible()
    await page.close()


async def change_chart_measure(group):
    # The initial measure differs by tab. Wait for the newly rendered choice
    # before opening an overlay that the HTMX response would otherwise replace.
    choice = group.get_by_role("button", pressed=False).first
    value = await choice.get_attribute("value")
    button = group.locator(f'button[value="{value}"]')
    await button.click()
    await expect(button).to_have_attribute("aria-pressed", "true")


@pytest.mark.parametrize("width", [390, 1280])
async def test_progress_session_history_dialog(browser, browser_app, width):
    page = await signed_in_page(browser, browser_app, width)
    base = browser_app["base_url"]
    day = browser_app["current_session_local_date"]
    session = f"/sessions/{browser_app['current_session_id']}"
    opener = page.locator("#recent-sessions").get_by_role("button", name="Sessions")
    dialog = page.get_by_role("dialog", name="Session history")
    for tab in ("exercise", "workout", "program"):
        url = (
            f"{base}/progress/{tab}s?{tab}_id={browser_app[tab + '_id']}"
            f"&range=custom&start={day}&end={day}"
        )
        await page.goto(url)
        # A filter swap replaces just the view, including the dialog.
        measures = page.get_by_role("group", name="Chart measure")
        await change_chart_measure(measures)
        await expect(page).to_have_url(re.compile("metric="))
        url = page.url
        await opener.press("Enter")
        await expect(dialog.get_by_role("button", name="Close")).to_be_focused()
        await expect(dialog.get_by_role("button", name="Close")).to_have_css(
            "border-radius", "50%"
        )
        row = dialog.get_by_role("link")
        await expect(row).to_have_count(1)
        await expect(row).to_have_attribute("href", session)
        await expect(row).to_contain_text("682 kg")
        await row.click()
        await expect(page).to_have_url(base + session)
        await page.go_back()
        await expect(row).to_be_focused()
        await page.go_back()
        await expect(page).to_have_url(url)
        await expect(dialog).to_be_hidden()
        await expect(opener).to_be_focused()
        await opener.click()
        await page.keyboard.press("Escape")
        await expect(page).to_have_url(url)
        await expect(opener).to_be_focused()
        await page.get_by_role("link", name="Show table", exact=True).click()
        await expect(page.get_by_role("table")).to_be_visible()
    await page.close()


@pytest.mark.parametrize("width", [390, 1280])
async def test_progress_steps_through_chart_and_calendar_dates(
    browser, browser_app, width
):
    page = await signed_in_page(browser, browser_app, width)
    end = date.fromisoformat(browser_app["current_session_local_date"])
    start = end - timedelta(days=1)
    base = browser_app["base_url"]
    await page.goto(
        f"{base}/progress?bucket=daily&range=custom&start={start}&end={end}&metric=volume"
    )
    panel = page.locator("#focused-sessions")
    previous = panel.get_by_role("button", name="Previous date")
    following = panel.get_by_role("button", name="Next date")
    await page.locator(".frequency-chart a").last.press("Enter")
    await expect(panel).to_be_focused()
    await expect(panel).to_contain_text("Volume · 682 kg")
    await expect(following).to_be_disabled()
    await previous.click()
    await expect(panel).to_contain_text("No qualifying sessions")
    await expect(previous).to_be_disabled()
    await following.press("Enter")
    await expect(panel).to_contain_text("Volume · 682 kg")
    await expect(page.locator(".frequency-chart a").last).to_have_attribute(
        "aria-current", "true"
    )
    await page.locator(".activity-date-link").last.click()
    await expect(panel).to_contain_text("1 session")
    await expect(following).to_be_disabled()
    await previous.click()
    await expect(panel).to_contain_text("0 sessions")
    await expect(previous).to_be_enabled()
    await previous.click()
    await expect(page).to_have_url(
        re.compile(f"focus_start={start - timedelta(days=1)}")
    )
    await expect(page.get_by_label("Date range")).to_have_value("custom")
    await page.locator(".activity-date-link").first.click()
    await expect(previous).to_be_disabled()
    await page.close()


@pytest.mark.parametrize("width", [390, 1280])
async def test_progress_controls_and_scoped_records(browser, browser_app, width):
    base = browser_app["base_url"]
    page = await browser.new_page(viewport={"width": width, "height": 844})
    await page.context.add_cookies(
        [{"name": "session", "value": browser_app["session_cookie"], "url": base}]
    )
    await page.goto(base + "/progress")
    await page.get_by_role("button", name="4W", exact=True).click()
    await expect(page).to_have_url(re.compile("range=4w"))
    await page.get_by_role("button", name="Month", exact=True).click()
    await expect(page.get_by_role("heading", name="Sessions per month")).to_be_visible()
    for tab in ["exercise", "program", "workout"]:
        entity = browser_app[f"{tab}_id"]
        await page.goto(f"{base}/progress/{tab}s?{tab}_id={entity}")
        heading = "Personal records" if tab == "exercise" else "Recent records"
        records = page.get_by_role("region", name=heading)
        await expect(records.get_by_role("link").first).to_have_attribute(
            "href", f"/sessions/{browser_app['current_session_id']}"
        )
        chart = page.get_by_role("group", name="Chart measure")
        await expect(chart).to_be_visible()
        assert await page.evaluate("document.body.scrollWidth <= innerWidth")
        if width == 390:
            if tab != "workout":
                await page.get_by_role("button", name="Filter", exact=True).click()
                await expect(
                    page.locator(
                        "select[name=run_id]"
                        if tab == "program"
                        else "select[name=workout_id]"
                    )
                ).to_be_visible()
        else:
            assert (
                abs(
                    (await chart.bounding_box())["y"]
                    - (await records.bounding_box())["y"]
                )
                < 130
            )
        await change_chart_measure(chart)
        await page.get_by_role("button", name=f"Choose {tab}").click()
        await expect(
            page.get_by_role("dialog").get_by_role("searchbox")
        ).to_be_focused()
        dialog = page.get_by_role("dialog")
        search = dialog.get_by_role("searchbox")
        await search.fill("no matching workout")
        await expect(dialog.get_by_text("No matching", exact=False)).to_be_visible()
        if tab == "exercise":
            await search.fill("squat")
            await dialog.get_by_role(
                "button", name=re.compile("Playwright Back Squat")
            ).click()
            await expect(
                page.get_by_role("heading", name="Playwright Back Squat")
            ).to_be_visible()
            await expect(records.get_by_role("link")).to_have_count(0)
        else:
            await page.keyboard.press("Escape")
            await expect(
                page.get_by_role("button", name=f"Choose {tab}")
            ).to_be_focused()
    await page.close()


@pytest.mark.parametrize("width", [390, 1280])
async def test_exercise_scope_focus_after_swap(browser, browser_app, width):
    page = await signed_in_page(browser, browser_app, width)
    await page.goto(
        f"{browser_app['base_url']}/progress/exercises?exercise_id={browser_app['exercise_id']}"
    )
    toggle = page.get_by_role("button", name="Filter", exact=True)
    if width == 390:
        await toggle.click()
    program = page.get_by_role("combobox", name="Program", exact=True)
    workout = page.get_by_role("combobox", name="Workout", exact=True)
    for field, key in [(program, "program_id"), (workout, "workout_id")]:
        await field.press("ArrowDown")
        await expect(page).to_have_url(re.compile(f"{key}={browser_app[key]}"))
        await expect(field).to_be_focused()
    await program.press("Home")
    await expect(page).not_to_have_url(re.compile(browser_app["program_id"]))
    await expect(toggle if width == 390 else program).to_be_focused()
    await page.close()


async def test_retry_exercise_after_network_failure(browser, browser_app):
    page = await signed_in_page(browser, browser_app, 390)
    url = (
        f"{browser_app['base_url']}/progress/exercises"
        f"?exercise_id={browser_app['exercise_id']}"
        f"&program_id={browser_app['program_id']}&workout_id={browser_app['workout_id']}"
    )
    await page.goto(url)
    picker = page.get_by_role("button", name="Choose exercise")
    squat = page.get_by_role("dialog").get_by_role(
        "button", name=re.compile("Playwright Back Squat")
    )
    await page.route(
        "**/progress/exercises?*", lambda route: route.abort("failed"), times=1
    )
    await picker.click()
    squat_id = await squat.get_attribute("value")
    await squat.click()
    await expect(page.get_by_role("alert")).to_contain_text("Could not update")
    await expect(page).to_have_url(url)
    await expect(
        page.get_by_role("heading", name="Playwright Bench Press")
    ).to_be_visible()
    for field in ("exercise_id", "program_id", "workout_id"):
        await expect(page.locator(f"[name={field}]")).to_have_value(browser_app[field])
    await expect(page.locator("select[name=metric]")).to_be_enabled()
    await picker.click()
    await squat.click()
    await expect(
        page.get_by_role("heading", name="Playwright Back Squat")
    ).to_be_visible()
    await expect(page.get_by_role("alert")).to_be_hidden()
    assert f"exercise_id={squat_id}" in page.url
    for field in ("program_id", "workout_id"):
        await expect(page.locator(f"[name={field}]")).to_have_value("")
    await page.close()


async def test_retry_chart_measure_after_failed_response(browser, browser_app):
    page = await signed_in_page(browser, browser_app, 390)
    await page.goto(browser_app["base_url"] + "/progress")
    cards = page.get_by_role("region", name="Overview statistics")
    volume = cards.get_by_role("button", name=re.compile("^Volume"))
    await page.route("**/progress?*", lambda route: route.fulfill(status=503), times=1)
    async with page.expect_response("**/progress?*") as request:
        await volume.click()
    assert (await request.value).status == 503
    await expect(page.locator(".htmx-request")).to_have_count(0)
    await expect(volume).to_have_attribute("aria-pressed", "false")
    await expect(page.get_by_role("alert")).to_contain_text("Could not update")
    await expect(page.locator("select[name=metric]")).to_have_value("sessions")
    await volume.click()
    await expect(volume).to_have_attribute("aria-pressed", "true")
    await expect(page.get_by_role("heading", name="Volume per week")).to_be_visible()
    await page.close()


@pytest.mark.parametrize("width", [390, 1280])
async def test_overview_metric_cards_and_custom_dates(browser, browser_app, width):
    base = browser_app["base_url"]
    page = await browser.new_page(viewport={"width": width, "height": 844})
    await page.context.add_cookies(
        [{"name": "session", "value": browser_app["session_cookie"], "url": base}]
    )
    await page.goto(base + "/progress")
    cards = page.get_by_role("region", name="Overview statistics")
    await expect(cards.locator(".metric-label svg")).to_have_count(4)
    if width == 1280:
        await expect(cards.locator(".progress-sparkline:visible")).to_have_count(4)
    duration = cards.get_by_role("button", name=re.compile("^Training time"))
    await duration.click()
    await expect(duration).to_have_attribute("aria-pressed", "true")
    await page.get_by_role("button", name="Training time per week").click()
    measure = page.get_by_role("dialog", name="Chart measure")
    # Click Day at the first opportunity after the new chart appears. The
    # fallback without HTMX replaces the document instead of swapping the view.
    swapping = await page.evaluate("Boolean(window.htmx)")
    if swapping:
        await page.evaluate(
            """() => document.body.addEventListener("htmx:afterSwap", () => {
                setTimeout(() => document.querySelector(
                    '[data-switch="bucket"] button[value="daily"]'
                ).click(), 0)
            }, {once: true})"""
        )
    await measure.get_by_role("button", name="Volume", exact=True).click()
    if not swapping:
        await expect(
            page.get_by_role("heading", name="Volume per week")
        ).to_be_visible()
        await page.get_by_role("button", name="Day", exact=True).click()
    await expect(page.get_by_role("heading", name="Volume per day")).to_be_visible()
    bars = page.locator(".frequency-chart a")
    await bars.last.focus()
    await page.keyboard.press("ArrowLeft")
    await expect(bars.nth(await bars.count() - 2)).to_be_focused()
    await page.keyboard.press("ArrowRight")
    await expect(bars.last).to_be_focused()
    await expect(page.locator(".progress-tip")).to_contain_text("682 kg")
    await page.get_by_role("button", name="Custom", exact=True).click()
    dates = page.get_by_role("dialog", name="Custom dates")
    day = browser_app["current_session_local_date"]
    await dates.get_by_label("From").fill(day)
    await dates.get_by_label("Through").fill(day)
    await dates.get_by_role("button", name="Apply range").click()
    await expect(page).to_have_url(re.compile("range=custom"))
    await expect(bars).to_have_count(1)
    await bars.first.press("Enter")
    await expect(page.locator("#focused-sessions a")).to_have_attribute(
        "href", f"/sessions/{browser_app['current_session_id']}"
    )
    await page.get_by_role("button", name="Close selection").click()
    await expect(page.locator("#focused-sessions")).to_have_count(0)
    await expect(page.get_by_role("heading", name="Volume per day")).to_be_visible()
    await expect(page).to_have_url(re.compile(f"start={day}.*metric=volume"))
    await page.close()


@pytest.mark.parametrize("width", [390, 1280])
async def test_progress_all_history_preserves_subject(browser, browser_app, width):
    from urllib.parse import parse_qs, urlsplit

    page = await signed_in_page(browser, browser_app, width)
    origin = "/sessions/" + browser_app["current_session_id"]
    for path, subject in (
        ("", "bucket=weekly"),
        ("/exercises", "exercise_id=" + browser_app["exercise_id"]),
        ("/workouts", "workout_id=" + browser_app["workout_id"]),
        ("/programs", "program_id=" + browser_app["program_id"]),
    ):
        await page.goto(
            f"{browser_app['base_url']}/progress{path}?{subject}"
            f"&range=custom&start=2000-01-03&end=2000-01-09&return_to={origin}"
        )
        empty = page.locator(".progress-empty")
        await expect(empty).to_contain_text("No results in this range")
        all_time = empty.get_by_role("link", name="All history")
        await expect(all_time.locator("svg")).to_be_visible()
        await all_time.click()
        await expect(empty).to_have_count(0)
        query = parse_qs(urlsplit(page.url).query)
        field, value = subject.split("=")
        assert query[field] == [value]
        assert query["range"] == ["all"]
        assert query["return_to"] == [origin]
        assert "start" not in query and "end" not in query
    await page.close()


@pytest.mark.parametrize("browser_app", ["fresh"], indirect=True)
@pytest.mark.parametrize(
    "width,theme",
    [(320, "dark"), (390, "light"), (390, "dark"), (1280, "light"), (1280, "dark")],
)
async def test_phone_workout_chart_with_eleven_attempts(
    browser, browser_app, width, theme
):
    engine = create_engine(browser_app["database_url"])
    with Session(engine) as db:
        program = db.get(Program, browser_app["program_id"])
        program.name = "Strength 4×"
        workout = db.get(Workout, browser_app["workout_id"])
        workout.name = "Lower body B"
        lift = workout.exercises[0]
        for offset in range(11):
            end = datetime(2025, 1, 1, 12) + timedelta(days=offset)
            db.add(
                WorkoutSession(
                    user_id=program.user_id,
                    workout_id=workout.id,
                    started_at=end - timedelta(hours=1),
                    finished_at=end,
                    sets=[
                        SessionSet(
                            workout_exercise_id=lift.id,
                            set_number=1,
                            completed=True,
                            completed_at=end,
                            weight_kg=750 - offset,
                            reps_completed=10,
                        )
                    ],
                )
            )
        db.commit()
    engine.dispose()
    page = await signed_in_page(browser, browser_app, width, height=568)
    await page.add_init_script(f"localStorage.setItem('theme','{theme}')")
    base = browser_app["base_url"] + "/progress/"
    if width == 320:
        await page.goto(base + f"programs?program_id={browser_app['program_id']}")
        await page.evaluate("document.fonts.ready")
        title = page.get_by_role("heading", name="Strength 4×")
        assert await title.evaluate(
            "el => el.offsetHeight < 2 * parseFloat(getComputedStyle(el).lineHeight)"
        )
        filters = page.get_by_role("button", name="Filter", exact=True)
        await expect(filters.locator("svg")).to_be_visible()
        await expect(filters.locator("span")).to_be_hidden()
        await filters.click()
        await expect(page.locator("#progress-scope")).to_be_visible()
    await page.goto(
        base
        + f"workouts?workout_id={browser_app['workout_id']}&range=custom&start=2025-01-01&end=2025-01-11&metric=volume"
    )
    chart = page.locator(".workout-chart")
    await expect(page.locator("html")).to_have_css("color-scheme", theme)
    await expect(chart.locator("a")).to_have_count(11)
    await assert_chart_labels_fit(chart)
    measures = page.get_by_role("group", name="Chart measure")
    await expect(measures.get_by_role("button").first).to_be_in_viewport(ratio=1)
    last = measures.get_by_role("button").last
    await last.press("Enter")
    await expect(last).to_have_attribute("aria-pressed", "true")
    await expect(last).to_be_focused()
    await expect(last).to_be_in_viewport(ratio=1)
    await expect(chart).to_be_in_viewport()
    await page.close()


async def test_calendar_returns_to_chosen_finish(browser, browser_app):
    engine = create_engine(browser_app["database_url"])
    with Session(engine) as db:
        current = db.get(WorkoutSession, browser_app["current_session_id"])
        earlier = (
            db.query(WorkoutSession)
            .filter(WorkoutSession.finished_at < current.finished_at)
            .one()
        )
        earlier.started_at = current.started_at
        earlier.finished_at = current.finished_at
        session_url = f"/sessions/{earlier.id}"
        db.commit()
    engine.dispose()

    page = await signed_in_page(browser, browser_app, 390)
    base = browser_app["base_url"]
    day = browser_app["current_session_local_label"]
    await page.goto(base + "/progress?range=4w")
    await page.get_by_role("link", name=f"{day}: 2 sessions").press("Enter")
    selected = page.url
    panel = page.locator("#focused-sessions")
    await expect(panel).to_be_focused()
    await expect(panel.get_by_role("link")).to_have_count(2)
    chosen = panel.locator(f'a[href="{session_url}"]')
    await chosen.press("Enter")
    await expect(page).to_have_url(base + session_url)
    await page.go_back()
    await expect(page).to_have_url(selected)
    await expect(chosen).to_be_focused()
    await expect(
        page.locator(".activity-date-link[data-selected]")
    ).to_have_accessible_name(re.compile(f"{day}: 2 sessions"))
    await expect(page.get_by_label("Training streak summaries")).to_contain_text(
        re.compile(r"Current streak\s*1 week\b")
    )
    await page.close()


async def test_progress_native_dates(browser, browser_app):
    base = browser_app["base_url"]
    page = await browser.new_page(
        java_script_enabled=False, viewport={"width": 390, "height": 844}
    )
    await page.context.add_cookies(
        [{"name": "session", "value": browser_app["session_cookie"], "url": base}]
    )
    for tab in ["", "/programs", "/workouts", "/exercises"]:
        path = base + "/progress" + tab
        if tab:
            kind = tab[1:-1] + "_id"
            path += f"?{kind}={browser_app[kind]}"
        await page.goto(path)
        if tab in ("/programs", "/exercises"):
            await expect(
                page.get_by_role("button", name="Filter", exact=True)
            ).to_be_hidden()
            scope = "Program run" if tab == "/programs" else "Program"
            await expect(
                page.get_by_role("combobox", name=scope, exact=True)
            ).to_be_visible()
        await page.get_by_label("Date range").select_option("custom")
        await expect(page.get_by_label("From", exact=True).first).to_be_enabled()
        await page.get_by_label("From", exact=True).first.fill("2000-01-03")
        await page.get_by_label("Through", exact=True).first.fill("2000-01-09")
        await page.get_by_role("button", name="Apply filters").click()
        await expect(
            page.get_by_role("heading", name="No results in this range")
        ).to_be_visible()
        assert "range=custom" in page.url and "start=2000-01-03" in page.url
        await expect(page.get_by_label("Date range")).to_have_value("custom")
    await page.close()


@pytest.mark.parametrize("theme", ["light", "dark"])
async def test_progress_filter_history(browser, browser_app, theme):
    page = await signed_in_page(browser, browser_app, 390)
    await page.add_init_script(f"localStorage.setItem('theme','{theme}')")
    await page.goto(browser_app["base_url"] + "/progress?range=4w&bucket=daily")
    await page.add_style_tag(content="html { font-size: 150% }")
    requests = []
    page.on(
        "request",
        lambda r: requests.append(r.url) if "hx-request" in r.headers else None,
    )
    active = page.get_by_role("navigation", name="Progress views").locator(
        "[aria-current=page]"
    )
    account = page.locator(".account-menu summary")
    await account.click()
    await page.keyboard.press("Escape")
    await expect(account).to_be_focused()
    addresses = []
    for label, unit in [("Week", "week"), ("Month", "month")]:
        switch = page.get_by_role("button", name=label, exact=True)
        await switch.press("Enter")
        await expect(
            page.get_by_role("heading", name=f"Sessions per {unit}")
        ).to_be_visible()
        await expect(switch).to_have_attribute("aria-pressed", "true")
        await expect(switch).to_be_focused()
        await expect(active).to_have_text("Overview")
        assert await page.evaluate("document.body.scrollWidth <= innerWidth")
        addresses.append(page.url)
    assert requests == addresses
    for go, index, unit in [(page.go_back, 0, "week"), (page.go_forward, 1, "month")]:
        await go()
        await expect(page).to_have_url(addresses[index])
        await expect(
            page.get_by_role("heading", name=f"Sessions per {unit}")
        ).to_be_visible()
        await expect(
            page.get_by_role("button", name=unit.title(), exact=True)
        ).to_have_attribute("aria-pressed", "true")
        await expect(page.locator(".account-menu[open]")).to_have_count(0)
        storage = await page.evaluate("JSON.stringify([localStorage,sessionStorage])")
        assert "htmx-history-cache" not in storage
        assert browser_app["current_session_id"] not in storage
        assert "Browser Test Workout" not in storage
    await page.close()


async def test_custom_range_retry(browser, browser_app):
    page = await signed_in_page(browser, browser_app, 390)
    url = browser_app["base_url"] + "/progress?range=4w"
    await page.goto(url)
    custom = page.get_by_role("button", name="Custom")
    dates = page.get_by_role("dialog", name="Custom dates")
    apply = dates.get_by_role("button", name="Apply range")
    await custom.press("Enter")
    await dates.get_by_label("From").fill("2000-01-01")
    await dates.get_by_label("Through").fill("2000-01-02")
    pending = asyncio.Event()
    release = asyncio.Event()

    async def fail(route):
        pending.set()
        await release.wait()
        await route.fulfill(status=503)

    await page.route("**/progress?*", fail, times=1)
    try:
        await apply.click()
        await asyncio.wait_for(pending.wait(), timeout=5)
        await custom.press("Enter")
        await expect(apply).to_be_disabled(timeout=1000)
        await expect(apply).to_have_attribute("aria-busy", "true")
    finally:
        release.set()
    await expect(apply).to_be_enabled()
    await page.keyboard.press("Escape")
    await expect(page.get_by_role("alert")).to_contain_text("Could not update")
    await expect(page).to_have_url(url)
    await expect(page.get_by_role("button", name="4W")).to_have_attribute(
        "aria-pressed", "true"
    )
    await custom.press("Enter")
    await dates.get_by_label("From").fill("2000-01-01")
    await dates.get_by_label("Through").fill("2000-01-02")
    await apply.click()
    await expect(
        page.get_by_role("heading", name="No results in this range")
    ).to_be_visible()
    await expect(page.get_by_role("alert")).to_have_count(0)
    await expect(page).to_have_url(re.compile("range=custom"))
    await page.close()


async def test_progress_subject_picker_updates_results(browser, browser_app):
    engine = create_engine(browser_app["database_url"])
    with Session(engine) as db:
        program = db.get(Program, browser_app["program_id"])
        other = Program(user_id=program.user_id, name="Recovery plan")
        db.add(other)
        workout = Workout(program=other, day_number=1, name="Mobility")
        db.add(workout)
        db.flush()
        choices = [
            ("program", other.name, other.id),
            ("workout", workout.name, workout.id),
        ]
        db.commit()
    engine.dispose()
    page = await signed_in_page(browser, browser_app, 390)
    for kind, name, key in choices:
        url = (
            browser_app["base_url"]
            + f"/progress/{kind}s?{kind}_id={browser_app[kind + '_id']}"
        )
        await page.goto(url)
        opener = page.get_by_role("button", name=f"Choose {kind}")
        await opener.press("Enter")
        search = page.get_by_role("dialog").get_by_role("searchbox")
        await search.fill(name)
        await search.press("Enter")
        await expect(page.get_by_role("heading", name=name, exact=True)).to_be_visible()
        await expect(page).to_have_url(re.compile(f"{kind}_id={key}"))
        await expect(
            page.get_by_role("heading", name="No results in this range")
        ).to_be_visible()
        await expect(opener).to_be_focused()
        await page.go_back()
        await expect(page).to_have_url(url)
        await expect(page.locator(".history-entry").first).to_be_visible()
    await page.close()
