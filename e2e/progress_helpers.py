from io import BytesIO

from PIL import Image
from playwright.async_api import Page, expect


async def select_exercise_metric(page: Page, metric: str, chart_name: str) -> None:
    settling = page.locator("#progress-view.htmx-settling")
    await expect(settling).to_have_count(0)
    await page.get_by_label("Exercise chart metric").select_option(metric)
    await expect(page.get_by_role("group", name=chart_name, exact=True)).to_be_visible()
    await expect(settling).to_have_count(0)


async def assert_breadcrumb_spacing(page: Page) -> None:
    await page.evaluate("document.fonts.ready")
    previous = page.locator("body > header")
    crumb = await page.locator(".breadcrumbs").bounding_box()
    resume = page.locator(".resume-links")
    if await resume.count():
        previous = resume.get_by_role("link").last
    box = await previous.bounding_box()
    edge = box["y"] + box["height"]
    assert crumb["y"] - edge == 16

    # Isolate the actual letters so padding and line height count as whitespace.
    async def text_bounds(locator):
        box = await locator.bounding_box()
        png = await locator.screenshot(
            style="""
            .breadcrumbs, .progress-heading {
                background: black !important;
                border-color: black !important;
            }
            .breadcrumbs *, .breadcrumbs, .progress-heading { color: white !important; }
            """
        )
        image = Image.open(BytesIO(png)).convert("L")
        _, top, _, bottom = image.crop((2, 0, image.width - 2, image.height)).getbbox()
        return box["y"] + top, box["y"] + bottom

    top, bottom = await text_bounds(page.locator(".breadcrumbs"))
    title_top, _ = await text_bounds(page.locator(".progress-heading"))
    above = top - edge
    below = title_top - bottom
    assert abs(above - below) <= 2, (above, below)
