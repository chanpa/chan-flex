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
    listing.revision = 2
    await db_session.commit()
    assert (
        await client.post(url, data={"revision": 1, "reason": "Unsafe"})
    ).status_code == 409
