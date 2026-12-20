async def signed_in_page(browser, browser_app, width=None, *, height=844):
    viewport = {"width": width, "height": height} if width else None
    page = await browser.new_page(viewport=viewport)
    await page.context.add_cookies(
        [
            {
                "name": "session",
                "value": browser_app["session_cookie"],
                "url": browser_app["base_url"],
            }
        ]
    )
    return page


async def open_section(page, width, name):
    if width == 390:
        await page.get_by_role("button", name="Navigation menu").click()
    await page.locator("header").get_by_role("link", name=name, exact=True).click()
