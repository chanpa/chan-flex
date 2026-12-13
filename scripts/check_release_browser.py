"""Read the cutover records through Chromium on the isolated installation."""

from base64 import b64encode
from urllib.parse import parse_qs, urlparse

import httpx
from itsdangerous import TimestampSigner
from playwright.sync_api import expect, sync_playwright

host = "flex.chanpalizer.com"
origin = f"http://{host}:8001"
with httpx.Client(
    base_url="http://127.0.0.1:8001", headers={"Host": host}, trust_env=False
) as client:
    client.get("/healthz").raise_for_status()
    login = urlparse(client.get("/auth/login").headers["location"])
    assert login.hostname == "accounts.google.com"
    assert parse_qs(login.query)["redirect_uri"] == [
        f"https://{host}/auth/callback/google"
    ]

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(
        args=[
            "--no-proxy-server",
            f"--host-resolver-rules=MAP {host} 127.0.0.1, MAP * ~NOTFOUND",
        ]
    )
    page = browser.new_page()
    cookie = TimestampSigner("smoke-test-only").sign(b64encode(b'{"user_id":"person"}'))
    page.context.add_cookies(
        [{"name": "session", "value": cookie.decode(), "url": origin}]
    )
    with page.expect_response(f"{origin}/static/styles.css*") as css:
        assert page.goto(origin).ok
    assert css.value.ok and "tailwindcss" in css.value.text()
    expect(page.get_by_role("heading", name="Playwright")).to_be_visible()
    expect(page.locator("main > div.grid-cols-3")).to_have_css("display", "grid")
    page.get_by_role("link", name="Sessions", exact=True).click()
    expect(page.get_by_text("2 recorded sessions")).to_be_visible()
    active = page.locator('a[href="/sessions/active"]')
    expect(active).to_contain_text("In Progress")
    active.click()
    expect(page).to_have_url(f"{origin}/sessions/active")
    expect(page.locator('input[name="weight_kg"]').first).to_have_value("42.5")
    expect(page.locator('input[name="reps_completed"]').first).to_have_value("7")
    page.goto(f"{origin}/sessions")
    finished = page.locator('a[href="/sessions/finished"]')
    expect(finished).to_contain_text("Done")
    finished.click()
    expect(page.get_by_role("heading", name="Test day")).to_be_visible()
    expect(page.get_by_text("50.0 kg × 8")).to_be_visible()
    expect(page.get_by_text("8 reps", exact=True)).to_be_visible()
    expect(page.get_by_text("400", exact=True)).to_be_visible()
    expect(page.get_by_text("Total kg lifted")).to_be_visible()
    browser.close()
