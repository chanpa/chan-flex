import os
import subprocess
import sys
from html import escape

import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy import select, text
from app.db.base import Base
from app.db.models import CommunityProgram, CommunityReport, User


@pytest.fixture
def db_session(file_db_session):
    return file_db_session


@pytest.fixture
async def listing(db_session):
    db_session.add(
        User(id="author", google_id="report-author", email="author@example.test")
    )
    await db_session.flush()
    listing = CommunityProgram(
        author_id="author",
        display_name="Author",
        name="Shared",
        description="Desc",
        goals=["strength"],
        experience="beginner",
        weekly_frequency=[3],
        duration_weeks=8,
        source_author="Chan Flex",
        source_catalog_listing_id="official-source",
        snapshot={"workouts": []},
        revisions=[],
    )
    db_session.add(listing)
    await db_session.commit()
    return listing


@pytest.mark.parametrize("other", ["reporter", "listing", "revision"])
async def test_failed_report_needs_an_exact_match_to_confirm(
    client, db_session, user, listing, other
):
    listing.revision = 2
    reviewer = User(
        google_id="other-reviewer",
        email="other@example.test",
        email_verified=True,
        name="Other reviewer",
    )
    db_session.add(reviewer)
    await db_session.flush()
    previous = CommunityReport(
        reporter_id=reviewer.id if other == "reporter" else user.id,
        listing_id="another-listing" if other == "listing" else listing.id,
        revision=1 if other == "revision" else 2,
        reason="Unsafe",
        snapshot={"name": "Earlier report"},
    )
    db_session.add(previous)
    await db_session.commit()
    previous_id = previous.id
    url = f"/discover/programs/{listing.id}"
    # Force a real uniqueness violation unrelated to the report key.
    await db_session.execute(
        text("CREATE UNIQUE INDEX unique_reason ON community_reports(reason)")
    )
    await db_session.commit()

    failed = await client.post(
        f"{url}/report", data={"revision": 2, "reason": "Unsafe"}, follow_redirects=True
    )
    assert "Report submitted" not in failed.text
    assert failed.status_code == 503
    assert "Please try again" in failed.text
    assert (await db_session.scalars(select(CommunityReport.id))).all() == [previous_id]
    assert "Report submitted" not in (await client.get(f"{url}?reported=true")).text

    await db_session.execute(text("DROP INDEX unique_reason"))
    await db_session.commit()
    retry = await client.post(
        f"{url}/report", data={"revision": 2, "reason": "Unsafe"}, follow_redirects=True
    )
    assert "Report submitted" in retry.text
    assert len((await db_session.scalars(select(CommunityReport.id))).all()) == 2


async def test_report_can_be_retried_after_write_lock(client, db_session, listing):
    url = f"/discover/programs/{listing.id}/report"
    data = {"revision": 1, "reason": "Unsafe"}
    await db_session.execute(text("PRAGMA busy_timeout = 0"))
    async with db_session.bind.connect() as writer:
        await writer.exec_driver_sql("BEGIN IMMEDIATE")
        failed = await client.post(url, data=data, follow_redirects=True)
        assert failed.status_code == 503
        assert "Please try again" in failed.text
        assert "Report submitted" not in failed.text
        assert await db_session.scalar(select(CommunityReport.id)) is None

    retry = await client.post(url, data=data, follow_redirects=True)
    assert "Report submitted" in retry.text
    assert (await db_session.scalars(select(CommunityReport.reason))).all() == [
        "Unsafe"
    ]


