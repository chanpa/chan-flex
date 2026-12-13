import pytest
from playwright.async_api import async_playwright, expect


@pytest.mark.parametrize("width", [390, 1280])
@pytest.mark.parametrize("theme", ["light", "dark"])
async def test_progress_visuals(browser_app, width, theme, tmp_path):
    base = browser_app["base_url"]
    views = {
        "Overview": "",
        "Exercises": f"/exercises?exercise_id={browser_app['exercise_id']}",
        "Workouts": f"/workouts?workout_id={browser_app['workout_id']}",
        "Programs": f"/programs?program_id={browser_app['program_id']}",
    }
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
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
                    route.continue_()
                    if route.request.url.startswith(base)
                    else route.abort()
                ),
            )
            for label, path in views.items():
                separator = "&" if path else "?"
                await page.goto(f"{base}/progress{path}{separator}range=1y")
                tabs = page.get_by_role("navigation", name="Progress views")
                await expect(tabs.locator('[aria-current="page"]')).to_have_text(label)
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
                    gold = "rgb(250, 204, 21)" if theme == "dark" else "rgb(161, 98, 7)"
                    await expect(page.locator("svg .record-gold").first).to_have_css(
                        "fill", gold
                    )
        finally:
            await browser.close()
