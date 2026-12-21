import re

import pytest
from playwright.async_api import expect
from progress_helpers import assert_tab_spacing

pytestmark = pytest.mark.asyncio(loop_scope="session")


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
    titles = await page.locator(".activity-day title").all_text_contents()
    await assert_svg_tooltips(page)
    for label, path in views.items():
        separator = "&" if path else "?"
        await page.goto(f"{base}/progress{path}{separator}range=1y")
        await assert_svg_tooltips(page)
        tabs = page.get_by_role("navigation", name="Progress views")
        await expect(tabs.locator('[aria-current="page"]')).to_have_text(label)
        await assert_tab_spacing(page, width)
        # Compare the same strip across pages, masking only selected styling.
        image = await tabs.screenshot(
            path=tmp_path / f"{label}.png",
            animations="disabled",
            style="""
                    .progress-tabs { background: var(--bg-elevated); }
                    .progress-tab.is-active {
                        color: var(--text-muted); border-color: transparent;
                    }
                    """,
        )
        if label == "Overview":
            assert (
                await page.locator(".activity-date-link title").all_text_contents()
                == titles
            )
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
            ticks = page.locator('.frequency-chart text[y="220"]')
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
                page.locator(".exercise-chart text").filter(has_text="62.0 kg")
            ).to_be_visible()
            await star.press("Enter")
            row = page.get_by_role("row").and_(page.locator(":target"))
            await expect(row).to_be_in_viewport()
            await expect(row).to_contain_text("62")
            selected = page.url
            await row.get_by_role("link").click()
            await expect(page).to_have_url(
                f"{base}/sessions/{browser_app['current_session_id']}"
            )
            await page.go_back()
            await expect(page).to_have_url(selected)
            await expect(row).to_be_in_viewport()


async def test_clustered_chart_dates(
    browser,
):
    from datetime import date, timedelta
    from pathlib import Path

    from jinja2 import Environment, FileSystemLoader

    frontend = Path(__file__).resolve().parents[1] / "app/frontend"
    env = Environment(loader=FileSystemLoader(frontend / "templates/progress"))
    axis = env.get_template("_dates.html").module
    frequency = env.get_template("_frequency_chart.html").module
    end = date(2026, 12, 17)
    points = [{"date": end - timedelta(days=i)} for i in (180, 19, 17, 16, 0)]
    attempts = [
        {"x": 48 + i * 8, "local_date": end - timedelta(days=(78 - i) // 2)}
        for i in range(79)
    ]
    charts = [
        (axis.exercise_dates(points, end - timedelta(days=365), end), "Dec 2026"),
        (axis.workout_dates(attempts), "Dec 17"),
        (
            "".join(
                frequency.bar(i, 55, 10, end - timedelta(days=54 - i))
                for i in range(55)
            ),
            "Dec 17",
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
    await page.get_by_role("button", name="Monthly").click()
    await expect(page.get_by_role("heading", name="Monthly sessions")).to_be_visible()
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
        await chart.get_by_role("button").nth(1).click()
        await expect(chart.get_by_role("button").nth(1)).to_have_attribute(
            "aria-pressed", "true"
        )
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