@pytest.mark.asyncio
async def test_community_report_submission_retry_and_stale(client, db_session, listing):
    url = f"/discover/programs/{listing.id}/report"
    assert (
        await client.post(url, data={"revision": 1, "reason": " "})
    ).status_code == 400
    assert (
        await client.post(url, data={"revision": 1, "reason": "Unsafe"})
    ).status_code == 303
    assert (
        await client.post(url, data={"revision": 1, "reason": "Different concern"})
    ).status_code == 303
    rows = list((await db_session.scalars(select(CommunityReport))).all())
    assert len(rows) == 1
    assert rows[0].reason == "Unsafe"
    assert rows[0].submitted_at
    assert rows[0].snapshot["name"] == "Shared"
    assert rows[0].snapshot["goals"] == ["strength"]
    assert rows[0].snapshot["experience"] == "beginner"
    assert rows[0].snapshot["weekly_frequency"] == [3]
    assert rows[0].snapshot["duration_weeks"] == 8
    assert rows[0].snapshot["source_author"] == "Chan Flex"
    listing.name = "Updated"
    listing.goals = ["endurance"]
    listing.display_name = "New Author Name"
    listing.duration_weeks = 12
    listing.revision = 2
    await db_session.commit()
    stale = await client.post(url, data={"revision": 1, "reason": "Unsafe"})
    assert stale.status_code == 409
    assert "/discover/programs" in stale.text
    assert listing.id in stale.text
    assert rows[0].snapshot["name"] == "Shared"
    assert rows[0].snapshot["display_name"] == "Author"
    assert rows[0].snapshot["goals"] == ["strength"]
    assert rows[0].snapshot["duration_weeks"] == 8
    later = await client.post(url, data={"revision": 2, "reason": "New concern"})
    assert later.status_code == 303
    reports = await db_session.scalars(
        select(CommunityReport).order_by(CommunityReport.revision)
    )
    assert [(r.revision, r.reason, r.snapshot["name"]) for r in reports] == [
        (1, "Unsafe", "Shared"),
        (2, "New concern", "Updated"),
    ]


async def test_concurrent_reports_keep_first_reason_and_snapshot(
    race_posts, db_session, listing
):
    preview = f"/discover/programs/{listing.id}"
    responses = await race_posts(
        f"{preview}/report",
        f"{preview}/report",
        first_data={"revision": 1, "reason": "Unsafe"},
        second_data={"revision": 1, "reason": "Different concern"},
    )
    for response in responses:
        assert response.status_code == 303
        assert response.headers["location"] == f"{preview}?reported=true"
    report = (await db_session.scalars(select(CommunityReport))).one()
    assert report.reason == "Unsafe"
    assert report.snapshot["name"] == "Shared"
    assert report.revision == 1


async def test_author_cannot_report_own_listing(client, db_session, listing, user):
    listing.author_id = user.id
    await db_session.commit()
    response = await client.post(
        f"/discover/programs/{listing.id}/report",
        data={"revision": 1, "reason": "Unsafe"},
    )
    assert response.status_code == 403
    assert await db_session.scalar(select(CommunityReport.id)) is None


@pytest.mark.asyncio
async def test_withdrawn_report_submission_returns_discover_link(
    client, db_session, listing
):
    listing.withdrawn = True
    await db_session.commit()
    response = await client.post(
        f"/discover/programs/{listing.id}/report",
        data={"revision": 1, "reason": "Unsafe"},
    )
    assert response.status_code == 409
    assert 'href="/discover/programs"' in response.text.split("<main", 1)[1]
    assert "styles.css" in response.text
    assert "Return to Discover" in response.text
    assert await db_session.scalar(select(CommunityReport.id)) is None


@pytest.mark.asyncio
async def test_signed_out_report_submission_is_rejected_without_creating_report(
    anonymous_client, db_session, listing
):
    response = await anonymous_client.post(
        f"/discover/programs/{listing.id}/report",
        data={"revision": 1, "reason": "Unsafe"},
    )
    assert response.status_code == 403
    assert await db_session.scalar(select(CommunityReport.id)) is None


