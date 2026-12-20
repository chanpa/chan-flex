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
