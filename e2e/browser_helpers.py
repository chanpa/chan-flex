import asyncio

from playwright.async_api import expect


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


async def open_section(page, name):
    await (
        page.get_by_role("navigation", name="Main")
        .get_by_role("link", name=name, exact=True)
        .click()
    )


async def start_workout(button):
    await button.click()
    await button.page.locator("#finish-form, [data-start-conflict]").wait_for()
    # The form is visible before the module handling its submit event runs.
    # An early click can navigate to the JSON response instead of updating it.
    await button.page.wait_for_load_state("domcontentloaded")


async def review_workout(page):
    await page.get_by_role("button", name="Workout options").click()
    await page.get_by_role("button", name="Workout notes").click()


async def jump_to(card):
    page = card.page
    key = await card.get_attribute("id")
    if not await page.get_by_role("dialog", name="Exercise order").is_visible():
        await page.get_by_role("button", name="Order", exact=True).click()
    await page.locator(f'#session-order a[href="#{key}"]').click()


async def reorder_workout(page):
    await page.get_by_role("button", name="Order", exact=True).click()
    await page.get_by_role("button", name="Reorder").click()


async def confirm_finish(page):
    await page.locator("#finish-form button").click()
    await (
        page.get_by_role("dialog", name="Finish ")
        .get_by_role("button", name="Finish workout")
        .click()
    )


async def discard_workout(page):
    await page.get_by_role("button", name="Workout options").click()
    await page.get_by_role("button", name="Discard workout").click()
    await (
        page.get_by_role("dialog", name="Discard this workout?")
        .get_by_role("button", name="Discard workout")
        .click()
    )


async def confirm_program_action(page, label):
    if label == "Complete run":
        await page.locator('[data-run-dialog="program-runs"]').click()
    await page.get_by_role("button", name=label, exact=True).click()
    await (
        page.get_by_role("dialog")
        .locator('form[method="post"]')
        .get_by_role("button", name=label, exact=True)
        .click()
    )


async def submit_once(page, name, *, scope=None):
    button = (scope or page).get_by_role("button", name=name, exact=True)
    url = await button.evaluate("button => button.form.action")
    requests = []
    pending = asyncio.get_running_loop().create_future()

    def record(request):
        if request.url == url:
            requests.append(request.method)

    # Keep the form observable while Chromium waits for the native response.
    await button.evaluate("""button => {
        const target = document.createElement("iframe");
        target.hidden = true;
        target.name = button.form.target = "publication-result";
        document.body.append(target);
    }""")
    page.on("request", record)
    await page.route(url, lambda route: pending.set_result(route), times=1)
    await button.press("Enter")
    route = await asyncio.wait_for(pending, timeout=5)
    try:
        await expect(button).to_be_disabled()
        await expect(button).to_have_accessible_name(name)
        await expect(button).to_have_attribute("aria-busy", "true")
        await expect(
            page.get_by_role("status").filter(has_text="Saving…")
        ).to_have_count(1)
        assert await button.evaluate("""button => {
            let prevented = false;
            window.addEventListener("submit", event => {
                prevented = event.defaultPrevented;
            }, {once: true});
            button.form.requestSubmit();
            return prevented;
        }""")
    finally:
        await route.fulfill(status=204)
        page.remove_listener("request", record)
    assert requests == ["POST"]

    # Reset the intercepted attempt, then commit through the normal page.
    await page.evaluate("""() => {
        document.querySelector("iframe[name=publication-result]").remove();
        window.dispatchEvent(new PageTransitionEvent("pageshow", {persisted: true}));
    }""")
    await expect(button).to_be_enabled()
    await button.evaluate("button => button.form.removeAttribute('target')")
    await button.press("Enter")
