import json
from html import unescape
from re import findall, sub

import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import joinedload

from app.db.models import (
    CommunityProgram,
    OfficialProgram,
    Program,
    User,
    Workout,
    WorkoutExercise,
)
from app.dependencies import get_db
from tests.html_helpers import compact_html, exercise_text, publication_changes


def preview_digest(html):
    return compact_html(html).split('name="preview_digest" value="')[1].split('"')[0]


def publication_data_with_preview_digest(html):
    return {
        "display_name": "Coach Jo",
        "goal": ["strength", "muscle-growth"],
        "experience": "intermediate",
        "weekly_frequency": "3",
        "preview_digest": preview_digest(html),
    }


@pytest.fixture
def db_session(file_db_session):
    return file_db_session


@pytest.fixture
async def published_program(app, client, db_session, workout_with_exercise):
    async def request_db():
        async with AsyncSession(db_session.bind, expire_on_commit=False) as session:
            yield session

    app.dependency_overrides[get_db] = request_db
    program = workout_with_exercise["program"]
    url = f"/programs/{program.id}/publish"
    form = publication_data_with_preview_digest((await client.get(url)).text)
    assert (await client.post(url, data=form)).status_code == 303
    listing = await db_session.scalar(select(CommunityProgram))
    return url, listing.id, listing.snapshot


async def reload_publication(db_session):
    engine = create_async_engine(db_session.bind.url)
    try:
        async with AsyncSession(engine) as reader:
            return (await reader.scalars(select(CommunityProgram))).one()
    finally:
        await engine.dispose()


async def test_publication_changes_rollback_and_retry(
    client,
    db_session,
    workout_with_exercise,
    request_database,
    fail_commit,
    lose_redirect,
):
    program = workout_with_exercise["program"]
    url = f"/programs/{program.id}/publish"
    initial = publication_data_with_preview_digest((await client.get(url)).text)
    with fail_commit():
        await client.post(url, data=initial)
    async with request_database() as reader:
        assert await reader.scalar(select(CommunityProgram)) is None
    assert (await client.post(url, data=initial)).status_code == 303
    original = await reload_publication(db_session)

    program.name = "Revised plan"
    await db_session.commit()
    update = publication_data_with_preview_digest((await client.get(url)).text)
    with fail_commit():
        await client.post(url, data=update)
    unchanged = await reload_publication(db_session)
    assert unchanged.snapshot == original.snapshot
    assert unchanged.revision == 1 and unchanged.revisions == []
    await lose_redirect(client, "POST", url, data=update)
    assert (await client.post(url, data=update)).status_code == 409
    revised = await reload_publication(db_session)
    assert revised.revision == 2 and revised.snapshot["name"] == "Revised plan"
    [prior] = revised.revisions
    assert prior["snapshot"] == original.snapshot

    withdraw = f"/programs/published/{original.id}/withdraw"
    with fail_commit():
        await client.post(withdraw, data={"revision": "2"})
    assert not (await reload_publication(db_session)).withdrawn
    await lose_redirect(client, "POST", withdraw, data={"revision": "2"})
    assert (await reload_publication(db_session)).withdrawn
    republish = publication_data_with_preview_digest((await client.get(url)).text)
    with fail_commit():
        await client.post(url, data=republish)
    withdrawn = await reload_publication(db_session)
    assert withdrawn.withdrawn and withdrawn.revision == 2
    assert withdrawn.revisions == revised.revisions
    assert (await client.post(url, data=republish)).status_code == 303
    live = await reload_publication(db_session)
    assert live.id == original.id and not live.withdrawn and live.revision == 3
    assert [row["revision"] for row in live.revisions] == [1, 2]


@pytest.mark.parametrize("first,second", [(2, 5), (5, 2)])
async def test_concurrent_metadata_updates_keep_reviewed_revision(
    client, db_session, published_program, race_posts, first, second
):
    url, listing_id, snapshot = published_program

    async def preview(frequency):
        data = publication_data_with_preview_digest((await client.get(url)).text)
        data.update(display_name=f"Coach {frequency}", weekly_frequency=str(frequency))
        return data

    winner, other = await preview(first), await preview(second)
    accepted, stale = await race_posts(url, url, first_data=winner, second_data=other)
    assert accepted.status_code == 303
    assert stale.status_code == 409
    assert "Review a fresh preview" in stale.text
    published = compact_html((await client.get("/programs/published")).text)
    assert f"By Coach {first} · Revision 2" in published
    assert f"Coach {second}" not in published
    listing = await reload_publication(db_session)
    assert listing.id == listing_id
    assert not listing.withdrawn
    assert listing.revision == 2
    assert listing.snapshot == snapshot
    assert listing.weekly_frequency == [first, first]
    [original] = listing.revisions
    assert original["revision"] == 1
    assert original["snapshot"] == snapshot
    assert original["weekly_frequency"] == [3, 3]

    assert (await client.post(url, data=other)).status_code == 409
    assert (await client.post(url, data=await preview(second))).status_code == 303
    listing = await reload_publication(db_session)
    assert listing.id == listing_id
    assert listing.revision == 3
    assert listing.weekly_frequency == [second, second]
    assert [row["revision"] for row in listing.revisions] == [1, 2]
    assert listing.revisions[1]["snapshot"] == snapshot
    assert listing.revisions[1]["display_name"] == f"Coach {first}"
    assert listing.revisions[1]["weekly_frequency"] == [first, first]


@pytest.mark.parametrize("withdraw_first", [False, True])
async def test_update_and_withdraw_require_current_review(
    client,
    anonymous_client,
    login_as,
    db_session,
    published_program,
    workout_with_exercise,
    race_posts,
    withdraw_first,
):
    url, listing_id, snapshot = published_program
    withdraw = f"/programs/published/{listing_id}/withdraw"
    public = f"/discover/programs/{listing_id}"
    viewer = User(google_id="viewer", email="viewer@example.test")
    db_session.add(viewer)
    await db_session.commit()
    login_as(anonymous_client, viewer.id)
    assert (await anonymous_client.post(f"{public}/save")).status_code == 303
    saved = await anonymous_client.get("/programs/saved")
    [bookmark] = findall(r'href="(/discover/programs/[^"]+)"', saved.text)
    copy = (await anonymous_client.post(f"{public}/follow")).headers["location"]

    workout_with_exercise["program"].name = "New plan"
    await db_session.commit()
    update = publication_data_with_preview_digest((await client.get(url)).text)

    async def review_withdrawal():
        published = compact_html((await client.get("/programs/published")).text)
        [revision] = findall(r'name="revision" value="(\d+)"', published)
        return {"revision": revision}

    withdrawal = await review_withdrawal()
    if withdraw_first:
        accepted, stale = await race_posts(
            withdraw, url, first_data=withdrawal, second_data=update
        )
    else:
        accepted, stale = await race_posts(
            url, withdraw, first_data=update, second_data=withdrawal
        )
    assert accepted.status_code == 303
    assert stale.status_code == 409
    recovery = url if withdraw_first else "/programs/published"
    assert f'href="{recovery}"' in stale.text
    assert "Go Back" not in stale.text
    card = compact_html((await client.get("/programs/published")).text)
    listing = await reload_publication(db_session)
    assert listing.id == listing_id
    assert listing.withdrawn is withdraw_first
    if withdraw_first:
        assert "Withdrawn" in card and "Revision 1" in card
        assert listing.revision == 1
        assert listing.revisions == []
        assert listing.snapshot == snapshot
    else:
        assert "Withdrawn" not in card and "Revision 2" in card
        assert listing.revision == 2
        assert listing.snapshot["name"] == "New plan"
        [original] = listing.revisions
        assert original["revision"] == 1
        assert original["snapshot"] == snapshot

    if not withdraw_first:
        assert "New plan" in (await anonymous_client.get(bookmark)).text
        assert (
            await client.post(withdraw, data=await review_withdrawal())
        ).status_code == 303
    assert (await client.post(url, data=update)).status_code == 409
    assert public not in (await anonymous_client.get("/discover/programs")).text
    assert (await anonymous_client.get(bookmark)).status_code == 404
    assert (await anonymous_client.post(f"{public}/follow")).status_code == 404
    unavailable = await anonymous_client.get("/programs/saved")
    assert "Unavailable" in unavailable.text
    assert bookmark not in unavailable.text
    assert f'action="{public}/unsave"' in unavailable.text
    managed = compact_html((await client.get("/programs/published")).text)
    assert "Withdrawn" in managed and "Review and republish" in managed
    assert f'href="{url}"' in managed and public not in managed
    assert "1 save · 1 current follower" in managed
    assert snapshot["workouts"][0]["name"] not in unavailable.text
    assert snapshot["name"] in (await anonymous_client.get(copy)).text

    review = await client.get(url)
    assert "Republish Program" in review.text
    assert "Republishing returns this Program to Discover." in compact_html(review.text)
    assert "Confirm update" not in review.text
    fresh = publication_data_with_preview_digest(review.text)
    assert (await anonymous_client.post(url, data=fresh)).status_code == 404
    invalid = await client.post(url, data={**fresh, "weekly_frequency": "8"})
    assert invalid.status_code == 422
    assert "Republish Program" in invalid.text
    assert "Republishing returns this Program to Discover." in compact_html(
        invalid.text
    )
    assert preview_digest(invalid.text) == fresh["preview_digest"]
    corrected = publication_data_with_preview_digest(invalid.text)
    assert (await client.post(url, data=corrected)).status_code == 303
    assert (
        await anonymous_client.post(withdraw, data=await review_withdrawal())
    ).status_code == 404
    assert public in (await anonymous_client.get("/discover/programs")).text
    saved = await anonymous_client.get("/programs/saved")
    assert bookmark in saved.text
    assert "Unavailable" not in saved.text
    republished = await anonymous_client.get(bookmark)
    assert republished.status_code == 200
    assert "New plan" in republished.text
    assert f'href="{copy}"' in republished.text
    author_program = url.removesuffix("/publish")
    author_preview = (await client.get(public)).text
    assert f'href="{author_program}"' in author_preview and copy not in author_preview
    assert "Report inappropriate Program" not in author_preview
    assert "Report inappropriate Program" in republished.text
    assert f'action="{public}/follow"' not in author_preview
    assert (await client.post(f"{public}/follow")).headers["location"] == author_program
    assert (await anonymous_client.post(f"{public}/follow")).headers["location"] == copy
    assert snapshot["name"] in (await anonymous_client.get(copy)).text
    listing = await reload_publication(db_session)
    assert listing.id == listing_id
    assert not listing.withdrawn
    assert listing.revision == (2 if withdraw_first else 3)
    expected = [1] if withdraw_first else [1, 2]
    assert [row["revision"] for row in listing.revisions] == expected
    assert listing.revisions[0]["snapshot"] == snapshot


