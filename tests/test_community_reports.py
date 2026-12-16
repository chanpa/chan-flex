import pytest
from sqlalchemy import select
from app.db.models import CommunityProgram, CommunityReport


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
