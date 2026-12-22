from datetime import date, timedelta

import pytest
from browser_helpers import confirm_finish
from playwright.async_api import expect

pytestmark = pytest.mark.asyncio(loop_scope="session")


@pytest.mark.parametrize(
    "browser_app,width", [("fresh", 390), ("upgrade", 1280)], indirect=["browser_app"]
)
async def test_tendon_health(browser, browser_app, width):
    base = browser_app["base_url"]
    today = date.fromisoformat(browser_app["current_session_local_date"])
    page = await browser.new_page(viewport={"width": width, "height": 844})
    page.set_default_timeout(4000)
    page.on("dialog", lambda dialog: dialog.accept())
    await page.context.add_cookies(
        [dict(name="session", value=browser_app["session_cookie"], url=base)]
    )
    await page.request.post(
        f"{base}/sessions/{browser_app['active_session_id']}/finish"
    )
    await page.request.post(
        f"{base}/programs/{browser_app['program_id']}/rest",
        form={"rest_days": "2"},
    )
    await page.goto(base)
    lifting = page.get_by_role(
        "button", name="Start next workout: Browser Test Workout"
    )
    await expect(lifting).to_be_visible()
    await lifting.click()
    await confirm_finish(page)
    await expect(page.locator("#finish-form")).to_have_count(0)
    await page.goto(base)
    rest = page.get_by_text("Suggested return")
    expected_return = (today + timedelta(days=3)).isoformat()
    await expect(rest.locator("time")).to_have_attribute("datetime", expected_return)
    await page.goto(base + "/discover/programs/tendon-health")
    await page.get_by_label("Private setup").select_option("bodyweight")
    await expect(page.get_by_role("checkbox", checked=True)).to_have_count(0)
    await page.get_by_label("Knee", exact=True).check()
    await page.get_by_label("Upper Body", exact=True).check()
    await page.get_by_label("Upper Body interval").fill("5")
    later = str(today + timedelta(days=7))
    await page.get_by_label("Upper Body first due").fill(later)
    assert await page.evaluate(
        "document.documentElement.scrollWidth <= window.innerWidth"
    )
    await page.get_by_role("button", name="Follow Program", exact=True).click()
    covers = page.locator(".placement-cover")
    await expect(covers).to_have_count(6)
    images = await covers.evaluate_all(
        "nodes => nodes.map(node => getComputedStyle(node).backgroundImage)"
    )
    for cover, image in zip((2, 3, 1, 4, 0, 5), images, strict=True):
        assert f"/static/cover-{cover}.webp" in image
    await page.get_by_role(
        "link", name="Reminder for Upper Body Tendon Conditioning"
    ).click()
    await expect(page.get_by_text("My schedule", exact=True)).to_be_visible()
    interval = page.get_by_label("Interval size")
    await expect(interval).to_have_value("5")
    await expect(page.get_by_label("First due date")).to_have_value(later)
    await interval.fill("4")
    await page.get_by_role("button", name="Save schedule").click()
    await expect(interval).to_have_value("4")
    await page.goto(base)
    tendon = page.get_by_role("article", name="Tendon Health")
    await expect(tendon.get_by_text("Supplementary only")).to_be_visible()
    await expect(tendon.get_by_text("Next Workout")).to_have_count(0)
    await expect(tendon.get_by_text("On demand", exact=True)).to_be_visible()
    await page.get_by_role(
        "button", name="Start Knee Tendon Conditioning in Tendon Health"
    ).click()
    card = page.locator("[data-exercise-card]").filter(has_text="Wall Sit")
    await card.locator("[name=duration_seconds]").first.fill("31")
    await page.locator("#log-effort").click()
    await page.get_by_role("button", name="Go to set 1, completed").click()
    await expect(card.get_by_text("Saved.")).to_be_visible()
    await confirm_finish(page)
    await expect(page.locator("#finish-form")).to_have_count(0)
    await page.goto(base)
    await expect(lifting).to_be_in_viewport()
    assert (await lifting.bounding_box())["y"] < (await tendon.bounding_box())["y"]
    await expect(rest.locator("time")).to_have_attribute("datetime", expected_return)
    await page.get_by_text("Upcoming (2)").click()
    await expect(page.get_by_text(f"Due {today + timedelta(days=3)}")).to_be_visible()
    await expect(page.get_by_text(f"Due {later}")).to_be_visible()
