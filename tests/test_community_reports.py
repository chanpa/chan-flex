import pytest
import os
import subprocess
import sys
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy import select
from app.db.base import Base
from app.db.models import CommunityProgram, CommunityReport, User


@pytest.mark.asyncio
async def test_community_report_submission_retry_and_stale(client, db_session, user):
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
    url = f"/programs/discover/{listing.id}/report"
    assert (
        await client.post(url, data={"revision": 1, "reason": " "})
    ).status_code == 400
    assert (
        await client.post(url, data={"revision": 1, "reason": "Unsafe"})
    ).status_code == 303
    assert (
        await client.post(url, data={"revision": 1, "reason": "Unsafe"})
    ).status_code == 303
    rows = list((await db_session.scalars(select(CommunityReport))).all())
    assert (
        len(rows) == 1 and rows[0].snapshot["name"] == "Shared" and rows[0].submitted_at
    )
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
    assert "/programs/discover" in stale.text
    assert listing.id in stale.text
    assert rows[0].snapshot["name"] == "Shared"
    assert rows[0].snapshot["display_name"] == "Author"
    assert rows[0].snapshot["goals"] == ["strength"]
    assert rows[0].snapshot["duration_weeks"] == 8


@pytest.mark.asyncio
async def test_withdrawn_report_submission_returns_discover_link(client, db_session):
    listing = CommunityProgram(
        author_id="author",
        display_name="Author",
        name="Shared",
        description="Desc",
        goals=["strength"],
        experience="beginner",
        weekly_frequency=[3, 3],
        snapshot={"workouts": []},
        revisions=[],
        withdrawn=True,
    )
    db_session.add(listing)
    await db_session.commit()
    response = await client.post(
        f"/programs/discover/{listing.id}/report",
        data={"revision": 1, "reason": "Unsafe"},
    )
    assert response.status_code == 409
    assert "/programs/discover" in response.text


@pytest.mark.asyncio
async def test_signed_out_report_submission_is_rejected_without_creating_report(
    anonymous_client, db_session
):
    listing = CommunityProgram(
        author_id="author",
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
    response = await anonymous_client.post(
        f"/programs/discover/{listing.id}/report",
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
        f"/programs/discover/{listing.id}/report",
        data={"revision": 1, "reason": "Unsafe"},
    )
    assert submitted.status_code == 303
    report_id = await db_session.scalar(select(CommunityReport.id))
    for ordinary_user in (author, second):
        login_as(client, ordinary_user.id)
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