@pytest.mark.parametrize(
    ("origin", "author"), [("community", "Coach Lee"), ("official", "Chan Flex")]
)
async def test_publish_followed_variation(
    client, anonymous_client, db_session, user, login_as, origin, author
):
    plan = {
        "name": "Foundation",
        "description": "",
        "duration_weeks": None,
        "progression": "Build gradually",
        "workouts": [{"name": "Day A", "notes": "Warm up first", "exercises": []}],
    }
    if origin == "official":
        source = OfficialProgram(id="foundation", **plan)
    else:
        source = CommunityProgram(
            author_id=user.id,
            display_name="Coach Lee",
            name=plan["name"],
            description="",
            goals=["strength"],
            experience="beginner",
            weekly_frequency=[2, 2],
            snapshot=plan,
        )
    follower = User(google_id="follower", email="follower@example.test")
    db_session.add_all([source, follower])
    await db_session.commit()
    login_as(client, follower.id)
    follow = await client.post(f"/discover/programs/{source.id}/follow")
    copy_url = follow.headers["location"]
    copy = await db_session.get(Program, copy_url.rsplit("/", 1)[1])
    copy.name = "My variation"
    await db_session.commit()

    detail = await client.get(copy_url)
    assert detail.status_code == 200
    links = findall(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>', compact_html(detail.text))
    [url] = [href for href, content in links if exercise_text(content) == "Publish"]
    assert url == f"{copy_url}/publish"
    preview = await client.get(url)
    assert preview.status_code == 200
    result = await client.post(
        url, data=publication_data_with_preview_digest(preview.text)
    )
    assert result.status_code == 303
    credit = f"Variation based on Foundation by {author}"
    assert credit in compact_html(preview.text)
    listing = await db_session.scalar(
        select(CommunityProgram).where(CommunityProgram.author_id == follower.id)
    )
    assert listing.revision == 1
    assert listing.source_catalog_listing_id == source.id
    assert listing.source_author == author
    assert listing.snapshot["source_name"] == "Foundation"
    public = await client.get(f"/discover/programs/{listing.id}")
    assert credit in compact_html(public.text)
    assert "Warm up first" in public.text

    update = await client.get(url)
    assert "Warm up first" in update.text
    copy.workouts[0].notes = "Stretch afterwards"
    await db_session.commit()
    stale = await client.post(
        url, data=publication_data_with_preview_digest(update.text)
    )
    assert stale.status_code == 409
    await db_session.refresh(listing)
    assert listing.revision == 1
    assert listing.revisions == []
    assert listing.snapshot["workouts"][0]["notes"] == "Warm up first"

    fresh = await client.get(url)
    form = {
        **publication_data_with_preview_digest(fresh.text),
        "display_name": "Coach Taylor",
    }
    invalid = await client.post(url, data={**form, "weekly_frequency": "8"})
    assert invalid.status_code == 422
    redisplayed = compact_html(invalid.text)
    assert "Choose 1 to 7 sessions per week" in redisplayed
    assert credit in redisplayed
    assert "Stretch afterwards" in redisplayed
    assert 'name="display_name" value="Coach Taylor"' in redisplayed
    assert 'value="intermediate" selected' in redisplayed
    assert 'value="strength" checked' in redisplayed
    assert 'value="muscle-growth" checked' in redisplayed
    redisplayed_digest = preview_digest(redisplayed)
    assert redisplayed_digest == form["preview_digest"]
    corrected = await client.post(
        url, data={**form, "preview_digest": redisplayed_digest}
    )
    assert corrected.status_code == 303
    await db_session.refresh(listing)
    assert listing.revision == 2
    assert listing.display_name == "Coach Taylor"
    assert listing.snapshot["workouts"][0]["notes"] == "Stretch afterwards"
    assert listing.source_author == author

    copy.workouts[0].notes = "Personal reminder"
    await db_session.commit()
    login_as(anonymous_client, user.id)
    public = await anonymous_client.get(f"/discover/programs/{listing.id}")
    assert public.status_code == 200
    assert credit in compact_html(public.text)
    assert "Coach Taylor" in public.text
    assert "Stretch afterwards" in public.text
    assert "Personal reminder" not in public.text


async def test_publication_metadata_errors_require_a_current_preview(
    client, published_program
):
    url, listing_id, _ = published_program
    preview = await client.get(url)
    valid = publication_data_with_preview_digest(preview.text)
    invalid = {
        "display_name": " ",
        "goal": ["unknown"],
        "experience": "unknown",
        "weekly_frequency": "many",
        "preview_digest": valid["preview_digest"],
    }
    rejected = await client.post(url, data=invalid)
    assert rejected.status_code == 422
    assert "Choose a public author name" in rejected.text
    assert "Choose at least one training goal" in rejected.text
    assert "Choose an experience level" in rejected.text
    assert "Choose 1 to 7 sessions per week" in rejected.text
    assert preview_digest(rejected.text) == valid["preview_digest"]

    assert (await client.post(url, data=valid)).status_code == 303
    stale = await client.post(url, data=invalid)
    assert stale.status_code == 409
    assert "Review a fresh preview" in stale.text
    public = await client.get(f"/discover/programs/{listing_id}")
    assert "Revision 2" in public.text


async def test_publication_excludes_personal_selections_and_training(
    client, anonymous_client, db_session, workout_with_exercise, login_as
):
    workout = workout_with_exercise["workout"]
    option = WorkoutExercise(
        workout_id=workout.id,
        exercise_id=workout_with_exercise["exercise"].id,
        position=1,
        option_index=1,
        sets=1,
        reps=12,
        notes="Slow tempo",
    )
    db_session.add(option)
    await db_session.commit()
    program = f"/programs/{workout.program_id}"
    url = f"{program}/publish"
    preview = await client.get(url)
    assert "Slow tempo" in preview.text
    form = publication_data_with_preview_digest(preview.text)
    assert (await client.post(url, data=form)).status_code == 303
    listing = await db_session.scalar(select(CommunityProgram))
    before_training = listing.snapshot
    viewer = User(google_id="viewer", email="viewer@example.test")
    db_session.add(viewer)
    await db_session.commit()
    login_as(anonymous_client, viewer.id)
    public_url = f"/discover/programs/{listing.id}"
    assert (await anonymous_client.post(f"{public_url}/save")).status_code == 303
    form = publication_data_with_preview_digest((await client.get(url)).text)

    start = await client.post(f"{program}/workouts/{workout.id}/start")
    session = start.headers["location"]
    chosen = await client.post(f"{session}/choose", data={"option_id": option.id})
    assert chosen.status_code == 303
    active = await client.get(session)
    [set_url] = findall(r'data-set-url="([^"]+)"', active.text)
    logged = await client.post(
        f"{set_url}/log",
        data={"weight_kg": "42", "reps_completed": "9", "notes": "Private set note"},
    )
    assert logged.status_code == 200
    rating = f"{session}/discomfort/{option.id}"
    assert (await anonymous_client.post(rating, data=dict(rating=3))).status_code == 404
    assert (await client.post(rating, data=dict(rating=7))).status_code == 200
    assert (await client.post(f"{session}/finish")).status_code == 303
    assert "Discomfort 7/10" in " ".join((await client.get(session)).text.split())
    assert (await anonymous_client.get(session)).status_code == 404
    progress = f"/progress/exercises?exercise_id={option.exercise_id}"
    assert "Discomfort 7/10" in " ".join((await client.get(progress)).text.split())
    assert "Discomfort 7/10" not in " ".join(
        (await anonymous_client.get(progress)).text.split()
    )

    assert (
        await client.post(f"{program}/setup", data={"setup": "dumbbell"})
    ).status_code == 303
    update = await client.get(url)
    assert "Private set note" not in update.text
    assert "discomfort" not in update.text.lower()
    assert "discomfort" not in (await anonymous_client.get(public_url)).text.lower()
    assert "Slow tempo" in update.text
    assert preview_digest(update.text) == form["preview_digest"]
    assert (await client.post(url, data=form)).status_code == 303
    await db_session.refresh(listing)
    assert listing.revision == 2
    assert listing.snapshot == before_training

    withdraw = f"/programs/published/{listing.id}/withdraw"
    assert (await client.post(withdraw, data={"revision": "2"})).status_code == 303
    assert "Unavailable" in (await anonymous_client.get("/programs/saved")).text
    republish = publication_data_with_preview_digest((await client.get(url)).text)
    assert (await client.post(url, data=republish)).status_code == 303

    saved = await anonymous_client.get("/programs/saved")
    assert f'href="{public_url}?from_saved=true"' in saved.text
    public = await anonymous_client.get(public_url)
    assert public.status_code == 200
    assert "Revision 3" in public.text
    assert "Coach Jo" in public.text
    assert "Slow tempo" in public.text
    assert "Private set note" not in public.text
    latest = await reload_publication(db_session)
    assert latest.snapshot == before_training
    assert latest.revisions[-1]["revision"] == 2
    assert latest.revisions[-1]["snapshot"] == before_training

    assert (
        await client.post(f"{program}/setup", data={"setup": ""})
    ).status_code == 303
    own = (await client.post(f"{program}/workouts/{workout.id}/start")).headers[
        "location"
    ]
    assert "data-switch-choice" in (await client.get(own)).text
    copy = (await anonymous_client.post(f"{public_url}/follow")).headers["location"]
    detail = await anonymous_client.get(copy)
    assert not findall(r'<option\s+value="dumbbell"\s+selected', detail.text)
    [workout_url] = findall(f'href="({copy}/workouts/[a-f0-9-]+)"', detail.text)
    start_copy = await anonymous_client.post(f"{workout_url}/start")
    fresh = await anonymous_client.get(start_copy.headers["location"])
    assert "data-pending-choice" in fresh.text
    assert "data-set-url=" not in fresh.text


async def test_publication_preview_is_snapshot_and_published_is_owner_only(
    client, anonymous_client, db_session, workout_with_exercise, login_as
):
    program = workout_with_exercise["program"]
    workout = workout_with_exercise["workout"]
    workout.notes = "Shared workout note"
    workout_exercise = workout_with_exercise["workout_exercise"]
    workout_exercise.notes = "Shared prescription note"
    program.progression = "Add weight when ready"
    program.rest_days = 3
    await db_session.commit()

    preview = await client.get(f"/programs/{program.id}/publish")
    assert preview.status_code == 200
    assert "Shared workout note" in preview.text
    assert "Shared prescription note" in preview.text
    assert "Confirm publication" in preview.text
    assert "Variation based on" not in preview.text

    published = await client.post(
        f"/programs/{program.id}/publish",
        data=publication_data_with_preview_digest(preview.text),
    )
    assert published.status_code == 303
    listing = await db_session.scalar(select(CommunityProgram))
    assert listing.display_name == "Coach Jo"
    assert listing.source_author is None
    assert listing.source_catalog_listing_id is None
    assert "source_name" not in listing.snapshot
    own_preview = await client.get(f"/discover/programs/{listing.id}")
    assert "Open your Program" in own_preview.text
    for _ in range(2):
        own_follow = await client.post(f"/discover/programs/{listing.id}/follow")
        assert own_follow.status_code == 303
        assert own_follow.headers["location"] == f"/programs/{program.id}"
    assert listing.snapshot["workouts"][0]["notes"] == "Shared workout note"
    assert (
        listing.snapshot["workouts"][0]["exercises"][0]["notes"]
        == "Shared prescription note"
    )
    assert "Started Session" not in str(listing.snapshot)
    management_link = f'href="/programs/{program.id}/publish"'
    publications = await client.get("/programs/published")
    assert publications.status_code == 200
    assert "Coach Jo" in publications.text
    assert management_link in publications.text

    created = await client.get("/programs/mine")
    assert program.name in created.text
    assert "Personal program · Published" in compact_html(created.text)
    assert "Personal program · Unpublished" not in compact_html(created.text)

    viewer = User(google_id="viewer", email="viewer@example.test", name="Private Name")
    db_session.add(viewer)
    await db_session.commit()
    login_as(anonymous_client, viewer.id)
    visitor_publications = await anonymous_client.get("/programs/published")
    assert visitor_publications.status_code == 200
    assert "Coach Jo" not in visitor_publications.text
    assert management_link not in visitor_publications.text
    public = await anonymous_client.get(f"/discover/programs/{listing.id}")
    assert public.status_code == 200
    assert "Coach Jo" in public.text
    assert "viewer@example.test" not in public.text
    assert "Shared prescription note" in public.text
    assert "Recommended rest days: 3" in public.text
    followed = await anonymous_client.post(f"/discover/programs/{listing.id}/follow")
    copy_url = followed.headers["location"]
    assert "3 rest days" in (await anonymous_client.get(copy_url)).text
    await anonymous_client.post(copy_url + "/rest", data={"rest_days": "1"})
    assert "1 rest day" in (await anonymous_client.get(copy_url)).text
    assert (
        "Recommended rest days: 3"
        in (await anonymous_client.get(f"/discover/programs/{listing.id}")).text
    )

    program.name = "Updated private title"
    program.description = "v2 description"
    await db_session.commit()
    update_preview = await client.get(f"/programs/{program.id}/publish")
    assert "Preview Program update" in update_preview.text
    updated = await client.post(
        f"/programs/{program.id}/publish",
        data={
            **publication_data_with_preview_digest(update_preview.text),
            "goal": ["strength"],
        },
    )
    assert updated.status_code == 303
    await db_session.refresh(listing)
    assert listing.id == public.url.path.rsplit("/", 1)[-1]
    assert listing.revision == 2
    assert len(listing.revisions) == 1
    assert listing.revisions[0]["snapshot"]["name"] == "Regression Program"
    assert listing.snapshot["name"] == "Updated private title"

    stale = await client.get(f"/programs/{program.id}/publish")
    program.name = "Changed after preview"
    await db_session.commit()
    rejected = await client.post(
        f"/programs/{program.id}/publish",
        data={**publication_data_with_preview_digest(stale.text), "goal": ["strength"]},
    )
    assert rejected.status_code == 409
    await db_session.refresh(listing)
    assert listing.revision == 2
    assert listing.snapshot["name"] == "Updated private title"


async def test_published_statistics_count_distinct_saves_and_current_copies(
    client, db_session, workout_with_exercise, fail_commit
):
    from app.db.models import Program, SavedProgram

    source = workout_with_exercise["program"]
    listing = CommunityProgram(
        author_id=source.user_id,
        display_name="Author name",
        source_program_id=source.id,
        name="Stats listing",
        description="",
        goals=["strength"],
        experience="intermediate",
        weekly_frequency=[2, 2],
        snapshot={
            "name": "Lifecycle stats one",
            "description": "",
            "progression": "",
            "duration_weeks": None,
            "workouts": [],
        },
    )
    first = User(google_id="stats-first", email="stats-first@example.test")
    second = User(google_id="stats-second", email="stats-second@example.test")
    db_session.add_all([listing, first, second])
    await db_session.flush()
    db_session.add_all(
        [
            SavedProgram(user_id=first.id, listing_id=listing.id),
            SavedProgram(user_id=second.id, listing_id=listing.id),
            Program(user_id=first.id, name="Copy", source_community_id=listing.id),
        ]
    )
    await db_session.commit()

    with fail_commit():
        await client.get("/programs/published")
    unchanged = await reload_publication(db_session)
    assert (unchanged.saves_count, unchanged.followers_count) == (0, 0)
    page = await client.get("/programs/published")
    assert page.status_code == 200
    assert "2 saves · 1 current follower" in " ".join(page.text.split())
    saved = await reload_publication(db_session)
    assert (saved.saves_count, saved.followers_count) == (2, 1)
    assert first.email not in page.text
    assert second.email not in page.text
    assert "stats-first" not in page.text


async def test_published_counts_follow_save_stop_restore_lifecycle_and_listing_scope(
    client, anonymous_client, db_session, workout_with_exercise, login_as
):
    source = workout_with_exercise["program"]
    first_listing = CommunityProgram(
        author_id=source.user_id,
        display_name="Author name",
        source_program_id=source.id,
        name="Lifecycle stats one",
        description="",
        goals=["strength"],
        experience="intermediate",
        weekly_frequency=[2, 2],
        snapshot={
            "name": "Lifecycle stats one",
            "description": "",
            "progression": "",
            "duration_weeks": None,
            "workouts": [],
        },
    )
    second_listing = CommunityProgram(
        author_id=source.user_id,
        display_name="Author name",
        source_program_id=source.id,
        name="Lifecycle stats two",
        description="",
        goals=["strength"],
        experience="intermediate",
        weekly_frequency=[2, 2],
        snapshot={
            "name": "Lifecycle stats two",
            "description": "",
            "progression": "",
            "duration_weeks": None,
            "workouts": [],
        },
    )
    follower_one = User(google_id="matrix-one", email="matrix-one@example.test")
    follower_two = User(google_id="matrix-two", email="matrix-two@example.test")
    other_author = User(google_id="matrix-author", email="matrix-author@example.test")
    db_session.add_all(
        [first_listing, second_listing, follower_one, follower_two, other_author]
    )
    await db_session.commit()

    client.cookies.clear()
    login_as(client, follower_one.id)
    assert (
        await client.post(f"/discover/programs/{first_listing.id}/save")
    ).status_code == 303
    assert (
        await client.post(f"/discover/programs/{first_listing.id}/save")
    ).status_code == 303
    first_follow = await client.post(f"/discover/programs/{first_listing.id}/follow")
    assert first_follow.status_code == 303
    copy_url = first_follow.headers["location"]
    client.cookies.clear()
    login_as(client, follower_two.id)
    assert (
        await client.post(f"/discover/programs/{first_listing.id}/save")
    ).status_code == 303

    client.cookies.clear()
    login_as(client, source.user_id)
    page = await client.get("/programs/published")
    title = page.text.find("Lifecycle stats one")
    assert "2 saves · 1 current follower" in " ".join(page.text.split()), page.text[
        max(0, title - 80) : title + 500
    ]
    for private_value in (
        follower_one.email,
        follower_two.email,
        follower_one.google_id,
    ):
        assert private_value not in page.text

    client.cookies.clear()
    login_as(client, follower_one.id)
    assert (
        await client.post(f"/discover/programs/{first_listing.id}/unsave")
    ).status_code == 303
    assert (
        await client.post(f"/discover/programs/{first_listing.id}/unsave")
    ).status_code == 303
    client.cookies.clear()
    login_as(client, source.user_id)
    page = await client.get("/programs/published")
    assert "1 save · 1 current follower" in " ".join(page.text.split())

    client.cookies.clear()
    login_as(client, follower_one.id)
    assert (await client.post(f"{copy_url}/archive")).status_code == 303
    assert (await client.post(f"{copy_url}/archive")).status_code == 303
    client.cookies.clear()
    login_as(client, source.user_id)
    page = await client.get("/programs/published")
    assert "1 save · 0 current followers" in " ".join(page.text.split())

    client.cookies.clear()
    login_as(client, follower_one.id)
    assert (await client.post(f"{copy_url}/restore")).status_code == 303
    assert (await client.post(f"{copy_url}/restore")).status_code == 303
    client.cookies.clear()
    login_as(client, source.user_id)
    page = await client.get("/programs/published")
    assert "1 save · 1 current follower" in " ".join(page.text.split())
    second_card = page.text.split("Lifecycle stats two", 1)[1]
    assert "0 saves · 0 current followers" in " ".join(second_card.split())

    anonymous_client.cookies.clear()
    login_as(anonymous_client, other_author.id)
    denied = await anonymous_client.get("/programs/published")
    assert denied.status_code == 200
    assert "Lifecycle stats one" not in denied.text
    assert "1 saves" not in denied.text
    assert "matrix-one" not in denied.text and "matrix-two" not in denied.text


async def test_community_follow_creates_one_independent_copy(
    client, db_session, workout_with_exercise, login_as
):
    # Publication rows can be followed repeatedly without sharing editable plan rows.
    from sqlalchemy import select

    from app.db.models import CommunityProgram, Program

    program = workout_with_exercise["program"]
    db_session.add(
        CommunityProgram(
            author_id=program.user_id,
            display_name="Author",
            source_program_id=program.id,
            name=program.name,
            description="",
            goals=["strength"],
            experience="beginner",
            weekly_frequency=[3, 3],
            duration_weeks=None,
            snapshot={
                "name": program.name,
                "description": "",
                "progression": "",
                "duration_weeks": None,
                "workouts": [],
            },
        )
    )
    db_session.add(
        CommunityProgram(
            author_id=program.user_id,
            display_name="Author",
            source_program_id=program.id,
            name=program.name,
            description="",
            goals=["strength"],
            experience="beginner",
            weekly_frequency=[3, 3],
            duration_weeks=None,
            snapshot={
                "name": program.name,
                "description": "",
                "progression": "",
                "duration_weeks": None,
                "workouts": [],
            },
        )
    )
    await db_session.flush()
    listing = await db_session.scalar(select(CommunityProgram))
    listing_id = listing.id
    await db_session.commit()
    follower = User(google_id="follower", email="follower@example.test")
    db_session.add(follower)
    await db_session.commit()
    login_as(client, follower.id)
    first = await client.post(f"/discover/programs/{listing_id}/follow")
    second = await client.post(f"/discover/programs/{listing_id}/follow")
    assert first.status_code == second.status_code == 303
    detail = await client.get(first.headers["location"])
    assert detail.status_code == 200
    assert "Stop following" in compact_html(detail.text)
    copies = await db_session.scalars(
        select(Program).where(Program.source_community_id == listing_id)
    )
    assert len(list(copies)) == 1


async def test_saved_orders_each_source_by_name_then_shows_unavailable(
    client, db_session, user, login_as
):
    viewer = User(google_id="viewer", email="viewer@example.test")
    db_session.add(viewer)
    for name in ("Tempo", "balance"):
        db_session.add(
            OfficialProgram(
                id=name.lower(), name=name, description="", progression="", workouts=[]
            )
        )
    community = [
        CommunityProgram(
            id=name.lower(),
            author_id=user.id,
            display_name="Coach",
            name=name,
            description=f"{name} description",
            goals=["strength"],
            experience="beginner",
            weekly_frequency=[2, 2],
            snapshot={"workouts": []},
        )
        for name in ("Stride", "Core", "agility")
    ]
    db_session.add_all(community)
    await db_session.commit()
    login_as(client, viewer.id)
    for key in ("stride", "tempo", "core", "balance", "agility"):
        assert (await client.post(f"/discover/programs/{key}/save")).status_code == 303

    def saved_links(html):
        return findall(r'href="/discover/programs/([^?"]+)\?from_saved=true"', html)

    saved = await client.get("/programs/saved")
    assert saved_links(saved.text) == ["balance", "tempo", "agility", "core", "stride"]
    async with AsyncSession(db_session.bind) as author:
        withdrawn = await author.get(CommunityProgram, "agility")
        withdrawn.withdrawn = True
        await author.commit()

    saved = await client.get("/programs/saved")
    available, unavailable = saved.text.split("Unavailable")
    assert saved_links(available) == ["balance", "tempo", "core", "stride"]
    assert "agility description" not in saved.text
    assert 'href="/discover/programs/agility' not in saved.text
    assert ">agility<" in compact_html(unavailable)
    assert "by Coach" in unavailable
    assert 'action="/discover/programs/agility/unsave"' in unavailable
    removed = await client.post(
        "/discover/programs/agility/unsave", follow_redirects=True
    )
    assert removed.status_code == 200 and removed.url.path == "/programs/saved"
    assert "Unavailable" not in removed.text
    assert saved_links(removed.text) == saved_links(available)


async def test_saved_community_listing_opens_latest_and_can_be_removed(
    client,
    db_session,
    workout_with_exercise,
    request_database,
    fail_commit,
    lose_redirect,
):
    from sqlalchemy import select

    from app.db.models import SavedProgram

    program = workout_with_exercise["program"]
    listing = CommunityProgram(
        author_id=program.user_id,
        display_name="Author",
        source_program_id=program.id,
        name="Saved community plan",
        description="Snapshot description",
        goals=["strength"],
        experience="beginner",
        weekly_frequency=[2, 3],
        duration_weeks=4,
        snapshot={
            "name": "Saved community plan",
            "description": "Snapshot description",
            "progression": "",
            "duration_weeks": 4,
            "workouts": [],
        },
    )
    db_session.add(listing)
    await db_session.commit()

    async def bookmarks():
        async with request_database() as reader:
            return list(await reader.scalars(select(SavedProgram.listing_id)))

    save = f"/discover/programs/{listing.id}/save"
    with fail_commit():
        await client.post(save)
    assert await bookmarks() == []
    await lose_redirect(client, "POST", save)
    assert await bookmarks() == [listing.id]
    assert (await client.post(save)).status_code == 303
    assert await bookmarks() == [listing.id]
    page = await client.get("/programs/saved")
    assert page.status_code == 200
    assert "Saved community plan" in page.text
    assert f"/discover/programs/{listing.id}" in page.text

    listing.withdrawn = True
    await db_session.commit()
    unavailable = await client.get("/programs/saved")
    assert unavailable.status_code == 200
    assert "Unavailable" in unavailable.text
    assert "Snapshot description" not in unavailable.text
    unsave = f"/discover/programs/{listing.id}/unsave"
    with fail_commit():
        await client.post(unsave)
    assert await bookmarks() == [listing.id]
    await lose_redirect(client, "POST", unsave)
    assert await bookmarks() == []
    assert (await client.post(unsave)).status_code == 303
    assert await bookmarks() == []


async def test_followed_revision_comparison_survives_skipped_updates_and_withdrawal(
    client, db_session, workout_with_exercise, login_as
):
    program = workout_with_exercise["program"]
    original = {
        "name": "Published plan",
        "description": "v1",
        "progression": "",
        "rest_days": None,
        "duration_weeks": 8,
        "workouts": [{"name": "Day A", "day_number": 1, "notes": "", "exercises": []}],
    }
    listing = CommunityProgram(
        author_id=program.user_id,
        display_name="Author",
        source_program_id=program.id,
        name="Published plan",
        description="v1",
        goals=[],
        experience="beginner",
        weekly_frequency=[2, 2],
        duration_weeks=8,
        snapshot=original,
        revision=1,
    )
    db_session.add(listing)
    await db_session.commit()
    follower = User(google_id="follower", email="follower@example.test")
    db_session.add(follower)
    await db_session.commit()
    login_as(client, follower.id)
    follow = await client.post(f"/discover/programs/{listing.id}/follow")
    assert follow.status_code == 303
    copy_id = follow.headers["location"].rsplit("/", 1)[-1]
    copy = await db_session.get(Program, copy_id)
    copy.name = "My private name"
    private = await client.post(
        f"/programs/{copy_id}/workouts",
        data={"name": "Private day", "notes": "Rest my shoulder"},
    )
    assert private.status_code == 303
    original["workouts"][0]["exercises"] = [
        {
            "name": "Run",
            "targets": {"distance": 5},
            "measurement_units": {"distance": "km"},
            "sets": None,
            "reps": None,
            "rest_seconds": None,
        }
    ]
    listing.revisions = [
        {
            "revision": 1,
            "snapshot": original,
            "name": "Published plan",
            "description": "v1",
            "goals": [],
            "experience": "beginner",
            "weekly_frequency": [2, 2],
            "duration_weeks": 8,
        },
        {
            "revision": 2,
            "snapshot": {
                **original,
                "description": "v2",
                "workouts": [
                    {"name": "Day A", "day_number": 1, "notes": "", "exercises": []},
                    {"name": "Day B", "day_number": 2, "notes": "", "exercises": []},
                ],
            },
            "name": "Published plan",
            "description": "v2",
            "goals": ["strength"],
            "experience": "beginner",
            "weekly_frequency": [2, 2],
            "duration_weeks": 8,
        },
    ]
    listing.revision = 3
    listing.weekly_frequency = [4, 4]
    listing.goals = ["endurance"]
    listing.snapshot = {
        **original,
        "description": "v3",
        "rest_days": 0,
        "workouts": [
            {
                "name": "Day C",
                "day_number": 1,
                "notes": "new",
                "exercises": [
                    {
                        "name": "Run",
                        "targets": {"distance": 10},
                        "measurement_units": {"distance": "mi"},
                        "sets": None,
                        "reps": None,
                        "rest_seconds": None,
                    }
                ],
            }
        ],
    }
    listing.description = "v3"
    await db_session.commit()

    preview = await client.get(f"/discover/programs/{listing.id}")
    assert preview.status_code == 200
    assert "Update available" in preview.text
    assert "revision 1 to 3" in compact_html(preview.text)
    assert "Description" in compact_html(preview.text)
    assert "Day A" in compact_html(preview.text) and "Day C" in compact_html(
        preview.text
    )
    assert "Distance 5 km" in compact_html(preview.text)
    assert "Distance 10 mi" in compact_html(preview.text)
    assert "My private name" not in compact_html(preview.text)

    path = f"/programs/{copy_id}"
    assert (await client.post(f"{path}/archive")).status_code == 303
    restore = f"{path}/restore"
    review = await client.post(restore)
    assert review.status_code == 200
    changes = publication_changes(preview.text, review.text)
    published, personal = review.text.split("Your private edits")
    assert "Training goals: None → Endurance" in changes
    assert "Added: Recommended rest days: 0" in changes
    assert (
        "Recommended rest days: 0"
        in preview.text.split('aria-label="Publication changes"')[0]
    )
    assert not any("Day B" in line or "Experience" in line for line in changes)
    assert (
        "Rest my shoulder" not in preview.text and "Rest my shoulder" not in published
    )
    assert "Rest my shoulder" in personal.split("What adopting would change")[0]
    assert "Removed: Workout 1 · Day A" in review.text
    assert "Added: Workout 1 · Day C" in review.text
    assert "My private name" in review.text
    assert "10 mi" in review.text
    assert "Sessions per week" in review.text
    assert "Cancel" in review.text
    assert "Restore Program" in (await client.get(path)).text
    token = compact_html(review.text).split('name="review" value="')[1].split('"')[0]
    listing.revision = 4
    await db_session.commit()
    stale = await client.post(restore, data={"choice": "adopt", "review": token})
    assert stale.status_code == 409
    assert "Review revision 4" in compact_html(stale.text)
    token = compact_html(stale.text).split('name="review" value="')[1].split('"')[0]
    listing.withdrawn = True
    await db_session.commit()
    unavailable = await client.post(restore, data={"choice": "adopt", "review": token})
    assert unavailable.status_code == 409
    assert "Keep my plan" in unavailable.text
    assert "Restore Program" in (await client.get(path)).text
    kept = await client.post(restore, data={"choice": "keep"})
    assert kept.headers["location"] == path
    assert "My private name" in (await client.get(path)).text
    assert (await client.get("/discover/programs")).status_code == 200
    assert listing.name not in (await client.get("/discover/programs")).text
    assert (await client.get(f"/discover/programs/{listing.id}")).status_code == 404
    assert (
        await client.post(f"/discover/programs/{listing.id}/follow")
    ).status_code == 404
    assert (await client.get(f"/programs/{copy_id}")).status_code == 200


async def test_publish_preview_loads_uncached_exercises(
    client, db_session, workout_with_exercise
):
    program_id = workout_with_exercise["program"].id
    exercise_name = workout_with_exercise["exercise"].name
    db_session.expunge_all()

    preview = await client.get(f"/programs/{program_id}/publish")

    assert preview.status_code == 200
    assert exercise_name in preview.text


def bench_press_alternative(workout_with_exercise):
    from app.db.models import Exercise, WorkoutExercise
    from app.db.models.exercise import Equipment, ExerciseCategory

    workout_with_exercise["exercise"].name = "Barbell Bench Press"
    return WorkoutExercise(
        workout_id=workout_with_exercise["workout"].id,
        exercise=Exercise(
            name="Custom dumbbell press",
            requirements=["dumbbell", "bench"],
            category=ExerciseCategory.STRENGTH,
            equipment=Equipment.DUMBBELL,
        ),
        position=1,
        option_index=1,
        sets=3,
        reps=6,
        notes="Original choice",
    )


async def test_publication_preserves_choices_until_follower_starts_fresh(
    client, anonymous_client, db_session, workout_with_exercise, login_as
):
    from re import findall

    from sqlalchemy import select

    program = workout_with_exercise["program"]
    choice = bench_press_alternative(workout_with_exercise)
    follower = User(google_id="choice-follower", email="choice@example.test")
    db_session.add_all([choice, follower])
    await db_session.commit()
    publish = f"/programs/{program.id}/publish"

    async def publish_revision():
        preview = compact_html((await client.get(publish)).text)
        assert ">or<" in preview
        assert choice.notes in preview
        result = await client.post(
            publish,
            data={
                "display_name": "Coach",
                "goal": ["strength"],
                "experience": "intermediate",
                "weekly_frequency": "3",
                "preview_digest": preview.split('name="preview_digest" value="')[
                    1
                ].split('"')[0],
            },
        )
        assert result.status_code == 303

    await publish_revision()
    listing = await db_session.scalar(select(CommunityProgram))
    url = f"/discover/programs/{listing.id}"
    login_as(anonymous_client, follower.id)
    assert (
        program.name
        in (
            await anonymous_client.get(
                "/discover/programs?source=community&equipment=dumbbell"
            )
        ).text
    )
    assert "Original choice" in (await anonymous_client.get(url)).text
    first = listing.snapshot["workouts"][0]["exercises"][0]
    assert first["requirements"] is None
    assert first["alternatives"][0]["requirements"] == ["dumbbell", "bench"]
    choice.exercise.requirements = None
    await db_session.commit()
    assert "Adjustable bench, Dumbbells" in (await anonymous_client.get(url)).text

    async def follow():
        copy = (await anonymous_client.post(f"{url}/follow")).headers["location"]
        detail = await anonymous_client.get(copy)
        workout = findall(f'href="({copy}/workouts/[a-f0-9-]+)"', detail.text)[0]
        return copy, workout

    copy, original = await follow()
    choice.notes = "Updated choice"
    choice.reps = 10
    await db_session.commit()
    await publish_revision()
    await db_session.refresh(listing)
    changes = await anonymous_client.get(url)
    assert "Original choice" in changes.text and "Updated choice" in changes.text
    assert "Original choice" in (await anonymous_client.get(original)).text
    assert (await anonymous_client.post(f"{copy}/archive")).status_code == 303
    _, fresh = await follow()
    updated = await anonymous_client.get(fresh)
    assert "Updated choice" in updated.text
    assert updated.text.count("workout-choice-divider") == 1
    assert "Original choice" in (await anonymous_client.get(original)).text


async def test_publication_preview_displays_cardio_alternative_units(
    client, db_session, workout_with_exercise
):
    from app.db.models import Exercise
    from app.db.models.exercise import ActivityType, ExerciseType

    row = workout_with_exercise["workout_exercise"]
    program = workout_with_exercise["program"]
    ride = Exercise(
        name="Bike",
        exercise_type=ExerciseType.CARDIO,
        activity_type=ActivityType.CYCLING,
    )
    db_session.add(ride)
    await db_session.commit()
    url = f"/programs/{program.id}"
    added = await client.post(
        f"{url}/workouts/{row.workout_id}/exercises",
        data={
            "alternative_to": row.id,
            "exercise_id": ride.id,
            "duration": "20:00",
            "distance": 5,
            "heart_rate": 140,
        },
    )
    assert added.status_code == 303
    db_session.expire_all()
    preview = compact_html((await client.get(f"{url}/publish")).text)
    assert (
        "Bike Duration 20:00 Distance 5 km Average heart rate 140 bpm"
        in exercise_text(preview)
    )


@pytest.mark.parametrize(
    "original_distance, saved_units, expected_distance",
    [
        ({}, {"duration": "hh:mm:ss"}, "5 km"),
        ({}, {"distance": "mi"}, "5 mi"),
        ({"distance": 5}, {"distance": "mi"}, "5 mi"),
        ({"distance": 5}, {}, "5"),
    ],
)
async def test_editing_followed_walk_adds_only_new_target_units(
    client,
    anonymous_client,
    login_as,
    db_session,
    original_distance,
    saved_units,
    expected_distance,
):
    walk = {
        "name": "Outdoor Walking",
        "targets": {"duration": 1200, **original_distance},
        "measurement_units": saved_units,
    }
    official = OfficialProgram(
        id="walk-and-build",
        name="Walk and Build",
        description="",
        progression="",
        workouts=[{"name": "Outdoor Walk", "exercises": [walk]}],
    )
    follower = User(google_id="walker", email="walker@example.test")
    db_session.add_all([official, follower])
    await db_session.commit()
    login_as(anonymous_client, follower.id)
    followed = await client.post("/discover/programs/walk-and-build/follow")
    program = followed.headers["location"]
    publish = f"{program}/publish"
    data = publication_data_with_preview_digest((await client.get(publish)).text)
    assert (await client.post(publish, data=data)).status_code == 303
    listing = await db_session.scalar(select(CommunityProgram))
    public = f"/discover/programs/{listing.id}"
    copy = (await anonymous_client.post(f"{public}/follow")).headers["location"]

    row = await db_session.scalar(
        select(WorkoutExercise)
        .join(WorkoutExercise.workout)
        .where(Workout.program_id == program.rsplit("/", 1)[-1])
    )
    workout = f"{program}/workouts/{row.workout_id}"
    editor = await client.get(f"{workout}?edit_id={row.id}")
    invalid = await client.post(
        f"{workout}/exercises",
        data={"edit_id": row.id, "exercise_id": row.exercise_id, "distance": -1},
    )
    assert editor.status_code == 200
    assert invalid.status_code == 422
    for response in (editor, invalid):
        (selected,) = findall(r'data-selected="([^"]+)"', response.text)
        assert json.loads(unescape(selected))["distance_unit"] == (
            expected_distance.removeprefix("5").strip() or None
        )
    edited = await client.post(
        f"{workout}/exercises",
        data={
            "edit_id": row.id,
            "exercise_id": row.exercise_id,
            "duration": "20:00",
            "distance": 5,
            "heart_rate": 130,
        },
    )
    assert edited.status_code == 303
    if not original_distance:
        assert expected_distance in (await client.get(workout)).text
    await db_session.refresh(row)
    assert row.measurement_units.get("duration") == saved_units.get("duration")
    assert row.measurement_units["heart_rate"] == "bpm"
    expected = (
        f"Outdoor Walking · Duration 20:00 · Distance {expected_distance}"
        " · Average heart rate 130 bpm"
    )
    confirmation = await client.get(publish)
    assert expected.replace(" · ", " ") in exercise_text(confirmation.text)
    data = publication_data_with_preview_digest(confirmation.text)
    assert (await client.post(publish, data=data)).status_code == 303
    preview = await anonymous_client.get(public)
    assert expected in compact_html(preview.text)
    assert (await anonymous_client.post(f"{copy}/archive")).status_code == 303
    review = await anonymous_client.post(f"{copy}/restore")
    _, added = publication_changes(preview.text, review.text)
    assert added.endswith(expected)


@pytest.mark.parametrize(
    "swim_units, swim_target",
    [
        ({"distance": "m"}, "Distance 500 m"),
        ({"duration": "hh:mm:ss"}, "Distance 500"),
        ({}, "Distance 500"),
        (None, "Distance 500"),
    ],
)
async def test_cardio_choices_match_across_previews_and_follow(
    client, anonymous_client, login_as, db_session, swim_units, swim_target
):
    from app.db.models import Exercise
    from app.db.models.exercise import ActivityType, Equipment

    swim = {
        "name": "Swimming",
        "targets": {"distance": 500},
        "notes": "Easy lengths",
    }
    if swim_units is not None:
        swim["measurement_units"] = swim_units
    walk = {
        "name": "Treadmill Walking",
        "targets": {"incline": 4.0, "distance": 5.0, "duration": 3723},
        "measurement_units": {"distance": "km", "duration": "hh:mm:ss", "incline": "%"},
        "notes": "Steady effort",
        "alternatives": [swim],
    }
    ride = {
        "name": "Cycling",
        "targets": {"duration": 90},
        "measurement_units": {"duration": "hh:mm:ss"},
        "notes": "Cool down",
    }
    official = OfficialProgram(
        id="intervals",
        name="Intervals",
        description="Cardio",
        progression="",
        workouts=[{"name": "Day A", "exercises": [walk, ride]}],
    )
    follower = User(google_id="swimmer", email="swimmer@example.test")
    db_session.add_all([official, follower])
    await db_session.commit()
    login_as(anonymous_client, follower.id)
    source = "/discover/programs/intervals"
    author_copy = (await client.post(f"{source}/follow")).headers["location"]

    # Neither the changed activity nor the sibling can supply a missing unit.
    swimming = await db_session.scalar(
        select(Exercise).where(Exercise.name == "Swimming")
    )
    swimming.activity_type = ActivityType.CYCLING
    swimming.equipment = Equipment.RESISTANCE_BAND
    await db_session.commit()

    def check_options(html):
        assert swim_target in compact_html(html)
        rendered = exercise_text(html)
        assert (
            "Treadmill Walking Duration 1:02:03 Distance 5 km Incline 4% Steady effort"
            in rendered
        )
        assert f"Swimming {swim_target} Easy lengths" in rendered
        assert "Cycling Duration 1:30 Cool down" in rendered

    check_options((await client.get(source)).text)
    publish = f"{author_copy}/publish"
    confirmation = await client.get(publish)
    check_options(confirmation.text)
    data = publication_data_with_preview_digest(confirmation.text)
    assert (await client.post(publish, data=data)).status_code == 303
    listing = await db_session.scalar(select(CommunityProgram))
    public = f"/discover/programs/{listing.id}"
    discover = "/discover/programs?source=community&equipment="
    first, second = listing.snapshot["workouts"][0]["exercises"]
    assert first["equipment"] == "machine"
    assert first["activity_type"] == "treadmill"
    assert first["alternatives"][0]["activity_type"] == "swimming"
    assert first["alternatives"][0]["equipment"] is None
    assert second["equipment"] == "other"
    # The catalog correction cannot silently change the published filters.
    result = await anonymous_client.get(discover + "machine&equipment=other")
    assert listing.name in result.text
    for equipment in ("machine", "resistance_band"):
        assert (
            listing.name not in (await anonymous_client.get(discover + equipment)).text
        )
    check_options((await anonymous_client.get(public)).text)
    assert (await anonymous_client.post(f"{public}/follow")).status_code == 409
    swimming.activity_type = ActivityType.SWIMMING
    await db_session.commit()
    copy = (await anonymous_client.post(f"{public}/follow")).headers["location"]

    # Reload the follower's own sharing preview to check the copied order,
    # grouping, notes and saved units independently of the source listing.
    copied = await anonymous_client.get(f"{copy}/publish")
    check_options(copied.text)
    ordered = " ".join(sub(r"<[^>]*>|·", " ", copied.text).split())
    assert (
        ordered.index("Steady effort")
        < ordered.index("or Swimming")
        < ordered.index("Easy lengths")
        < ordered.index("Cool down")
    )
    for item in ("Treadmill", "Pool", "Bicycle"):
        assert f"Required equipment {item}" in ordered

    rows = (
        await db_session.scalars(
            select(WorkoutExercise)
            .options(joinedload(WorkoutExercise.exercise))
            .join(WorkoutExercise.workout)
            .where(Workout.program_id == copy.rsplit("/", 1)[-1])
            .order_by(WorkoutExercise.position, WorkoutExercise.option_index)
        )
    ).all()
    assert [
        (row.position, row.option_index, row.exercise.equipment) for row in rows
    ] == [
        (1, 0, Equipment.MACHINE),
        (1, 1, Equipment.RESISTANCE_BAND),
        (2, 0, Equipment.OTHER),
    ]
    assert [(row.targets, row.measurement_units, row.notes) for row in rows] == [
        (option["targets"], option.get("measurement_units", {}), option["notes"])
        for option in (walk, swim, ride)
    ]

    workout_url = f"{copy}/workouts/{rows[1].workout_id}"
    started = await anonymous_client.post(f"{workout_url}/start")
    session = started.headers["location"]
    training = await anonymous_client.post(
        f"{session}/choose", data={"option_id": rows[1].id}, follow_redirects=True
    )
    expected = f"<dd>{swim_target.removeprefix('Distance ')}</dd>"
    target = (
        "500 m"
        if swim_units and "distance" in swim_units
        else "Distance 500 (unit unknown)"
    )
    assert f">{target}</b>" in compact_html(training.text)
    assert "Distance · m" in training.text
    assert (await anonymous_client.post(f"{session}/finish")).status_code == 303
    assert expected in (await anonymous_client.get(session)).text

    # Removing the Workout puts all three prescriptions in the restart review.
    workout = await db_session.scalar(
        select(Workout).where(Workout.program_id == author_copy.rsplit("/", 1)[-1])
    )
    workout.is_archived = True
    await db_session.commit()
    data = publication_data_with_preview_digest((await client.get(publish)).text)
    assert (await client.post(publish, data=data)).status_code == 303
    preview = await anonymous_client.get(public)
    assert (await anonymous_client.post(f"{copy}/archive")).status_code == 303
    review = await anonymous_client.post(f"{copy}/restore")
    changes = publication_changes(preview.text, review.text)
    check_options(" ".join(changes))
    assert any("1 alternative 1 · Swimming" in line for line in changes)


async def test_adoption_retries_preserve_finished_session_and_old_workout(
    client, db_session, workout_with_exercise, login_as
):
    from re import findall

    from sqlalchemy import select

    from app.db.models import SessionSet
    from app.services.progress import ProgressService

    name = workout_with_exercise["exercise"].name
    first = {
        "name": "Original",
        "description": "Personal training",
        "duration_weeks": 6,
        "rest_days": 1,
        "workouts": [
            {
                "name": "First day",
                "exercises": [
                    {"name": name, "sets": 3, "reps": 8, "notes": "Old prescription"}
                ],
            }
        ],
    }
    listing = CommunityProgram(
        author_id=workout_with_exercise["program"].user_id,
        display_name="Coach",
        name="Original",
        description="Personal training",
        goals=["strength"],
        experience="beginner",
        weekly_frequency=[2, 2],
        snapshot=first,
    )
    viewer = User(google_id="viewer", email="viewer@example.test")
    db_session.add_all([listing, viewer])
    await db_session.commit()
    login_as(client, viewer.id)
    url = f"/discover/programs/{listing.id}"
    copy = (await client.post(f"{url}/follow")).headers["location"]

    async def current_workout():
        return findall(
            f'href="({copy}/workouts/[a-f0-9-]+)"', (await client.get(copy)).text
        )[0]

    old = await current_workout()
    assert "1 rest day" in (await client.get(copy)).text
    old_id = old.rsplit("/", 1)[1]
    scheduled = await client.post(f"{copy}/schedule", data={"Monday": old_id})
    assert scheduled.status_code == 303
    history = (await client.post(f"{old}/start")).headers["location"]
    set_id = await db_session.scalar(
        select(SessionSet.id).where(SessionSet.session_id == history.split("/")[-1])
    )
    logged = await client.post(
        f"{history}/sets/{set_id}/log", data={"weight_kg": "40", "reps_completed": "8"}
    )
    assert logged.status_code == 200
    assert (await client.post(f"{history}/finish")).status_code == 303
    assert (await client.post(f"{copy}/archive")).status_code == 303
    listing.revision = 2
    listing.revisions = [{"revision": 1, "snapshot": first}]
    listing.snapshot = {
        **first,
        "name": "Next plan",
        "rest_days": 3,
        "workouts": [
            {
                "name": "New day",
                "exercises": [
                    {"name": name, "sets": 4, "reps": 9, "notes": "New prescription"}
                ],
            }
        ],
    }
    await db_session.commit()
    restore = f"{copy}/restore"
    review = await client.post(restore)
    token = compact_html(review.text).split('name="review" value="')[1].split('"')[0]
    assert "Monday · First day" in review.text
    from app.db.models import Program

    # Simulate another writer changing only the schedule after review.
    plan = await db_session.get(Program, copy.rsplit("/", 1)[1])
    plan.schedule = {"Friday": old_id}
    await db_session.commit()
    stale = await client.post(restore, data={"choice": "adopt", "review": token})
    assert stale.status_code == 409
    assert "Friday · First day" in stale.text
    token = compact_html(stale.text).split('name="review" value="')[1].split('"')[0]
    for _ in range(2):
        result = await client.post(restore, data={"choice": "adopt", "review": token})
        assert result.status_code == 303
        assert result.headers["location"] == copy
    assert "Clear schedule" not in (await client.get(copy)).text
    assert "Next plan" in (await client.get(copy)).text
    assert "3 rest days" in (await client.get(copy)).text
    assert "Update available" not in (await client.get(url)).text
    assert "New prescription" in (await client.get(await current_workout())).text
    assert "Old prescription" in (await client.get(old)).text
    assert "First day" in (await client.get(history)).text
    progress = await ProgressService(db_session).get_program_progress(
        viewer.id, program_id=copy.rsplit("/", 1)[1], range_key="all", metric="volume"
    )
    assert progress["total_sessions"] == 1
    assert len(progress["runs"]) == 2
    assert progress["points"][0]["value"] == 320


async def test_cardio_alternative_comparison_ignores_target_order(
    client, anonymous_client, db_session, workout_with_exercise, login_as
):
    from app.db.models import Exercise
    from app.db.models.exercise import ActivityType, ExerciseType

    choice = WorkoutExercise(
        workout_id=workout_with_exercise["workout"].id,
        position=1,
        option_index=1,
        exercise=Exercise(
            name="Bike",
            exercise_type=ExerciseType.CARDIO,
            activity_type=ActivityType.CYCLING,
        ),
        sets=None,
        reps=None,
        targets={"duration": 1200, "distance": 5},
        measurement_units={"distance": "km", "duration": "hh:mm:ss"},
    )
    follower = User(google_id="cyclist", email="cyclist@example.test")
    db_session.add_all([choice, follower])
    await db_session.commit()
    publish = f"/programs/{workout_with_exercise['program'].id}/publish"

    async def publish_revision():
        form = publication_data_with_preview_digest((await client.get(publish)).text)
        assert (await client.post(publish, data=form)).status_code == 303

    await publish_revision()
    listing = await db_session.scalar(select(CommunityProgram))
    url = f"/discover/programs/{listing.id}"
    login_as(anonymous_client, follower.id)
    copy = (await anonymous_client.post(f"{url}/follow")).headers["location"]

    async def review_changes():
        preview = await anonymous_client.get(url)
        assert (await anonymous_client.post(f"{copy}/archive")).status_code == 303
        review = await anonymous_client.post(f"{copy}/restore")
        personal = review.text.split("Your private edits")[1]
        assert "No changes" in personal.split("What adopting would change")[0]
        return publication_changes(preview.text, review.text)

    # Skip a different target so the reordered mapping is saved on republication.
    for distance in (9, 5):
        choice.targets = {"distance": distance, "duration": 1200}
        await db_session.commit()
        await publish_revision()
    assert await review_changes() == ["No changes"]
    kept = await anonymous_client.post(f"{copy}/restore", data={"choice": "keep"})
    assert kept.headers["location"] == copy

    choice.targets = {"distance": 6, "duration": 1200}
    await db_session.commit()
    await publish_revision()
    removed, added = await review_changes()
    assert removed.startswith(
        "Removed: Workout 1 · Regression Workout · 1 alternative 1 · Bike"
    )
    assert added.startswith(
        "Added: Workout 1 · Regression Workout · 1 alternative 1 · Bike"
    )
    assert removed.endswith("Bike · Duration 20:00 · Distance 5 km")
    assert added.endswith("Bike · Duration 20:00 · Distance 6 km")


async def test_private_alternative_blocks_preview_and_confirmation(
    client, published_program, workout_with_exercise
):
    url, listing_id, _ = published_program
    public = f"/discover/programs/{listing_id}"
    confirmation = publication_data_with_preview_digest((await client.get(url)).text)
    await add_private_alternative(client, workout_with_exercise)
    for response in (await client.get(url), await client.post(url, data=confirmation)):
        breadcrumb = response.text.split('aria-label="Breadcrumb">')[1].split("</nav>")[
            0
        ]
        assert 'href="/programs">Library' in breadcrumb
        assert 'href="/programs/published">Published' in breadcrumb
        assert response.status_code == 409
        assert "private Exercise" in response.text
        assert "Replace" in response.text and "Cancel" in response.text
        assert "Secret cue" not in response.text
    listing = await client.get(public)
    assert "Regression Exercise" in listing.text
    assert "Private swim" not in listing.text and "Secret cue" not in listing.text


async def test_private_alternative_before_first_publication(
    client, workout_with_exercise
):
    url = f"/programs/{workout_with_exercise['program'].id}/publish"
    confirmation = publication_data_with_preview_digest((await client.get(url)).text)
    await add_private_alternative(client, workout_with_exercise)
    for response in (await client.get(url), await client.post(url, data=confirmation)):
        assert response.status_code == 409
        breadcrumb = response.text.split('aria-label="Breadcrumb">')[1].split("</nav>")[
            0
        ]
        assert 'href="/programs">Library' in breadcrumb
        assert "Published" not in breadcrumb


async def add_private_alternative(client, workout_with_exercise):
    workout = workout_with_exercise["workout"]
    anchor = workout_with_exercise["workout_exercise"]
    editor = f"/programs/{workout.program_id}/workouts/{workout.id}"
    await client.post(
        "/exercises",
        data={
            "name": "Private swim",
            "exercise_type": "cardio",
            "activity_type": "swimming",
            "instructions": "Secret cue",
        },
    )
    [private] = (await client.get("/exercises/search?q=Private")).json()
    added = await client.post(
        editor + "/exercises",
        data={
            "exercise_id": private["id"],
            "alternative_to": anchor.id,
            "duration": "00:10:00",
        },
    )
    assert added.status_code == 303


async def test_exercise_consent_across_alternatives(
    client,
    published_program,
    workout_with_exercise,
    anonymous_client,
    login_as,
    db_session,
):
    visitor = User(google_id="visitor", email="visitor@example.test")
    db_session.add(visitor)
    await db_session.commit()
    await db_session.refresh(visitor)
    login_as(anonymous_client, visitor.id)
    reader = anonymous_client
    url, listing_id, _ = published_program
    public = f"/discover/programs/{listing_id}"
    await add_private_alternative(client, workout_with_exercise)
    [private] = (await client.get("/exercises/search?q=Private")).json()
    path = "/exercises/" + private["id"]
    choices = {"publish_exercise": private["id"], "display_name": "Coach Jo"}
    preview = await client.post(url + "/preview", data=choices)
    assert "Secret cue" in preview.text and "Coach Jo" in preview.text
    data = {**choices, **publication_data_with_preview_digest(preview.text)}
    assert (
        await client.post(url, data={**data, "publish_exercise": ""})
    ).status_code == 409
    assert (
        await client.post(url, data={**data, "display_name": "Someone else"})
    ).status_code == 409
    await client.post(
        path + "/edit",
        data={
            "instructions": "New cue",
            "description": "Swim slowly",
            "video_url": "https://example.test/swim",
        },
    )
    assert (await client.post(url, data=data)).status_code == 409
    assert "Private swim" not in (await reader.get("/discover/exercises")).text
    assert "Private swim" not in (await reader.get(public)).text
    preview = await client.post(url + "/preview", data=choices)
    data.update(publication_data_with_preview_digest(preview.text))
    assert (await client.post(url, data=data)).status_code == 303
    assert "New cue" in (await reader.get(public)).text
    [shared] = (await reader.get("/exercises/search?q=Private")).json()
    assert shared["author"] == "Coach Jo"
    copy = (await reader.post(public + "/follow")).headers["location"]
    workout = findall(
        r'href="(' + copy + r'/workouts/[a-f0-9-]+)"', (await reader.get(copy)).text
    )[0]
    assert "New cue" in (await reader.get(workout)).text
    variation = publication_data_with_preview_digest(
        (await reader.get(copy + "/publish")).text
    )
    assert (
        await client.post(path + "/withdraw", data={"revision": 1})
    ).status_code == 303
    for page in (workout, public):
        details = (await reader.get(page)).text
        assert "New cue" in details and "Swim slowly" in details
        assert 'href="https://example.test/swim"' in details
    assert (await reader.post(copy + "/publish", data=variation)).status_code == 409
    assert "Replace Private swim" in compact_html(
        (await reader.get(copy + "/publish")).text
    )
    assert (await client.post(url + "/preview", data=choices)).status_code == 409
    assert "New cue" in (await reader.get(public)).text
    newcomer = User(google_id="newcomer", email="newcomer@example.test")
    db_session.add(newcomer)
    await db_session.commit()
    await db_session.refresh(newcomer)
    reader.cookies.clear()
    login_as(reader, newcomer.id)
    assert (await reader.post(public + "/follow")).status_code == 409
    workout = workout_with_exercise["workout"]
    editor = f"/programs/{workout.program_id}/workouts/{workout.id}"
    [_, option] = findall(
        r'href="\?edit_id=([^#]+)#exercise-editor"', (await client.get(editor)).text
    )
    [replacement] = (await client.get("/exercises/search?q=Regression")).json()
    assert (
        await client.post(
            editor + "/exercises",
            data={
                "edit_id": option,
                "exercise_id": replacement["id"],
                "sets": "2",
                "reps": "8",
            },
        )
    ).status_code == 303
    stale = await client.post(url, data=data)
    assert stale.status_code == 409
    assert "Review a fresh preview" in stale.text
    corrected = publication_data_with_preview_digest((await client.get(url)).text)
    assert (await client.post(url, data=corrected)).status_code == 303
    assert "New cue" not in (await reader.get(public)).text
    assert (await reader.post(public + "/follow")).status_code == 303


async def test_timed_choice_publication_and_review(
    client, anonymous_client, login_as, db_session, workout_with_exercise
):
    from app.db.models import Exercise
    from app.db.models.exercise import Equipment, ExerciseCategory

    program = workout_with_exercise["program"]
    option = WorkoutExercise(
        workout_id=workout_with_exercise["workout"].id,
        position=1,
        option_index=1,
        exercise=Exercise(
            name="Curl Hold",
            strength_unit="seconds",
            equipment=Equipment.DUMBBELL,
            category=ExerciseCategory.STRENGTH,
        ),
        sets=1,
        reps=None,
        seconds=35,
        side="separate",
        load_kg=10,
        rest_seconds=30,
    )
    follower = User(google_id="hold-follower", email="hold@example.test")
    db_session.add_all([option, follower])
    await db_session.commit()
    publish = f"/programs/{program.id}/publish"

    async def release():
        page = await client.get(publish)
        assert f"{option.seconds} seconds" in compact_html(page.text)
        assert (
            await client.post(
                publish, data=publication_data_with_preview_digest(page.text)
            )
        ).status_code == 303

    await release()
    listing = await db_session.scalar(select(CommunityProgram))
    login_as(anonymous_client, follower.id)
    url = f"/discover/programs/{listing.id}"
    preview = compact_html((await anonymous_client.get(url)).text)
    assert "35 seconds" in preview and "10 kg" in preview and "Separate" in preview
    copy = (await anonymous_client.post(url + "/follow")).headers["location"]
    workout = findall(
        f'href="({copy}/workouts/[a-f0-9-]+)"', (await anonymous_client.get(copy)).text
    )[0]
    session = (await anonymous_client.post(workout + "/start")).headers["location"]
    option.seconds = 48
    option.side = "right"
    option.load_kg = 12
    await db_session.commit()
    await release()
    review = compact_html((await anonymous_client.get(url)).text)
    assert "48 seconds" in review and "Right" in review and "35 seconds" in review
    active = compact_html((await anonymous_client.get(session)).text)
    assert "35 seconds" in active and "Separate" in active and "10 kg" in active


async def test_supplementary_only_publication_and_private_copy(
    client, anonymous_client, login_as, db_session, workout_with_exercise
):
    items = workout_with_exercise
    url = f"/programs/{items['program'].id}"
    placement = f"{url}/workouts/{items['workout'].id}"
    edit = {"name": "Extra practice", "role": "supplementary"}
    assert (await client.post(placement + "/edit", data=edit)).status_code == 303
    recommendation = {"action": "recommend", "mode": "count", "every": 2}
    assert (
        await client.post(placement + "/reminder", data=recommendation)
    ).status_code == 303
    preview = (await client.get(url + "/publish")).text
    assert "Every 2 regular workouts across all followed Programs" in preview
    assert "Supplementary Workouts" in preview
    assert 'name="weekly_frequency"' not in preview
    form = publication_data_with_preview_digest(preview)
    del form["weekly_frequency"]
    assert (await client.post(url + "/publish", data=form)).status_code == 303
    listing = await reload_publication(db_session)
    public = f"/discover/programs/{listing.id}"
    viewer = User(name="Viewer", google_id="viewer", email="viewer@example.test")
    db_session.add(viewer)
    await db_session.commit()
    login_as(anonymous_client, viewer.id)
    assert (
        await anonymous_client.post(placement + "/edit", data=edit)
    ).status_code == 404
    page = (await anonymous_client.get(public)).text
    preview = page.split("<main", 1)[1].split("</main>", 1)[0]
    assert "Supplementary Workouts" in preview and "per week" not in preview
    assert (
        public
        not in (await anonymous_client.get("/discover/programs?frequency=1")).text
    )
    copy = (await anonymous_client.post(public + "/follow")).headers["location"]
    assert "Supplementary Workouts" in (await anonymous_client.get(copy)).text
    dashboard = (await anonymous_client.get("/")).text
    assert (
        "Start Extra practice" in dashboard and "Start next workout:" not in dashboard
    )

    assert (
        await client.post(url + "/workouts", data={"name": "Main lift"})
    ).status_code == 303
    mixed = (await client.get(url + "/publish")).text
    assert "Every 2 regular workouts in this Program" in mixed
    assert "Regular only" in mixed
    assert (
        await client.post(
            url + "/publish", data=publication_data_with_preview_digest(mixed)
        )
    ).status_code == 303
    updated = (await anonymous_client.get(public)).text
    assert "3 sessions per week (Regular only)" in " ".join(updated.split())
    assert updated.rindex("Main lift") < updated.rindex("Supplementary Workouts")
    assert "Main lift" not in (await anonymous_client.get(copy)).text

    async def private_schedule():
        plan = (await anonymous_client.get(copy)).text
        workout = findall(f'href="({copy}/workouts/[a-f0-9-]+)"', plan)[-1]
        return compact_html((await anonymous_client.get(workout)).text)

    assert 'value="all" selected' in await private_schedule()
    await anonymous_client.post(copy + "/archive")
    review = compact_html((await anonymous_client.post(copy + "/restore")).text)
    assert "Every 2 regular workouts across all followed Programs" in review
    assert "Every 2 regular workouts in this Program" in review
    token = review.split('name="review" value="')[1].split('"')[0]
    confirm = {"choice": "adopt", "review": token}
    assert (
        await anonymous_client.post(copy + "/restore", data=confirm)
    ).status_code == 303
    assert 'value="same" selected' in await private_schedule()


@pytest.mark.parametrize(
    "revision, restore_defaults",
    [
        ("current", True),
        ("current", False),
        ("legacy", True),
        ("legacy", False),
        ("ambiguous", False),
    ],
)
async def test_review_supplementary_defaults(
    client,
    anonymous_client,
    login_as,
    db_session,
    workout_with_exercise,
    restore_defaults,
    revision,
):
    legacy = revision != "current"
    items = workout_with_exercise
    if legacy:
        items["exercise"].requirements = ["barbell", "plates", "rack", "bench"]
        db_session.add(bench_press_alternative(items))
        await db_session.commit()
    url = f"/programs/{items['program'].id}"
    placement = f"{url}/workouts/{items['workout'].id}"
    await client.post(
        placement + "/edit", data={"name": "Practice", "role": "supplementary"}
    )
    private = {
        "mode": "count",
        "every": "17",
        "scope": "selected",
        "program": items["program"].id,
        "first": "2032-01-11",
    }
    assert (await client.post(placement + "/reminder", data=private)).status_code == 303

    async def publish(interval):
        setting = {
            "action": "recommend",
            "mode": "days",
            "every": interval,
            "placement": "after",
        }
        assert (
            await client.post(placement + "/reminder", data=setting)
        ).status_code == 303
        preview = (await client.get(url + "/publish")).text
        assert "2032-01-11" not in preview and "17 regular workouts" not in preview
        assert f"Every {interval} days · After" in preview
        data = publication_data_with_preview_digest(preview)
        del data["weekly_frequency"]
        assert (await client.post(url + "/publish", data=data)).status_code == 303

    await publish(3)
    if legacy:
        # Revision published before recommendations and placement keys existed.
        old = await db_session.scalar(select(CommunityProgram))
        snapshot = json.loads(json.dumps(old.snapshot))
        del snapshot["workouts"][0]["publication_key"]
        del snapshot["workouts"][0]["recommendation"]
        old.snapshot = snapshot
        await db_session.commit()
    listing = await reload_publication(db_session)
    snapshot = json.dumps(listing.snapshot)
    for secret in (
        items["program"].id,
        "2032-01-11",
        "selected",
        "since",
        "discomfort",
        "sessions",
    ):
        assert secret not in snapshot
    public = f"/discover/programs/{listing.id}"
    viewer = User(name="Viewer", google_id="viewer", email="viewer@example.test")
    db_session.add(viewer)
    await db_session.commit()
    follower = anonymous_client
    login_as(follower, viewer.id)
    assert (
        await follower.post(placement + "/reminder", data=private)
    ).status_code == 404
    original = "Manual only" if legacy else "Every 3 days · After"
    page = (await follower.get(public)).text
    assert original in page
    assert "2032-01-11" not in page and "17 regular workouts" not in page
    copy = (await follower.post(public + "/follow")).headers["location"]

    async def copied():
        return findall(
            f'href="({copy}/workouts/[a-f0-9-]+)"', (await follower.get(copy)).text
        )[0]

    personal = await copied()
    assert (
        await follower.post(personal + "/reminder", data=private)
    ).status_code == 422
    assert ("Due " in (await follower.get("/")).text) is (not legacy)
    assert (
        await follower.post(
            personal + "/reminder",
            data={"mode": "weeks", "every": 2, "first": "2030-01-01"},
        )
    ).status_code == 303
    if revision == "ambiguous":
        source = (await client.post(placement + "/save")).headers["location"]
        duplicate = (
            await client.post(
                url + "/workouts/copy", data={"source_id": source.split("/")[-1]}
            )
        ).headers["location"]
        response = await client.post(
            duplicate + "/edit", data={"name": "Practice", "role": "supplementary"}
        )
        assert response.status_code == 303
    await publish(5)
    await follower.post(copy + "/archive")
    review = compact_html((await follower.post(copy + "/restore")).text)
    assert original in review and "Every 5 days" in review
    token = review.split('name="review" value="')[1].split('"')[0]
    confirm = {"choice": "adopt", "review": token}
    if restore_defaults:
        (confirm["defaults"],) = findall('name="defaults" value="([^"]+)"', review)
    assert (await follower.post(copy + "/restore", data=confirm)).status_code == 303
    # Read the adopted placements in a fresh request, without the archived
    # collection retained by the shared test session.
    db_session.expunge_all()
    dashboard = (await follower.get("/")).text
    keep = not restore_defaults and revision != "ambiguous"
    assert ("Due 2030-01-01" in dashboard) is keep
    assert "Due " in dashboard


async def test_manual_placement_preview_and_review(
    client, anonymous_client, login_as, db_session, workout_with_exercise
):
    items = workout_with_exercise
    url = f"/programs/{items['program'].id}"
    placement = f"{url}/workouts/{items['workout'].id}"
    await client.post(
        placement + "/edit", data={"name": "Practice", "role": "supplementary"}
    )

    async def publish(position):
        setting = {"action": "recommend", "mode": "manual", "placement": position}
        assert (
            await client.post(placement + "/reminder", data=setting)
        ).status_code == 303
        preview = (await client.get(url + "/publish")).text
        assert f"Manual only · {position.title()} Regular Workout" in preview
        data = publication_data_with_preview_digest(preview)
        del data["weekly_frequency"]
        assert (await client.post(url + "/publish", data=data)).status_code == 303

    await publish("before")
    listing = await reload_publication(db_session)
    public = f"/discover/programs/{listing.id}"
    follower = anonymous_client
    viewer = User(name="Viewer", google_id="viewer", email="viewer@example.test")
    db_session.add(viewer)
    await db_session.commit()
    login_as(follower, viewer.id)
    assert "Manual only · Before Regular Workout" in (await follower.get(public)).text
    copy = (await follower.post(public + "/follow")).headers["location"]
    await publish("after")
    await follower.post(copy + "/archive")
    review = compact_html((await follower.post(copy + "/restore")).text)
    assert "Manual only · Before Regular Workout" in review
    assert "Manual only · After Regular Workout" in review


async def test_restore_one_of_two_placements(
    fail_commit, client, anonymous_client, login_as, db_session, workout_with_exercise
):
    items = workout_with_exercise
    url = f"/programs/{items['program'].id}"
    regular = f"{url}/workouts/{items['workout'].id}"
    source = (await client.post(regular + "/save")).headers["location"]
    for interval in (3, 7):
        placement = (
            await client.post(
                url + "/workouts/copy", data={"source_id": source.split("/")[-1]}
            )
        ).headers["location"]
        edit = {"name": "Practice", "role": "supplementary"}
        assert (await client.post(placement + "/edit", data=edit)).status_code == 303
        rule = {"action": "recommend", "mode": "days", "every": interval}
        assert (
            await client.post(placement + "/reminder", data=rule)
        ).status_code == 303

    async def publish():
        preview = (await client.get(url + "/publish")).text
        data = publication_data_with_preview_digest(preview)
        assert (await client.post(url + "/publish", data=data)).status_code == 303

    await publish()
    assert "No published Workouts yet" in (await client.get("/workouts/published")).text
    listing = await reload_publication(db_session)
    public = f"/discover/programs/{listing.id}"
    viewer = User(name="Viewer", google_id="viewer", email="viewer@example.test")
    db_session.add(viewer)
    await db_session.commit()
    follower = anonymous_client
    login_as(follower, viewer.id)
    page = compact_html((await follower.get(public)).text)
    assert "3 sessions per week (Regular only)" in page
    assert "Every 3 days" in page and "Every 7 days" in page
    copy = (await follower.post(public + "/follow")).headers["location"]
    _, first, second = findall(
        f'href="({copy}/workouts/[a-f0-9-]+)"', (await follower.get(copy)).text
    )
    for path, interval in ((first, 11), (second, 13)):
        private = {"mode": "weeks", "every": interval, "first": f"2032-01-{interval}"}
        assert (
            await follower.post(path + "/reminder", data=private)
        ).status_code == 303
    await client.post(placement + "/reminder", data={**rule, "every": 5})
    await publish()
    await follower.post(copy + "/archive")
    review = compact_html((await follower.post(copy + "/restore")).text)
    assert "Every 11 weeks" in review and "Every 13 weeks" in review
    assert "Every 7 days" in review and "Every 5 days" in review
    token = review.split('name="review" value="')[1].split('"')[0]
    keep, reset = findall('name="defaults" value="([^"]+)"', review)
    assert keep != reset
    confirm = {"choice": "adopt", "review": token, "defaults": reset}
    invalid = {**confirm, "defaults": [reset, "unreviewed"]}
    assert (await follower.post(copy + "/restore", data=invalid)).status_code == 409
    await client.post(placement + "/reminder", data={**rule, "every": 6})
    await publish()
    stale = await follower.post(copy + "/restore", data=confirm)
    assert stale.status_code == 409 and "Every 6 days" in stale.text
    token = compact_html(stale.text).split('name="review" value="')[1].split('"')[0]
    confirm["review"] = token
    with fail_commit():
        await follower.post(copy + "/restore", data=confirm)
    retry = compact_html((await follower.post(copy + "/restore")).text)
    assert token in retry and "Every 11 weeks" in retry and "Every 13 weeks" in retry
    assert (await follower.post(copy + "/restore", data=confirm)).status_code == 303
    dashboard = (await follower.get("/")).text
    assert "Due 2032-01-11" in dashboard and "Due 2032-01-13" not in dashboard


async def test_retirement_preserves_community_program(
    client,
    anonymous_client,
    login_as,
    db_session,
    published_program,
    workout_with_exercise,
):
    from app.services.official_exercises import synchronize

    exercise = workout_with_exercise["exercise"]
    exercise.official_key = exercise.name
    url, listing_id, _ = published_program
    link = f"/discover/programs/{listing_id}"
    viewer = User(google_id="viewer", email="viewer@example.org")
    db_session.add(viewer)
    await db_session.commit()
    login_as(anonymous_client, viewer.id)
    copy = (await anonymous_client.post(link + "/follow")).headers["location"]
    await anonymous_client.post(copy + "/archive")
    workout_with_exercise["program"].name = "Revision two"
    await db_session.commit()
    data = publication_data_with_preview_digest((await client.get(url)).text)
    assert (await client.post(url, data=data)).status_code == 303
    restore = copy + "/restore"
    review = compact_html((await anonymous_client.post(restore)).text)
    token = review.split('name="review" value="')[1].split('"')[0]
    await synchronize(db_session, [], retired={exercise.name: "reps"})
    await db_session.commit()
    preview = (await anonymous_client.get(link)).text
    assert (
        "Regression Exercise is retired" in preview and link + "/follow" not in preview
    )
    assert (await anonymous_client.post(link + "/follow")).status_code == 409
    assert (
        await anonymous_client.post(restore, data={"choice": "adopt", "review": token})
    ).status_code == 409
    assert (
        await anonymous_client.post(restore, data={"choice": "keep"})
    ).status_code == 303
    assert "Open your Program" in (await client.get(link)).text
    assert link in (await client.get("/programs/published")).text


async def test_program_cover_is_reviewed_and_frozen(
    client, anonymous_client, db_session, workout_with_exercise, login_as
):
    program = workout_with_exercise["program"]
    program.cover = 4
    viewer = User(google_id="viewer", email="viewer@example.test")
    db_session.add(viewer)
    await db_session.commit()
    url = f"/programs/{program.id}/publish"
    preview = await client.get(url)
    assert "var(--cover-4)" in preview.text
    form = publication_data_with_preview_digest(preview.text)
    assert (await client.post(url, data=form)).status_code == 303
    listing = await db_session.scalar(select(CommunityProgram))
    program.cover = 3
    await db_session.commit()
    client = anonymous_client
    login_as(client, viewer.id)
    path = f"/discover/programs/{listing.id}"
    assert "var(--cover-4)" in (await client.get(path)).text
    saved = (await client.post(path + "/follow")).headers["location"]
    assert "var(--cover-4)" in (await client.get(saved)).text
