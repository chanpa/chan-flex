async def sign_in_locally(page, base_url):
    # Use the local login flow for the account without an active Session.
    response = await page.request.get(f"{base_url}/auth/login")
    assert response.status == 200 and response.url == f"{base_url}/"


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


async def start_workout(button):
    await button.click()
    # The form is visible before the module handling its submit event runs.
    # An early click can navigate to the JSON response instead of updating it.
    await button.page.wait_for_load_state("domcontentloaded")
