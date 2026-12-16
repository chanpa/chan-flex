from playwright.async_api import Page, expect


async def select_exercise_metric(page: Page, metric: str, chart_name: str) -> None:
    settling = page.locator("#progress-view.htmx-settling")
    await expect(settling).to_have_count(0)
    await page.get_by_label("Exercise chart metric").select_option(metric)
    await expect(page.get_by_role("group", name=chart_name, exact=True)).to_be_visible()
    await expect(settling).to_have_count(0)