@pytest.mark.asyncio
async def test_reports_have_no_author_or_ordinary_account_read_routes(
    client, db_session, user, login_as
):
    second = User(
        google_id="second-user",
        email="second@example.test",
        email_verified=True,
        name="Second",
    )
    author = User(
        google_id="author-user",
        email="author@example.test",
        email_verified=True,
        name="Author",
    )
    db_session.add_all([second, author])
    await db_session.commit()
    listing = CommunityProgram(
        author_id=author.id,
        display_name="Author",
        name="Shared",
        description="Desc",
        goals=["strength"],
        experience="beginner",
        weekly_frequency=[3],
        snapshot={"workouts": []},
        revisions=[],
    )
    db_session.add(listing)
    await db_session.commit()
    submitted = await client.post(
        f"/discover/programs/{listing.id}/report",
        data={"revision": 1, "reason": "Unsafe"},
    )
    assert submitted.status_code == 303
    report_id = await db_session.scalar(select(CommunityReport.id))
    for ordinary_user in (author, second):
        client.cookies.clear()
        login_as(client, ordinary_user.id)
        preview = await client.get(f"/discover/programs/{listing.id}?reported=true")
        assert preview.status_code == 200
        assert "Report submitted" not in preview.text
        assert "Unsafe" not in preview.text
        assert user.email not in preview.text
        assert user.name not in preview.text
        assert user.id not in preview.text
        for path in ("/programs/reports", f"/programs/reports/{report_id}"):
            assert (await client.get(path)).status_code == 404
            assert (await client.get(path + ".json")).status_code == 404


@pytest.mark.asyncio
async def test_operator_cli_reads_frozen_report_from_disposable_database(tmp_path):
    database = tmp_path / "operator-review.db"
    engine = create_async_engine(f"sqlite+aiosqlite:///{database}")
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    sessions = async_sessionmaker(engine, expire_on_commit=False)
    async with sessions() as session:
        reporter = User(
            google_id="reporter",
            email="reporter@example.test",
            email_verified=True,
            name="Reporter",
        )
        session.add(reporter)
        await session.flush()
        session.add(
            CommunityReport(
                reporter_id=reporter.id,
                listing_id="listing-1",
                revision=2,
                reason="Unsafe",
                snapshot={
                    "name": "Frozen name",
                    "display_name": "Frozen author",
                    "goals": ["strength"],
                    "experience": "beginner",
                    "weekly_frequency": [3, 3],
                    "duration_weeks": 8,
                    "source_author": "Chan Flex",
                    "source_name": "Official base",
                    "snapshot": {"workouts": [{"name": "Frozen workout"}]},
                },
            )
        )
        await session.commit()
    await engine.dispose()
    environment = {
        **os.environ,
        "DATABASE_URL": f"sqlite+aiosqlite:///{database}",
        "PYTHONPATH": os.getcwd(),
    }
    result = subprocess.run(
        [sys.executable, "scripts/review_community_reports.py"],
        env=environment,
        capture_output=True,
        text=True,
        check=True,
    )
    import json

    report = json.loads(result.stdout)
    assert report["revision"] == 2
    assert report["reason"] == "Unsafe"
    assert report["reporter_email"] == "reporter@example.test"
    assert report["snapshot"]["name"] == "Frozen name"
    assert report["snapshot"]["goals"] == ["strength"]
    assert report["snapshot"]["source_author"] == "Chan Flex"
    assert report["snapshot"]["snapshot"]["workouts"][0]["name"] == "Frozen workout"


@pytest.mark.parametrize(
    ("origin", "return_path"),
    [
        (
            "?search=Shared&frequency=3",
            "/discover/programs?search=Shared&amp;frequency=3",
        ),
        ("?from_saved=true", "/programs/saved"),
    ],
)
async def test_report_returns_to_original_collection(
    client, listing, origin, return_path
):
    preview = f"/discover/programs/{listing.id}"
    action = f"{preview}/report{origin}"
    page = await client.get(preview + origin)
    assert f'action="{escape(action)}"' in page.text

    result = await client.post(
        action, data={"revision": 1, "reason": "Unsafe"}, follow_redirects=True
    )
    assert "Report submitted" in result.text
    breadcrumb = result.text.split('aria-label="Breadcrumb"')[1].split("</nav>")[0]
    assert f'href="{return_path}"' in breadcrumb
