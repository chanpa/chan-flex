from io import BytesIO

from PIL import Image
from playwright.async_api import Page, expect


async def select_exercise_metric(page: Page, metric: str, chart_name: str) -> None:
    settling = page.locator("#progress-view.htmx-settling")
    await expect(settling).to_have_count(0)
    await page.get_by_label("Exercise chart metric").select_option(metric)
    await expect(page.get_by_role("group", name=chart_name, exact=True)).to_be_visible()
    await expect(settling).to_have_count(0)


async def assert_tab_spacing(page: Page, width: int) -> None:
    await page.evaluate("document.fonts.ready")
    header = await page.locator("body > header").bounding_box()
    crumb = await page.locator(".breadcrumbs").bounding_box()
    padding = 24 if width == 390 else 40
    resume = page.locator(".resume-links")
    if await resume.count():
        last = await resume.get_by_role("link").last.bounding_box()
        assert crumb["y"] - (last["y"] + last["height"]) == 16
    else:
        assert crumb["y"] - header["height"] == padding

    # Isolate the actual letters so padding and line height count as whitespace.
    async def text_bounds(locator):
        box = await locator.bounding_box()
        png = await locator.screenshot(
            style="""
            .breadcrumbs, .progress-tab {
                background: black !important;
                border-color: black !important;
            }
            .breadcrumbs *, .breadcrumbs, .progress-tab { color: white !important; }
            """
        )
        image = Image.open(BytesIO(png)).convert("L")
        _, top, _, bottom = image.crop((2, 0, image.width - 2, image.height)).getbbox()
        return box["y"] + top, box["y"] + bottom

    top, bottom = await text_bounds(page.locator(".breadcrumbs"))
    tab_top, _ = await text_bounds(page.locator(".progress-tab").first)
    # Resume changes only the space above the breadcrumb, never the tab row.
    above = top - crumb["y"] + padding
    below = tab_top - bottom
    title = page.locator(".progress-heading")
    if await title.count():
        heading = await title.bounding_box()
        assert bottom < heading["y"] < tab_top
        below -= heading["height"]
    assert abs(above - below) <= 2, (above, below)
