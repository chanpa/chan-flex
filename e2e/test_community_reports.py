import base64
import json
import pytest
from itsdangerous import TimestampSigner
from playwright.async_api import async_playwright, expect
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from app.db.models import CommunityProgram, Program, User


@pytest.mark.asyncio
async def test_report_submission_confirmation_on_phone_and_desktop(browser_app):
    with Session(create_engine(browser_app["database_url"])) as db:
        author = db.query(User).filter_by(email="playwright@example.test").one()
        reporter = User(
            google_id="report-viewer",
            email="report-viewer@example.test",
            email_verified=True,
            name="Viewer",
        )
        db.add(reporter)
        db.flush()
        reporter_id = reporter.id
        listing = CommunityProgram(
            author_id=author.id,
            display_name="Community Author",
            name="Reported Browser Program",
            description="Public description",
            goals=["strength"],
            experience="beginner",
            weekly_frequency=[3],
            snapshot={"workouts": [{"name": "Workout One", "exercises": []}]},
            revisions=[],
        )
        db.add(listing)
        db.flush()
        copy = Program(
            user_id=reporter.id,
            name="Personal Copy",
            source_community_id=listing.id,
            source_revision=1,
        )
        db.add(copy)
        db.commit()
        listing_id = listing.id
        copy_id = copy.id

    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
            for width in (390, 1280):
                page = await browser.new_page(viewport={"width": width, "height": 844})
                await page.context.add_cookies(
                    [
                        {
                            "name": "session",
                            "value": TimestampSigner("playwright-test-secret")
                            .sign(
                                base64.b64encode(
                                    json.dumps({"user_id": reporter_id}).encode()
                                )
                            )
                            .decode(),
                            "url": browser_app["base_url"],
                        }
                    ]
                )
                response = await page.goto(
                    f"{browser_app['base_url']}/programs/discover/{listing_id}"
                )
                assert response is not None and response.status == 200
                await expect(
                    page.get_by_role("heading", name="Reported Browser Program")
                ).to_be_visible()
                await page.get_by_text("Report inappropriate Program").click()
                reason = page.get_by_label("Reason")
                assert await reason.evaluate(
                    """field => field.clientHeight >= 96 &&
                        field.clientWidth >= field.form.clientWidth * 0.95 &&
                        parseFloat(getComputedStyle(field).borderWidth) > 0 &&
                        document.documentElement.scrollWidth <= window.innerWidth"""
                )
                await reason.fill("Unsafe advice")
                await page.get_by_role("button", name="Submit report").click()
                await expect(page.get_by_role("status")).to_contain_text(
                    "Report submitted"
                )
                # Reporting leaves the published listing available.
                response = await page.goto(
                    f"{browser_app['base_url']}/programs/discover/{listing_id}"
                )
                assert response is not None and response.status == 200
                await expect(
                    page.get_by_role("heading", name="Reported Browser Program")
                ).to_be_visible()
                assert await page.get_by_text("Unsafe advice").count() == 0
                assert await page.get_by_text("Review reports").count() == 0
                assert not listing.withdrawn
                copy_response = await page.goto(
                    f"{browser_app['base_url']}/programs/{copy_id}"
                )
                assert copy_response is not None and copy_response.status == 200
                await expect(
                    page.get_by_role("heading", name="Personal Copy")
                ).to_be_visible()
                await page.close()
        finally:
            await browser.close()
