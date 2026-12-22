from re import findall

import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import (
    CommunityProgram,
    Exercise,
    OfficialProgram,
    Program,
    ProgramRun,
    User,
    WorkoutSession,
)
from app.db.models.exercise import (
    ActivityType,
    Equipment,
    ExerciseCategory,
    ExerciseType,
)
from app.repositories.exercise_repo import ExerciseRepository
from app.repositories.program_repo import ProgramRepository
from tests.html_helpers import compact_html, exercise_text, publication_changes


@pytest.fixture
def db_session(file_db_session):
    return file_db_session


@pytest.fixture
async def observer(db_session):
    async with db_session.bind.connect() as connection:
        yield connection


@pytest.fixture
async def listing(db_session):
    listing = OfficialProgram(
        id="mixed-plan",
        name="Mixed Plan",
        duration_weeks=6,
        description="Build a base",
        progression="Increase effort when ready.",
        workouts=[
            {
                "name": "Intervals",
                "notes": "Warm up first.",
                "exercises": [
                    {
                        "name": "Dumbbell Bench Press",
                        "sets": 1,
                        "reps": 8,
                        "rest_seconds": 75,
                    },
                    {
                        "name": "Treadmill Walking",
                        "targets": {"duration": 120, "distance": 0.3, "incline": 4},
                        "measurement_units": {"distance": "km", "incline": "%"},
                        "notes": "First interval",
                    },
                    {
                        "name": "Treadmill Walking",
                        "targets": {"duration": 60},
                        "notes": "Second interval",
                    },
                ],
            },
            {"name": "Recovery", "notes": "Keep it easy.", "exercises": []},
        ],
    )
    db_session.add(listing)
    await db_session.commit()
    return listing


@pytest.fixture
async def community_listing(db_session, workout_with_exercise):
    original = workout_with_exercise["program"]
    listing = CommunityProgram(
        author_id=original.user_id,
        source_program_id=original.id,
        display_name="Coach",
        name="Mixed Plan",
        description="Build a base",
        goals=["strength"],
        experience="beginner",
        weekly_frequency=[2, 2],
        snapshot={
            "name": "Mixed Plan",
            "description": "Build a base",
            "duration_weeks": 6,
            "workouts": [
                {
                    "name": "Intervals",
                    "exercises": [
                        {
                            "name": workout_with_exercise["exercise"].name,
                            "sets": 1,
                            "reps": 8,
                        }
                    ],
                }
            ],
        },
    )
    db_session.add(listing)
    await db_session.commit()
    return listing


@pytest.fixture
async def follower(db_session, client, login_as):
    person = User(google_id="follower", email="follower@example.test")
    db_session.add(person)
    await db_session.commit()
    login_as(client, person.id)
    return person


@pytest.fixture(params=["official", "community"])
async def catalog_listing(request, listing, community_listing, follower):
    return listing if request.param == "official" else community_listing


def follow_url(listing):
    return f"/discover/programs/{listing.id}/follow"


@pytest.fixture
async def two_archived_copies(client, catalog_listing):
    async def archive_copy(day, notes):
        copy = (await client.post(follow_url(catalog_listing))).headers["location"]
        detail = await client.get(copy)
        first = findall(f'href="({copy}/workouts/[a-f0-9-]+)"', detail.text)[0]
        history = (await client.post(f"{first}/start")).headers["location"]
        assert (await client.post(f"{history}/finish")).status_code == 303
        added = await client.post(
            f"{copy}/workouts", data={"name": "Private day", "notes": notes}
        )
        workout_id = added.headers["location"].split("/")[-1]
        scheduled = await client.post(f"{copy}/schedule", data={day: workout_id})
        assert scheduled.status_code == 303
        assert (await client.post(f"{copy}/archive")).status_code == 303
        return copy, workout_id, history

    return (
        await archive_copy("Monday", "Slow tempo"),
        await archive_copy("Friday", "Fast tempo"),
    )


def preview_restore_form(preview, copy):
    [action] = findall(rf'action="({copy}/restore[^"]*)"', preview)
    form = preview.split(f'action="{action}"', 1)[1].split("</form>", 1)[0]
    return action, dict(findall(r'name="([^"]+)"\s+value="([^"]+)"', form))


async def test_preview_offers_only_my_copies(
    client, db_session, login_as, anonymous_client, catalog_listing, two_archived_copies
):
    other = User(google_id="other", email="other@example.test")
    db_session.add(other)
    await db_session.commit()
    login_as(anonymous_client, other.id)
    follow = follow_url(catalog_listing)
    foreign = (await anonymous_client.post(follow)).headers["location"]

    url = f"/discover/programs/{catalog_listing.id}"
    preview = (await client.get(url)).text
    assert foreign not in preview
    assert "Start fresh" in preview
    assert preview.count("Restore copy") == 2
    for copy, _, _ in two_archived_copies:
        assert f'href="{copy}"' in preview
        preview_restore_form(preview, copy)

    current = (await client.post(follow)).headers["location"]
    assert current != foreign
    preview = (await client.get(url)).text
    assert f'href="{current}"' in preview and "Already following" in preview
    assert foreign not in preview and follow not in preview
    assert all(copy not in preview for copy, _, _ in two_archived_copies)
    assert (await client.post(follow)).headers["location"] == current


async def test_old_catalog_preview_cannot_restore_a_later_run(client, catalog_listing):
    copy = (await client.post(follow_url(catalog_listing))).headers["location"]
    assert (await client.post(f"{copy}/archive")).status_code == 303
    url = f"/discover/programs/{catalog_listing.id}"
    action, fields = preview_restore_form((await client.get(url)).text, copy)
    assert (await client.post(action, data=fields)).headers["location"] == copy
    assert (await client.post(f"{copy}/archive")).status_code == 303

    stale = await client.post(action, data=fields)
    assert stale.status_code == 409
    assert "archived Run has changed" in stale.text
    assert copy in (await client.get("/programs/archived")).text
    current, fields = preview_restore_form((await client.get(url)).text, copy)
    assert (await client.post(current, data=fields)).headers["location"] == copy


async def test_preview_restores_the_selected_archived_copy(
    client, catalog_listing, two_archived_copies
):
    url = f"/discover/programs/{catalog_listing.id}"
    (older, monday, history), (newer, friday, _) = two_archived_copies
    preview = (await client.get(url)).text
    assert "Start fresh" in preview
    for copy in (older, newer):
        assert f'href="{copy}"' in preview
    action, form = preview_restore_form(preview, older)
    assert form["listing_id"] == catalog_listing.id
    for _ in range(2):
        restored = await client.post(action, data=form)
        assert restored.headers["location"] == older
    action, form = preview_restore_form(preview, newer)
    assert (await client.post(action, data=form)).status_code == 409
    assert "Intervals" in (await client.get(history)).text
    detail = " ".join((await client.get(older)).text.split())
    assert "Slow tempo" in detail and "Fast tempo" not in detail
    monday_options = detail.split('name="Monday"', 1)[1].split("</select>", 1)[0]
    assert f'value="{monday}" selected' in monday_options
    assert friday not in detail
    assert "Fast tempo" in (await client.get(newer)).text
    preview = (await client.get(url)).text
    assert "Already following" in preview and f'href="{older}"' in preview
    assert "Start fresh" not in preview and newer not in preview


async def test_preview_starts_fresh_once_and_keeps_archives_and_history(
    client, db_session, catalog_listing, two_archived_copies
):
    catalog_listing.revision = 2
    catalog_listing.description = "New edition"
    if isinstance(catalog_listing, CommunityProgram):
        catalog_listing.snapshot = {
            **catalog_listing.snapshot,
            "description": "New edition",
        }
    await db_session.commit()
    preview = await client.get(f"/discover/programs/{catalog_listing.id}")
    assert "Start fresh" in preview.text
    follow = follow_url(catalog_listing)
    fresh = (await client.post(follow)).headers["location"]
    assert (await client.post(follow)).headers["location"] == fresh
    content = (await client.get("/programs")).text
    assert len(findall(r"<h2[^>]*>\s*Mixed Plan\s*<", content)) == 1
    detail = (await client.get(fresh)).text
    assert "New edition" in detail
    assert "Clear schedule" not in detail and "Private day" not in detail
    past = (await client.get("/programs/archived")).text
    for copy, _, history in two_archived_copies:
        assert copy != fresh and copy in past
        assert "Private day" in (await client.get(copy)).text
        assert "Intervals" in (await client.get(history)).text


def review_fields(response):
    return dict(findall(r'name="(listing_id|review)"\s+value="([^"]+)"', response.text))


def review_action(response):
    [action] = findall(r'action="([^"]+/restore\?ended_run=[^"]+)"', response.text)
    return action


@pytest.mark.parametrize(
    ("before", "after"),
    [(None, "Mobility"), ("Mobility", None), ("Mobility", "Stretching")],
)
async def test_restart_review_identifies_supplementary_workouts(
    client, db_session, follower, community_listing, before, after
):
    listing = community_listing
    regular = listing.snapshot["workouts"][0]

    def snapshot(name):
        workouts = [regular]
        if name:
            workouts.append({"name": name, "role": "supplementary", "exercises": []})
        return {**listing.snapshot, "workouts": workouts}

    listing.snapshot = snapshot(before)
    await db_session.commit()
    copy = (await client.post(follow_url(listing))).headers["location"]
    listing.revisions = [{"revision": 1, "snapshot": listing.snapshot}]
    listing.snapshot = snapshot(after)
    listing.revision = 2
    await db_session.commit()
    preview = await client.get(f"/discover/programs/{listing.id}")
    assert (await client.post(f"{copy}/archive")).status_code == 303
    review = await client.post(f"{copy}/restore")
    changes = publication_changes(preview.text, review.text)
    adoption = review.text.split("What adopting would change in your plan")[1]
    for action, name in (("Removed", before), ("Added", after)):
        if name:
            line = f"{action}: Workout 2 · {name} · Supplementary"
            assert line in changes
            assert line in adoption

    adopted = await client.post(
        review_action(review), data={**review_fields(review), "choice": "adopt"}
    )
    assert adopted.headers["location"] == copy
    detail = (await client.get(copy)).text
    if after:
        assert after in detail.split("Supplementary Workouts")[1]
    if before:
        assert before not in detail


async def test_follow_and_adopt_preserve_repeated_exercise_and_alternative(
    client, db_session, follower, community_listing, workout_with_exercise
):
    lift = workout_with_exercise["exercise"]
    other = Exercise(name="Second lift", category=ExerciseCategory.STRENGTH)
    db_session.add(other)

    async def publish(revision, reps):
        community_listing.revision = revision
        community_listing.snapshot = {
            **community_listing.snapshot,
            "workouts": [
                {
                    "name": "Intervals",
                    "role": "regular" if revision == 1 else "supplementary",
                    "notes": "Warm up first",
                    "exercises": [
                        {
                            "name": lift.name,
                            "sets": 3,
                            "reps": reps,
                            "notes": "Heavy",
                            "alternatives": [
                                {
                                    "name": other.name,
                                    "sets": 2,
                                    "reps": 8,
                                    "notes": "Easy",
                                }
                            ],
                        },
                        {
                            "name": lift.name,
                            "sets": 1,
                            "reps": 12,
                            "rest_seconds": 65,
                            "notes": "Finish strong",
                        },
                    ],
                }
            ],
        }
        await db_session.commit()

    async def check_workout(reps):
        [url] = findall(
            f'href="({copy}/workouts/[a-f0-9-]+)"', (await client.get(copy)).text
        )
        html = compact_html((await client.get(url)).text)
        assert "Warm up first" in html
        assert findall(r'href="/discover/exercises/([a-f0-9-]+)"', html) == [
            lift.id,
            other.id,
            lift.id,
        ]
        assert html.index(">Heavy<") < html.index(">or<") < html.index(">Easy<")
        assert findall(r">([0-9]+)</p><p[^>]*>(sets?|reps)</p>", html) == [
            ("3", "sets"),
            (str(reps), "reps"),
            ("2", "sets"),
            ("8", "reps"),
            ("1", "set"),
            ("12", "reps"),
        ]
        assert html.index(">Easy<") < html.index(">Finish strong<")
        assert "65s" in html
        return url

    await publish(1, 5)
    copy = (await client.post(follow_url(community_listing))).headers["location"]
    original = await check_workout(5)
    await publish(2, 6)
    assert await check_workout(5) == original
    assert (await client.post(f"{copy}/archive")).status_code == 303
    review = await client.post(f"{copy}/restore")
    assert "Intervals · Supplementary" in compact_html(review.text)
    adopted = await client.post(
        review_action(review), data={**review_fields(review), "choice": "adopt"}
    )
    assert adopted.headers["location"] == copy
    assert await check_workout(6) != original
    assert "Supplementary Workouts" in (await client.get(copy)).text


async def test_failed_adoption_preserves_plan_and_allows_exact_retry(
    client,
    db_session,
    request_database,
    fail_commit,
    follower,
    community_listing,
    workout_with_exercise,
    race_posts,
):
    copy = (await client.post(follow_url(community_listing))).headers["location"]
    program_id = copy.split("/")[-1]
    owner = follower.id
    [old] = findall(
        f'href="{copy}/workouts/([a-f0-9-]+)"', (await client.get(copy)).text
    )
    history = (await client.post(f"{copy}/workouts/{old}/start")).headers["location"]
    assert (await client.post(f"{history}/finish")).status_code == 303
    private = await client.post(f"{copy}/workouts", data={"name": "Private day"})
    added = private.headers["location"].split("/")[-1]
    schedule = {"Monday": old, "Friday": added}
    assert (await client.post(f"{copy}/schedule", data=schedule)).status_code == 303
    assert (await client.post(f"{copy}/archive")).status_code == 303
    runs = select(ProgramRun).where(ProgramRun.program_id == program_id)
    [ended] = await db_session.scalars(runs)
    assert ended.is_closed and ended.ended_at is not None
    ended_id, ended_at = ended.id, ended.ended_at
    original_exercise = workout_with_exercise["exercise"].id
    community_listing.revision = 2
    community_listing.snapshot = {
        **community_listing.snapshot,
        "name": "New edition",
        "workouts": [
            {
                "name": "New day",
                "exercises": [
                    {
                        "name": workout_with_exercise["exercise"].name,
                        "sets": 4,
                        "reps": 9,
                        "alternatives": [
                            {"name": "Missing Exercise", "sets": 3, "reps": 5}
                        ],
                    }
                ],
            }
        ],
    }
    await db_session.commit()
    review = await client.post(f"{copy}/restore")
    assert "Monday · Intervals" in review.text
    assert "Friday · Private day" in review.text
    assert "4 sets × 9 reps" in review.text
    assert "Missing Exercise · 3 sets × 5 reps" in review.text
    action = review_action(review)
    adopt = {**review_fields(review), "choice": "adopt"}
    rejected = await client.post(action, data=adopt)
    assert rejected.status_code == 409
    assert "Missing Exercise" in rejected.text

    async def assert_original_plan():
        async with request_database() as reader:
            saved = await ProgramRepository(reader).get_by_id(program_id, owner)
            assert saved.is_archived and saved.name == "Mixed Plan"
            assert saved.schedule == schedule
            assert saved.source_revision == 1
            assert [(w.id, w.is_archived) for w in saved.workouts] == [
                (old, False),
                (added, False),
            ]
            [prior] = (await reader.scalars(runs)).all()
            assert (prior.id, prior.ended_at, prior.is_closed) == (
                ended_id,
                ended_at,
                True,
            )

    await assert_original_plan()
    missing = Exercise(name="Missing Exercise", category=ExerciseCategory.STRENGTH)
    db_session.add(missing)
    await db_session.commit()
    with fail_commit():
        await client.post(action, data=adopt)
    await assert_original_plan()
    first, retry = await race_posts(action, action, first_data=adopt, second_data=adopt)
    assert first.headers["location"] == retry.headers["location"] == copy
    async with request_database() as reader:
        saved = await ProgramRepository(reader).get_by_id(program_id, owner)
        assert saved.source_revision == 2 and saved.name == "New edition"
        assert saved.schedule == {}
        assert {w.id for w in saved.workouts if w.is_archived} == {old, added}
        [current] = saved.available_workouts
        assert current.name == "New day"
        assert [
            (e.position, e.option_index, e.exercise_id, e.sets, e.reps)
            for e in current.exercises
        ] == [(1, 0, original_exercise, 4, 9), (1, 1, missing.id, 3, 5)]
        assert saved.current_run.started_on is None
        assert set(await reader.scalars(runs.with_only_columns(ProgramRun.id))) == {
            ended_id,
            saved.current_run.id,
        }
        session = await reader.get(WorkoutSession, history.split("/")[-1])
        assert (session.program_run_id, session.workout_id) == (ended_id, old)
    assert "Intervals" in (await client.get(history)).text


async def test_review_rechecks_schedule_before_adoption(
    client, db_session, request_database, follower, community_listing
):
    copy = (await client.post(follow_url(community_listing))).headers["location"]
    program_id = copy.split("/")[-1]
    plan = await ProgramRepository(db_session).get_by_id(program_id, follower.id)
    workout_id = plan.workouts[0].id
    plan.schedule = {"Monday": workout_id}
    await db_session.commit()
    assert (await client.post(f"{copy}/archive")).status_code == 303
    community_listing.revision = 2
    await db_session.commit()
    restore = f"{copy}/restore"
    review = await client.post(restore)
    assert "Monday · Intervals" in review.text

    async with request_database() as writer:
        updated = await writer.get(Program, program_id)
        updated.schedule = {"Tuesday": workout_id, "Friday": workout_id}
        await writer.commit()

    stale = await client.post(
        restore, data={**review_fields(review), "choice": "adopt"}
    )
    assert stale.status_code == 409
    assert "Tuesday · Intervals" in stale.text
    assert "Friday · Intervals" in stale.text
    assert "Monday · Intervals" not in stale.text
    assert review_action(stale) == review_action(review)
    async with request_database() as reader:
        saved = await reader.get(Program, program_id)
        assert saved.is_archived and saved.source_revision == 1
        [run] = await reader.scalars(
            select(ProgramRun).where(ProgramRun.program_id == program_id)
        )
        assert run.is_closed and run.id in review_action(review)
        assert saved.schedule == {"Tuesday": workout_id, "Friday": workout_id}


async def test_restart_review_cannot_apply_to_a_later_run(
    client, db_session, follower, community_listing
):
    copy = (await client.post(follow_url(community_listing))).headers["location"]
    assert (await client.post(f"{copy}/archive")).status_code == 303
    community_listing.revision = 2
    await db_session.commit()
    review = await client.post(f"{copy}/restore")
    action = review_action(review)
    assert (await client.post(action, data={"choice": "keep"})).status_code == 303
    assert (await client.post(f"{copy}/archive")).status_code == 303
    for choice in ("keep", "adopt"):
        stale = await client.post(
            action, data={**review_fields(review), "choice": choice}
        )
        assert stale.status_code == 409
        assert "archived Run has changed" in stale.text
    current = await client.post(f"{copy}/restore")
    assert "Review revision 2" in current.text
    assert review_action(current) != action
    stale = await client.post(
        review_action(current), data={**review_fields(review), "choice": "adopt"}
    )
    assert stale.status_code == 409
    assert "Review revision 2" in stale.text


async def test_missing_listing_rejects_preview_and_catalog_actions(client):
    preview = "/discover/programs/missing"
    assert (await client.get(preview)).status_code == 404
    for action in ("save", "unsave", "follow"):
        assert (await client.post(f"{preview}/{action}")).status_code == 404


async def withdraw_after_preview(client, observer, community_listing):
    preview = f"/discover/programs/{community_listing.id}"
    assert (await client.get(preview)).status_code == 200
    async with AsyncSession(observer) as author:
        listing = await author.get(CommunityProgram, community_listing.id)
        listing.withdrawn = True
        await author.commit()
    return preview


@pytest.mark.parametrize("action", ["preview", "save", "follow"])
async def test_public_actions_recheck_withdrawal_after_preview(
    client, observer, follower, community_listing, action
):
    preview = await withdraw_after_preview(client, observer, community_listing)
    blocked = (
        await client.get(preview)
        if action == "preview"
        else await client.post(f"{preview}/{action}")
    )
    assert blocked.status_code == 404
    assert "Intervals" not in blocked.text
    assert preview not in (await client.get("/discover/programs")).text
    assert "Mixed Plan" not in (await client.get("/programs/saved")).text
    assert "Mixed Plan" not in (await client.get("/programs/published")).text
    assert "Mixed Plan" not in (await client.get("/programs")).text


@pytest.mark.parametrize("management", ["published", "publish"])
async def test_author_can_review_a_withdrawn_listing(
    client, observer, community_listing, management
):
    preview = await withdraw_after_preview(client, observer, community_listing)
    publish = f"/programs/{community_listing.source_program_id}/publish"
    if management == "published":
        published = await client.get("/programs/published")
        assert "Withdrawn" in published.text
        assert "Review and republish" in published.text
        assert publish in published.text
        assert preview not in published.text
    else:
        assert "Republish Program" in (await client.get(publish)).text


async def test_withdrawal_blocks_preview_confirmation_but_allows_personal_restore(
    client, db_session, observer, follower, community_listing
):
    copy = (await client.post(follow_url(community_listing))).headers["location"]
    private = await client.post(
        f"{copy}/workouts", data={"name": "Private day", "notes": "Slow tempo"}
    )
    schedule = {"Friday": private.headers["location"].split("/")[-1]}
    assert (await client.post(f"{copy}/schedule", data=schedule)).status_code == 303
    assert (await client.post(f"{copy}/archive")).status_code == 303
    restore = f"{copy}/restore"
    community_listing.revision = 2
    await db_session.commit()
    review = await client.post(restore, data={"listing_id": community_listing.id})
    assert review.status_code == 200
    assert "Review revision 2" in review.text

    community_listing.revision = 3
    await db_session.commit()
    stale = await client.post(
        restore, data={**review_fields(review), "choice": "adopt"}
    )
    assert stale.status_code == 409
    assert "Review revision 3" in stale.text
    personal = await client.post(restore)
    assert "Review revision 3" in personal.text

    async with AsyncSession(observer) as author:
        listing = await author.get(CommunityProgram, community_listing.id)
        listing.withdrawn = True
        await author.commit()
    for choice in ("keep", "adopt"):
        result = await client.post(
            restore, data={**review_fields(stale), "choice": choice}
        )
        assert result.status_code == 404
    assert copy in (await client.get("/programs/archived")).text
    kept = await client.post(
        review_action(personal), data={**review_fields(personal), "choice": "keep"}
    )
    assert kept.headers["location"] == copy
    assert "Slow tempo" in (await client.get(copy)).text
    async with AsyncSession(observer) as reader:
        saved = await reader.get(Program, copy.split("/")[-1])
        assert saved.schedule == schedule
        assert saved.source_revision == 1


async def test_preview_scopes_matching_listing_ids_by_source(
    client, db_session, follower, listing, community_listing
):
    copy = (await client.post(follow_url(community_listing))).headers["location"]
    assert (await client.post(f"{copy}/archive")).status_code == 303
    listing.id = community_listing.id
    await db_session.commit()
    official_preview = f"/discover/programs/{listing.id}"
    assert copy not in (await client.get(official_preview)).text
    restore = f"{copy}/restore"
    rejected = await client.post(restore, data={"listing_id": listing.id})
    assert rejected.status_code == 404
    assert (await client.post(restore)).status_code == 303
    followed = await client.post(f"{official_preview}/follow")
    assert followed.headers["location"] != copy
    assert "Mixed Plan" in (await client.get(followed.headers["location"])).text


async def test_failed_follow_leaves_no_program_and_can_be_retried(
    client, db_session, listing
):
    published = listing.workouts
    listing.workouts = [
        *published,
        {"name": "Unavailable", "exercises": [{"name": "Missing Exercise"}]},
    ]
    await db_session.commit()
    rejected = await client.post(follow_url(listing))
    assert rejected.status_code == 409
    assert "Missing Exercise" in rejected.text
    assert "Mixed Plan" not in (await client.get("/programs")).text
    assert (await db_session.scalars(select(Program))).all() == []
    listing.workouts = published
    await db_session.commit()
    assert (await client.post(follow_url(listing))).status_code == 303


@pytest.mark.parametrize("official_alias_taken", [False, True])
async def test_follow_resolves_cardio_when_the_published_name_is_taken(
    client, listing, official_alias_taken, db_session, user
):
    names = ["Treadmill Walking"]
    if official_alias_taken:
        names.append("Treadmill Walking (Official)")
    # Existing shared contributions can still occupy both catalog names.
    for name in names:
        db_session.add(
            Exercise(
                name=name,
                created_by=user.id,
                category=ExerciseCategory.STRENGTH,
                equipment=Equipment.BARBELL,
            )
        )
    await db_session.commit()
    followed = await client.post(follow_url(listing))
    assert followed.status_code == 303
    copy = followed.headers["location"]
    detail = await client.get(copy)
    workout, _ = findall(f'href="({copy}/workouts/[a-f0-9-]+)"', detail.text)
    started = await client.post(f"{workout}/start")
    assert started.status_code == 303
    session_url = started.headers["location"]
    active = await client.get(session_url)
    assert active.text.count(f'data-cardio-url="{session_url}/cardio/') == 2
    assert "Treadmill Walking" in active.text and "(Official)" not in active.text
    assert "0.3 km" in active.text
    assert "4%" in active.text


async def test_two_accounts_reuse_the_official_exercise_without_changing_the_custom_one(
    client, db_session, listing, user, login_as
):
    other = User(google_id="second", email="second@example.test")
    db_session.add(other)
    exercises = ExerciseRepository(db_session)
    walking = {
        "name": "Treadmill Walking",
        "exercise_type": ExerciseType.CARDIO,
        "activity_type": ActivityType.TREADMILL,
        "equipment": Equipment.MACHINE,
        "muscles": [],
    }
    custom_id = await exercises.create(
        {**walking, "description": "My uphill walk"}, user_id=user.id
    )
    official_id = await exercises.create(
        {
            **walking,
            "name": "Treadmill Walking (Official)",
            "supported_measurements": ["incline"],
        },
        user_id=None,
    )
    await db_session.commit()

    for follower in (user, other):
        client.cookies.clear()
        login_as(client, follower.id)
        followed = await client.post(follow_url(listing))
        assert followed.status_code == 303
        copy_id = followed.headers["location"].split("/")[-1]
        copy = await ProgramRepository(db_session).get_by_id(copy_id, follower.id)
        _, first, second = copy.workouts[0].exercises
        assert first.exercise_id == second.exercise_id == official_id

    custom = await exercises.get_by_id(custom_id, user.id)
    assert custom.name == "Treadmill Walking"
    assert custom.created_by == user.id
    assert custom.description == "My uphill walk"


async def test_concurrent_follow_opens_one_copy(client, listing, race_posts):
    first, second = await race_posts(follow_url(listing), follow_url(listing))
    assert first.status_code == second.status_code == 303
    assert first.headers["location"] == second.headers["location"]
    content = (await client.get("/programs")).text
    assert len(findall(r"<h2[^>]*>\s*Mixed Plan\s*<", content)) == 1


@pytest.mark.parametrize("restore_first", [False, True])
async def test_follow_restore_race_keeps_archive(
    client, listing, race_posts, restore_first
):
    copy = (await client.post(follow_url(listing))).headers["location"]
    assert (await client.post(f"{copy}/archive")).status_code == 303
    restore = f"{copy}/restore"
    follow = follow_url(listing)
    if restore_first:
        restored, followed = await race_posts(restore, follow)
        assert restored.status_code == followed.status_code == 303
        assert followed.headers["location"] == copy
        assert "Mixed Plan" not in (await client.get("/programs/archived")).text
    else:
        followed, restored = await race_posts(follow, restore)
        assert followed.status_code == 303
        assert followed.headers["location"] != copy
        assert restored.status_code == 409
        assert "Mixed Plan" in (await client.get("/programs/archived")).text
    content = (await client.get("/programs")).text
    assert len(findall(r"<h2[^>]*>\s*Mixed Plan\s*<", content)) == 1


async def test_followed_workout_and_runs_keep_prescription_and_history(
    client, db_session, listing
):

    copy = (await client.post(follow_url(listing))).headers["location"]
    detail = await client.get(copy)
    assert "6 weeks" in detail.text
    assert "Increase effort when ready." in detail.text
    workouts = compact_html(detail.text).split('id="program-workouts"', 1)[1]
    assert findall(r"<h3>(.*?)</h3>", workouts) == ["Intervals", "Recovery"]
    workout, recovery = findall(f'href="({copy}/workouts/[a-f0-9-]+)"', detail.text)
    plan = await client.get(workout)
    for value in (
        "Warm up first.",
        "0.3 km",
        "4%",
        "75",
        "First interval",
        "Second interval",
    ):
        assert value in plan.text
    assert plan.text.index("First interval") < plan.text.index("Second interval")
    assert (await client.post(f"{recovery}/archive")).status_code == 303

    start = await client.post(f"{workout}/start")
    assert start.status_code == 303
    history = start.headers["location"]
    assert "First interval" in (await client.get(history)).text
    assert (await client.post(f"{copy}/archive")).status_code == 409
    assert (await client.post(f"{history}/finish")).status_code == 303
    assert (await client.post(f"{copy}/archive")).status_code == 303
    assert (await client.get(history)).status_code == 200
    assert (await client.post(f"{copy}/restore")).status_code == 303
    assert recovery not in (await client.get(copy)).text
    assert recovery in (await client.get(f"{copy}/workouts/archived")).text

    program_id = copy.rsplit("/", 1)[-1]
    runs = list(
        await db_session.scalars(
            select(ProgramRun).where(ProgramRun.program_id == program_id)
        )
    )
    historical = next(run for run in runs if run.is_closed)
    current = next(run for run in runs if not run.is_closed)
    assert historical.started_on is not None
    assert current.started_on is None
    session = await db_session.get(WorkoutSession, history.rsplit("/", 1)[-1])
    assert session.program_run_id == historical.id
    assert session.prescription[1]["measurement_units"]["distance"] == "km"
    assert (
        session.prescription[1]["workout_exercise_id"]
        != session.prescription[2]["workout_exercise_id"]
    )

    assert (await client.post(f"{copy}/archive")).status_code == 303
    listing.revision = 2
    listing.progression = "Updated guidance."
    await db_session.commit()
    fresh = (await client.post(follow_url(listing))).headers["location"]
    assert fresh != copy
    assert "Intervals" not in (await client.get("/workouts")).text
    assert "Updated guidance." in (await client.get(fresh)).text
    assert "Increase effort when ready." in (await client.get(copy)).text
    assert (await client.get(history)).status_code == 200
    original = await db_session.get(Program, program_id)
    replacement = await db_session.get(Program, fresh.rsplit("/", 1)[-1])
    assert original.is_archived and original.source_revision == 1
    assert replacement.source_revision == 2
    assert replacement.source_listing_id == original.source_listing_id == listing.id

    assert (await client.post(f"{fresh}/archive")).status_code == 303
    preview = await client.get(f"/discover/programs/{listing.id}")
    assert f'action="{fresh}/restore?ended_run=' in preview.text
    assert f'action="{copy}/restore?ended_run=' in preview.text
    assert (await client.post(f"{fresh}/restore")).status_code == 303
    assert (await client.post(f"{copy}/restore")).status_code == 409
    assert (await client.get(history)).status_code == 200


async def test_discover_matches_each_position_and_follow_keeps_options(
    client, db_session, listing
):
    workout = listing.workouts[0]
    press, walk, _ = workout["exercises"]
    listing.workouts = [
        {
            **workout,
            "exercises": [
                {
                    **press,
                    "alternatives": [
                        {
                            **press,
                            "name": "Barbell Bench Press",
                            "sets": 3,
                            "notes": "Slow press",
                        }
                    ],
                },
                walk,
            ],
        }
    ]
    await db_session.commit()
    discover = "/discover/programs?equipment=barbell"
    assert listing.name not in (await client.get(discover)).text
    assert listing.name in (await client.get(discover + "&equipment=machine")).text
    preview = await client.get(f"/discover/programs/{listing.id}")
    assert "Slow press" in preview.text
    assert "3 × 8 reps" in " ".join(preview.text.split())
    copy = (await client.post(follow_url(listing))).headers["location"]
    detail = await client.get(copy)
    workout_url = findall(f'href="({copy}/workouts/[a-f0-9-]+)"', detail.text)[0]
    copied = await client.get(workout_url)
    assert "Slow press" in copied.text
    assert copied.text.count("data-workout-position=") == 2
    assert copied.text.count("workout-choice-divider") == 1

    started = await client.post(f"{workout_url}/start")
    assert started.status_code == 303
    session_id = started.headers["location"].rsplit("/", 1)[-1]
    session = await db_session.get(WorkoutSession, session_id)
    (options,) = session.pending_choices.values()
    assert [
        (row["position"], row["name"], row["sets"], row["notes"]) for row in options
    ] == [
        (1, "Dumbbell Bench Press", 1, None),
        (1, "Barbell Bench Press", 3, "Slow press"),
    ]
    (interval,) = session.prescription
    assert interval["position"] == 2
    assert interval["targets"] == {"duration": 120, "distance": 0.3, "incline": 4}
    assert interval["measurement_units"]["distance"] == "km"


async def test_weekday_assignments_are_private_to_each_copy(
    client, db_session, listing, user, login_as, workout_with_exercise
):
    async def follow():
        copy = (await client.post(follow_url(listing))).headers["location"]
        detail = await client.get(copy)
        first, second = findall(f'href="{copy}/workouts/([a-f0-9-]+)"', detail.text)
        assert "Clear schedule" not in detail.text
        return copy, first, second

    copy, first, second = await follow()
    url = f"{copy}/schedule"
    other = workout_with_exercise["workout"]
    assert (await client.post(url, data={"Monday": other.id})).status_code == 422
    assert (await client.post(url, data={"Monday": second})).status_code == 303
    assert (await client.post(url, data={"Monday": first})).status_code == 303
    assert "Clear schedule" in (await client.get(copy)).text
    person = User(
        google_id="second",
        name="Second",
        email="second@example.test",
        email_verified=True,
    )
    db_session.add(person)
    await db_session.commit()
    client.cookies.clear()
    login_as(client, person.id)
    preview = await client.get(f"/discover/programs/{listing.id}")
    assert preview.status_code == 200
    assert first not in preview.text
    assert "Weekly schedule" not in preview.text
    fresh, _, _ = await follow()
    assert (
        await client.post(f"{fresh}/schedule", data={"Thursday": first})
    ).status_code == 422
    assert (await client.post(url)).status_code == 404
    client.cookies.clear()
    login_as(client, user.id)
    assert "Clear schedule" in (await client.get(copy)).text
    assert (await client.post(f"{copy}/workouts/{first}/archive")).status_code == 303
    assert (await client.post(url, data={"Monday": first})).status_code == 422
    assert f'value="{first}"' not in (await client.get(copy)).text


async def compare_update(client, listing, copy):
    preview = await client.get(f"/discover/programs/{listing.id}")
    assert preview.status_code == 200
    assert (await client.post(f"{copy}/archive")).status_code == 303
    review = await client.post(f"{copy}/restore")
    assert review.status_code == 200
    private = review.text.split("Your private edits")[1]
    edits, adoption = private.split("What adopting would change in your plan")
    return publication_changes(preview.text, review.text), edits, adoption


async def test_missing_revision_keeps_adoption_comparison_available(
    client, db_session, follower, catalog_listing
):
    listing = catalog_listing
    copy = (await client.post(follow_url(listing))).headers["location"]
    listing.revision = 2
    listing.name = "Next edition"
    if isinstance(listing, CommunityProgram):
        listing.snapshot = {**listing.snapshot, "name": listing.name}
    await db_session.commit()

    changes, edits, adoption = await compare_update(client, listing, copy)
    assert changes == ["Earlier revision unavailable"]
    assert "Earlier revision unavailable" in edits
    assert "Added:" not in edits
    assert "Removed: Name: Mixed Plan" in adoption
    assert "Added: Name: Next edition" in adoption


async def test_recovered_history_requires_fresh_adoption_review(
    client, db_session, follower, community_listing
):
    listing = community_listing
    copy = (await client.post(follow_url(listing))).headers["location"]
    original = listing.snapshot
    listing.revision = 2
    listing.name = "Next edition"
    listing.snapshot = {**original, "name": listing.name}
    await db_session.commit()
    assert (await client.post(f"{copy}/archive")).status_code == 303
    review = await client.post(f"{copy}/restore")
    assert "Earlier revision unavailable" in review.text
    token = compact_html(review.text).split('name="review" value="')[1].split('"')[0]

    listing.revisions = [{"revision": 1, "snapshot": original}]
    await db_session.commit()
    result = await client.post(
        f"{copy}/restore", data={"choice": "adopt", "review": token}
    )
    assert result.status_code == 409
    assert "Removed: Name: Mixed Plan" in result.text.split("Your private edits")[0]
    assert "Restore Program" in (await client.get(copy)).text


async def test_partial_revision_distinguishes_empty_workouts_from_missing_goals(
    client, db_session, follower, community_listing
):
    listing = community_listing
    latest = listing.snapshot
    listing.snapshot = {**latest, "workouts": []}
    await db_session.commit()
    copy = (await client.post(follow_url(listing))).headers["location"]

    listing.revisions = [{"revision": 1, "snapshot": listing.snapshot}]
    listing.snapshot = {**latest, "rest_days": 0}
    listing.revision = 2
    await db_session.commit()
    changes, _, _ = await compare_update(client, listing, copy)
    assert "Added: Workout 1 · Intervals" in changes
    assert "Training goals: Earlier value unavailable" in changes
    assert "Recommended rest days: Earlier value unavailable" in changes
    assert not any("Added: Recommended rest days" in line for line in changes)


@pytest.mark.parametrize("with_snapshot", [True, False])
async def test_partial_revision_uses_saved_plan_details(
    client, db_session, follower, community_listing, with_snapshot
):
    listing = community_listing
    copy = (await client.post(follow_url(listing))).headers["location"]
    prior = {
        "revision": 1,
        "name": "Mixed Plan",
        "description": "Build a base",
        "duration_weeks": 6,
    }
    if with_snapshot:
        prior["snapshot"] = {"workouts": listing.snapshot["workouts"]}
    listing.revisions = [prior]
    listing.revision = 2
    listing.name = "Next edition"
    listing.description = ""
    listing.duration_weeks = 8
    listing.snapshot = {
        **listing.snapshot,
        "name": listing.name,
        "description": "",
        "duration_weeks": 8,
    }
    await db_session.commit()

    changes, edits, _ = await compare_update(client, listing, copy)
    assert "Removed: Name: Mixed Plan" in changes
    assert "Added: Name: Next edition" in changes
    assert "Removed: Description: Build a base" in changes
    assert "Removed: Duration in weeks: 6" in changes
    assert "Added: Duration in weeks: 8" in changes
    assert ("Earlier Workout sequence unavailable" in changes) == (not with_snapshot)
    assert "Name:" not in edits
    assert "Description:" not in edits
    assert "Duration in weeks:" not in edits
    await db_session.refresh(listing)
    assert listing.revisions == [prior]


async def test_partial_revision_distinguishes_blank_and_missing_plan_values(
    client, db_session, follower, community_listing
):
    listing = community_listing
    listing.description = ""
    listing.snapshot = {**listing.snapshot, "description": "", "progression": ""}
    await db_session.commit()
    copy = (await client.post(follow_url(listing))).headers["location"]

    listing.revisions = [
        {
            "revision": 1,
            "snapshot": listing.snapshot,
            "description": "Older listing text",
            "display_name": listing.display_name,
            "goals": listing.goals,
            "experience": listing.experience,
            "weekly_frequency": listing.weekly_frequency,
        }
    ]
    listing.snapshot = {**listing.snapshot, "rest_days": None}
    listing.revision = 2
    await db_session.commit()

    changes, _, _ = await compare_update(client, listing, copy)
    assert changes == ["Recommended rest days: Earlier value unavailable"]


async def test_legacy_optional_fields_and_mixed_equipment(
    client, db_session, catalog_listing
):
    listing = catalog_listing
    workouts = [
        {
            "name": "Presses",
            "exercises": [
                {
                    "name": "Dumbbell Bench Press",
                    "sets": 2,
                    "reps": 8,
                    "alternatives": [
                        {
                            "name": "Barbell Bench Press",
                            "sets": 3,
                            "reps": 6,
                            "equipment": "machine",
                        },
                        {"name": "Custom press", "sets": 4, "reps": 5},
                    ],
                },
                {"name": "Barbell Curl", "equipment": None, "sets": 1, "reps": 4},
            ],
        }
    ]
    if isinstance(listing, OfficialProgram):
        listing.workouts = workouts
        source = "official"
    else:
        listing.snapshot = {**listing.snapshot, "workouts": workouts}
        source = "community"
    await db_session.commit()
    discover = f"/discover/programs?source={source}&equipment="
    assert listing.name in (await client.get(discover + "dumbbell")).text
    assert listing.name in (await client.get(discover + "machine")).text
    assert listing.name not in (await client.get(discover + "barbell")).text
    preview = await client.get(f"/discover/programs/{listing.id}")
    assert "2 × 8 reps" in " ".join(preview.text.split())
    assert "s rest" not in preview.text
    workout = exercise_text(
        compact_html(preview.text)
        .split('aria-label="Workout sequence">', 1)[1]
        .split("</ol>", 1)[0]
    )
    assert workout.startswith("Workout 01")
    assert "None" not in workout


async def test_verified_requirements_per_option(client, db_session, catalog_listing):
    listing = catalog_listing
    workouts = [
        {
            "name": "Training",
            "exercises": [
                {
                    "name": "Pull-Up",
                    "sets": 1,
                    "reps": 1,
                    "alternatives": [
                        {"name": "Barbell Bench Press", "equipment": "machine"},
                        {"name": "Unverified custom", "equipment": None},
                        {
                            "name": "Custom intervals",
                            "activity_type": "treadmill",
                            "requirements": [],
                        },
                        {
                            "name": "Custom hills",
                            "activity_type": "treadmill",
                            "equipment": "machine",
                            "requirements": ["elliptical"],
                        },
                        {
                            "name": "Custom sprints",
                            "activity_type": "treadmill",
                            "requirements": ["treadmill"],
                        },
                        {
                            "name": " Dumbbell   step-up ",
                            "equipment": "dumbbell",
                            "requirements": ["dumbbell", "bench"],
                        },
                        {"name": "pull-up"},
                        {
                            "name": "pull-up",
                            "equipment": "bodyweight",
                            "requirements": [],
                        },
                        {
                            "name": "Custom squat",
                            "equipment": "bodyweight",
                            "requirements": [],
                        },
                        {"name": "Push-Up", "requirements": None},
                        {"name": "Custom lift", "requirements": ["unknown_item"]},
                        {
                            "name": "Dumbbell Pullover",
                            "equipment": "dumbbell",
                            "requirements": ["dumbbell"],
                        },
                    ],
                }
            ],
        }
    ]
    official = isinstance(listing, OfficialProgram)
    if official:
        listing.workouts = workouts
    else:
        listing.snapshot = {**listing.snapshot, "workouts": workouts}
    await db_session.commit()
    preview = await client.get(f"/discover/programs/{listing.id}")
    assert ("Pull-up bar" in preview.text) == official
    assert preview.text.count("Requirements unknown") == (10 if official else 11)
    assert preview.text.count("Treadmill") == 1
    assert preview.text.count("No extra equipment") == 1


async def test_setup_filters_require_one_verified_option_at_every_position(
    client, db_session, catalog_listing
):
    listing = catalog_listing
    pull = {"name": "Pull-Up", "equipment": "bodyweight"}
    custom = {
        "name": "Custom lift",
        "equipment": "dumbbell",
        "requirements": ["dumbbell", "bench"],
    }
    bar = {
        "name": "Custom press",
        "equipment": "barbell",
        "requirements": ["barbell", "plates", "rack"],
    }
    unknown = {"name": "Unverified", "equipment": "bodyweight"}
    squat = {"name": "Custom squat", "equipment": "bodyweight", "requirements": []}

    async def publish(first, second):
        workouts = [
            {"name": "A", "exercises": [first]},
            {"name": "B", "exercises": [second]},
        ]
        if isinstance(listing, OfficialProgram):
            listing.workouts = workouts
        else:
            listing.snapshot = {**listing.snapshot, "workouts": workouts}
        await db_session.commit()

    async def matches(setup):
        response = await client.get(f"/discover/programs?setup={setup}")
        return f"/discover/programs/{listing.id}?" in response.text

    await publish(pull, squat)
    assert not await matches("barbell")
    assert not await matches("dumbbell")
    await publish(custom, bar)
    assert not await matches("barbell")
    assert not await matches("dumbbell")
    await publish({**pull, "alternatives": [bar, custom]}, unknown)
    assert not await matches("barbell")
    await publish({**pull, "alternatives": [bar, custom]}, squat)
    assert await matches("barbell")
    assert await matches("dumbbell")
    assert not await matches("barbell&equipment=dumbbell&equipment=bodyweight")
    assert not await matches("barbell&search=nonexistent")

    band = {
        "name": "Anchored row",
        "equipment": "resistance_band",
        "requirements": ["resistance_band", "band_anchor"],
    }
    rope = {
        "name": "Rope curl",
        "equipment": "cable",
        "requirements": ["cable", "rope_attachment"],
    }
    machine = {
        "name": "Machine curl",
        "equipment": "machine",
        "requirements": ["leg_curl"],
    }
    for unavailable in (pull, unknown, rope):
        await publish(unavailable, squat)
        for setup in ("bodyweight", "resistance_bands", "full_gym"):
            assert not await matches(setup)

    await publish({**pull, "alternatives": [band, machine]}, squat)
    assert not await matches("bodyweight")
    assert await matches("resistance_bands")
    assert await matches("full_gym")
    assert not await matches("resistance_bands&equipment=bodyweight")
    assert not await matches("full_gym&equipment=bodyweight")
    await publish({**pull, "alternatives": [band, machine, squat]}, squat)
    for setup in ("bodyweight", "resistance_bands", "full_gym"):
        assert await matches(setup + "&equipment=bodyweight")
    await publish(
        {**machine, "alternatives": [squat]}, {**band, "alternatives": [squat]}
    )
    assert not await matches("bodyweight&equipment=machine&equipment=resistance_band")


def selected_setup(page):
    options = page.text.partition('<select name="setup"')[2].partition("</select>")[0]
    return findall(r'<option\s+value="([^"]*)"\s+selected', options)


async def test_setup_is_private_to_a_personal_program(
    client, catalog_listing, follower, community_listing, login_as
):
    follower_id = follower.id
    url = f"/discover/programs/{catalog_listing.id}"

    assert selected_setup(await client.get(url + "?setup=dumbbell")) == ["dumbbell"]
    copy = (await client.post(url + "/follow", data={"setup": "barbell"})).headers[
        "location"
    ]
    assert selected_setup(await client.get(copy)) == ["barbell"]
    assert (
        await client.post(copy + "/setup", data={"setup": "wrong"})
    ).status_code == 422
    assert (
        await client.post(copy + "/setup", data={"setup": "dumbbell"})
    ).status_code == 303
    await client.post(url + "/follow", data={"setup": "barbell"})
    assert selected_setup(await client.get(copy)) == ["dumbbell"]
    client.cookies.clear()
    login_as(client, community_listing.author_id)
    assert (
        await client.post(copy + "/setup", data={"setup": "barbell"})
    ).status_code == 404
    assert not selected_setup(await client.get(url))
    client.cookies.clear()
    login_as(client, follower_id)
    assert (await client.post(copy + "/setup", data={"setup": ""})).status_code == 303
    assert selected_setup(await client.get(copy)) == [""]


@pytest.mark.parametrize(
    "setup,choice,gear",
    [
        ("bodyweight", "Floor press", "No extra equipment"),
        ("resistance_bands", "Anchored press", "Suitable band anchor"),
        ("full_gym", "Cable press", "Cable station"),
    ],
)
@pytest.mark.parametrize("existing", [False, True])
async def test_setup_uses_reviewed_options_in_new_and_existing_copies(
    client, db_session, catalog_listing, setup, choice, gear, existing
):
    options = []
    exercises = []
    for name, category, items in [
        ("Pull-Up", Equipment.BODYWEIGHT, ["pull_up_bar"]),
        ("Unknown press", Equipment.BODYWEIGHT, None),
        ("Rope press", Equipment.CABLE, ["cable", "rope_attachment"]),
        ("Cable press", Equipment.CABLE, ["cable"]),
        (
            "Anchored press",
            Equipment.RESISTANCE_BAND,
            ["resistance_band", "band_anchor"],
        ),
        ("Floor press", Equipment.BODYWEIGHT, []),
    ]:
        exercises.append(
            Exercise(
                name=name,
                category=ExerciseCategory.STRENGTH,
                equipment=category,
                requirements=items,
                muscles=[],
            )
        )
        options.append(
            dict(
                name=name,
                equipment=category.value,
                requirements=items,
                sets=1,
                reps=8,
            )
        )
    db_session.add_all(exercises)
    if isinstance(catalog_listing, OfficialProgram):
        from app.services.exercise_revisions import reviewed_exercise

        await db_session.flush()
        for option, exercise in zip(options, exercises, strict=True):
            option["exercise"] = reviewed_exercise(exercise)
    position = {**options[0], "alternatives": options[1:]}
    workouts = [{"name": "Training", "exercises": [position]}]
    listing = catalog_listing
    if isinstance(listing, OfficialProgram):
        listing.workouts = workouts
    else:
        listing.snapshot = {**listing.snapshot, "workouts": workouts}
    await db_session.commit()
    url = f"/discover/programs/{listing.id}"
    preview = await client.get(url + "?setup=" + setup)
    assert gear in preview.text
    assert "Pull-up bar" in preview.text
    assert "Rope attachment" in preview.text
    assert "Requirements unknown" in preview.text
    assert selected_setup(preview) == [setup]
    data = {} if existing else {"setup": setup}
    response = await client.post(url + "/follow", data=data)
    assert response.status_code == 303, response.text
    copy = response.headers["location"]

    exercises[1].requirements = []
    exercises[2].requirements = ["cable"]
    await db_session.commit()
    if existing:
        assert (
            await client.post(copy + "/setup", data={"setup": setup})
        ).status_code == 303
    workout = await single_workout_url(client, copy)
    copied = await client.get(workout)
    assert gear in copied.text
    assert "Pull-up bar" in copied.text
    assert "Rope attachment" in copied.text
    assert "Requirements unknown" in copied.text
    active = await client.post(workout + "/start", follow_redirects=True)
    assert f">{choice}</a>" in compact_html(active.text)


async def test_community_setup_uses_published_requirements_when_catalog_changes(
    client, db_session, community_listing, follower, workout_with_exercise
):
    listing = community_listing
    original = workout_with_exercise["exercise"]
    original.requirements = ["barbell", "plates", "step"]
    legacy = Exercise(
        name="Legacy lift",
        category=original.category,
        equipment=original.equipment,
        requirements=["barbell", "plates"],
    )
    db_session.add(legacy)
    position = {
        "name": legacy.name,
        "sets": 3,
        "reps": 4,
        "alternatives": [
            {
                "name": original.name,
                "sets": 1,
                "reps": 8,
                "equipment": "barbell",
                "requirements": ["barbell", "plates"],
            }
        ],
    }
    listing.snapshot = {
        **listing.snapshot,
        "workouts": [{"name": "Training", "exercises": [position]}],
    }
    await db_session.commit()
    assert listing.name in (await client.get("/discover/programs?setup=barbell")).text
    copy = (await client.post(follow_url(listing), data={"setup": "barbell"})).headers[
        "location"
    ]
    workout = findall(
        f'href="({copy}/workouts/[a-f0-9-]+)"', (await client.get(copy)).text
    )[0]
    active = await client.post(workout + "/start", follow_redirects=True)
    assert active.text.count("data-set-url=") == 1
    assert "Legacy lift" in active.text


async def single_workout_url(client, copy):
    (url,) = findall(
        f'href="({copy}/workouts/[a-f0-9-]+)"', (await client.get(copy)).text
    )
    return url


async def test_publication_keeps_reviewed_exercise_after_rename(
    client, db_session, follower, workout_with_exercise, login_as
):
    from tests.test_community_publication import publication_data_with_preview_digest

    source = workout_with_exercise
    lift = source["exercise"]
    lift.instructions = "Pause on the box."
    original = lift.name
    await db_session.commit()
    login_as(client, source["program"].user_id)
    url = f"/programs/{source['program'].id}/publish"
    preview = await client.get(url)
    assert "Pause on the box." in preview.text
    result = await client.post(
        url, data=publication_data_with_preview_digest(preview.text)
    )
    assert result.status_code == 303
    listing = await db_session.scalar(select(CommunityProgram))
    lift.name = "Renamed exercise"
    lift.instructions = "Changed cue"
    await db_session.commit()
    client.cookies.clear()
    login_as(client, follower.id)
    public = await client.get(f"/discover/programs/{listing.id}")
    assert "Pause on the box." in public.text
    copy = (await client.post(follow_url(listing))).headers["location"]
    workout = await single_workout_url(client, copy)
    detail = (await client.get(workout)).text
    assert f"/exercises/{lift.id}" in detail
    assert original in detail and "Pause on the box." in detail
    assert "Changed cue" not in detail


async def test_legacy_choice_ignores_private_decoy_and_rejects_ambiguous_names(
    client, db_session, follower, community_listing, workout_with_exercise
):
    lift = workout_with_exercise["exercise"]
    decoy = Exercise(
        name=lift.name,
        is_shared=False,
        instructions="Secret cue",
        created_by=community_listing.author_id,
    )
    db_session.add(decoy)
    await db_session.commit()
    assert (await client.get(f"/exercises/{decoy.id}")).status_code == 404
    copy = (await client.post(follow_url(community_listing))).headers["location"]
    workout = await single_workout_url(client, copy)
    detail = (await client.get(workout)).text
    assert f"/exercises/{lift.id}" in detail and "Secret cue" not in detail
    assert (await client.post(copy + "/archive")).status_code == 303
    db_session.add(Exercise(name=lift.name.upper()))
    community_listing.revision += 1
    await db_session.commit()
    review = await client.post(copy + "/restore")
    rejected = await client.post(
        review_action(review), data={**review_fields(review), "choice": "adopt"}
    )
    assert rejected.status_code == 409
    assert "Secret cue" not in rejected.text
    assert workout in (await client.get(copy)).text


async def test_restart_and_adoption_keep_reviewed_alternatives_and_records(
    client, db_session, catalog_listing
):
    from app.services.exercise_revisions import reviewed_exercise

    press = Exercise(
        name="Floor press", instructions="Pause at the bottom.", muscles=[]
    )
    row = Exercise(name="Row", instructions="Lead with elbows.", muscles=[])
    db_session.add_all([press, row])
    await db_session.flush()

    async def publish(revision):
        choices = [
            {
                "name": lift.name,
                "exercise": reviewed_exercise(lift),
                "sets": 1,
                "reps": 5 + revision,
            }
            for lift in (press, row)
        ]
        choices[0]["alternatives"] = [choices.pop()]
        workouts = [{"name": "Training", "exercises": choices}]
        catalog_listing.revision = revision
        if isinstance(catalog_listing, OfficialProgram):
            catalog_listing.workouts = workouts
        else:
            catalog_listing.snapshot = {
                **catalog_listing.snapshot,
                "workouts": workouts,
            }
        await db_session.commit()

    async def workout():
        url = await single_workout_url(client, copy)
        return (await client.get(url)).text

    async def perform(weight):
        url = await single_workout_url(client, copy)
        session = (await client.post(url + "/start")).headers["location"]
        option = findall(
            r'name="option_id"\s+value="([^"]+)"', (await client.get(session)).text
        )[0]
        chosen = await client.post(
            session + "/choose", data={"option_id": option}, follow_redirects=True
        )
        (set_url,) = findall(r'data-set-url="([^"]+)"', chosen.text)
        assert (
            await client.post(
                set_url + "/log", data={"weight_kg": weight, "reps_completed": 6}
            )
        ).status_code == 200
        assert (await client.post(session + "/finish")).status_code == 303
        return session

    await publish(1)
    press.name = "Renamed press"
    press.instructions = "Lower slowly."
    await db_session.commit()
    copy = (await client.post(follow_url(catalog_listing))).headers["location"]
    before = await workout()
    assert "Floor press" in before and "Pause at the bottom." in before
    assert "Lead with elbows." in before
    assert "Requirements unknown" in before
    old_session = await perform(40)
    assert (await client.post(copy + "/archive")).status_code == 303
    assert (await client.post(copy + "/restore")).status_code == 303
    assert "Pause at the bottom." in await workout()
    await publish(2)
    assert (await client.post(copy + "/archive")).status_code == 303
    review = await client.post(copy + "/restore")
    assert "Renamed press" in review.text and "Lower slowly." in review.text
    action = review_action(review)
    form = {**review_fields(review), "choice": "adopt"}
    row.exercise_type = ExerciseType.CARDIO
    row.activity_type = ActivityType.RUNNING
    await db_session.commit()
    assert (await client.post(action, data=form)).status_code == 409
    assert "Pause at the bottom." in await workout()
    row.exercise_type = ExerciseType.STRENGTH
    row.activity_type = None
    await db_session.commit()
    assert (await client.post(action, data=form)).headers["location"] == copy
    after = await workout()
    assert "Lower slowly." in after and "Pause at the bottom." not in after
    assert findall(r'href="/discover/exercises/([a-f0-9-]+)"', after) == [
        press.id,
        row.id,
    ]
    new_session = await perform(45)
    assert "previous best 40 kg" in " ".join(
        (await client.get(new_session)).text.split()
    )
    history = (await client.get(old_session)).text
    assert "Floor press" in history and "Renamed press" not in history


@pytest.mark.parametrize("activity", ["swimming", None, "cycling"])
async def test_legacy_cardio_cannot_bind_to_wrong_activity_or_measurement(
    client, db_session, follower, community_listing, workout_with_exercise, activity
):
    lift = workout_with_exercise["exercise"]
    lift.exercise_type = ExerciseType.CARDIO
    lift.activity_type = ActivityType.CYCLING
    community_listing.snapshot = {
        **community_listing.snapshot,
        "workouts": [
            {
                "name": "Swim",
                "exercises": [
                    {
                        "name": lift.name,
                        "activity_type": activity,
                        "targets": {"distance": 100},
                        "measurement_units": {"distance": "m"},
                    }
                ],
            }
        ],
    }
    await db_session.commit()
    assert (await client.post(follow_url(community_listing))).status_code == 409


async def test_official_follow_rejects_two_compatible_seed_rows(
    client, db_session, listing
):
    for name in ("Treadmill Walking", "Treadmill Walking (Official)"):
        db_session.add(
            Exercise(
                name=name,
                exercise_type=ExerciseType.CARDIO,
                activity_type=ActivityType.TREADMILL,
                equipment=Equipment.MACHINE,
            )
        )
    await db_session.commit()
    assert (await client.post(follow_url(listing))).status_code == 409


async def test_edit_copied_swim_keeps_reviewed_units(client, db_session, listing, user):
    listing.workouts = [
        {
            "name": "Pool",
            "exercises": [{"name": "Swimming", "targets": {"duration": 60}}],
        }
    ]
    await db_session.commit()
    copy = (await client.post(follow_url(listing))).headers["location"]
    workout = await single_workout_url(client, copy)
    program = await ProgramRepository(db_session).get_by_id(
        copy.split("/")[-1], user.id
    )
    row = program.workouts[0].exercises[0]
    swim = await db_session.get(Exercise, row.exercise_id)
    swim.activity_type = ActivityType.CYCLING
    await db_session.commit()
    response = await client.post(
        workout + "/exercises",
        data={
            "edit_id": row.id,
            "exercise_id": row.exercise_id,
            "duration": "1:00",
            "distance": "500",
        },
    )
    assert response.status_code == 303
    assert "Distance 500 m" in compact_html((await client.get(copy + "/publish")).text)


@pytest.mark.parametrize("equipment", ["dumbbell", "barbell", None])
async def test_legacy_equipment_and_case_survive_community_follow(
    client, db_session, follower, community_listing, workout_with_exercise, equipment
):
    lift = workout_with_exercise["exercise"]
    label = lift.name.upper()
    option = {"name": label, "equipment": equipment, "sets": 1, "reps": 5}
    community_listing.snapshot = {
        **community_listing.snapshot,
        "workouts": [{"name": "Day", "exercises": [option]}],
    }
    await db_session.commit()
    response = await client.post(follow_url(community_listing))
    if equipment == "dumbbell":
        assert response.status_code == 409
        return
    workout = await single_workout_url(client, response.headers["location"])
    detail = (await client.get(workout)).text
    assert label in detail and f"/exercises/{lift.id}" in detail


@pytest.mark.parametrize("change", ["requirements", "description", "author"])
async def test_review_shows_changed_alternative_requirements(
    client, db_session, follower, community_listing, change
):
    from app.services.community_revisions import capture_revision
    from app.services.exercise_revisions import reviewed_exercise

    press = Exercise(name="Floor press", muscles=[])
    if change == "author":
        press.public_author = "Coach A"
        press.source_id = "source-a"
    db_session.add(press)
    await db_session.flush()
    details = reviewed_exercise(press)

    def snapshot(requirements):
        alternative = {
            "name": press.name,
            "exercise": details,
            "requirements": requirements,
            "sets": 2,
            "reps": 5,
        }
        primary = {
            "name": "Regression Exercise",
            "sets": 2,
            "reps": 5,
            "alternatives": [alternative],
        }
        return {
            **community_listing.snapshot,
            "workouts": [{"name": "Day", "exercises": [primary]}],
        }

    community_listing.snapshot = snapshot(None)
    await db_session.commit()
    copy = (await client.post(follow_url(community_listing))).headers["location"]
    community_listing.revisions = [capture_revision(community_listing)]
    community_listing.revision = 2
    if change == "author":
        replacement = Exercise(
            name=press.name, muscles=[], source_id="source-b", public_author="Coach B"
        )
        db_session.add(replacement)
        await db_session.flush()
        details = reviewed_exercise(replacement)
        community_listing.snapshot = snapshot(None)
    elif change == "description":
        press.description = "Press from the floor"
        details = reviewed_exercise(press)
        community_listing.snapshot = snapshot(None)
    else:
        community_listing.snapshot = snapshot(["bench"])
    await db_session.commit()
    changes, _, adoption = await compare_update(client, community_listing, copy)
    if change == "author":
        for action, author in [("Removed", "Coach A"), ("Added", "Coach B")]:
            line = f"{action}: Workout 1 · Day · 1 alternative 1 · Floor press · By {author}"
            assert any(line in change_line for change_line in changes)
            assert line in adoption
        return
    if change == "description":
        assert any("Description: Press from the floor" in line for line in changes)
        assert "Description: Press from the floor" in adoption
        return
    assert [line for line in changes if "alternative" in line] == [
        "Removed: Workout 1 · Day · 1 alternative 1 · Floor press · 2 sets × 5 reps · Together · Requirements unknown",
        "Added: Workout 1 · Day · 1 alternative 1 · Floor press · 2 sets × 5 reps · Together · Adjustable bench",
    ]
    assert "Adjustable bench" in adoption and "Requirements unknown" in adoption


async def test_republish_legacy_machine_with_unknown_requirements(
    client, db_session, follower, community_listing, workout_with_exercise
):
    from tests.test_community_publication import publication_data_with_preview_digest

    lift = workout_with_exercise["exercise"]
    lift.equipment = None
    cable = Exercise(
        name="Rope curl",
        category=lift.category,
        equipment=Equipment.CABLE,
        requirements=["cable"],
    )
    db_session.add(cable)
    option = {
        "name": lift.name,
        "equipment": "machine",
        "sets": 1,
        "reps": 5,
        "alternatives": [
            {
                "name": cable.name,
                "equipment": "cable",
                "requirements": ["cable", "rope_attachment"],
                "sets": 2,
                "reps": 6,
            }
        ],
    }
    community_listing.snapshot = {
        **community_listing.snapshot,
        "workouts": [{"name": "Day", "exercises": [option]}],
    }
    await db_session.commit()
    copy = (await client.post(follow_url(community_listing))).headers["location"]
    url = copy + "/publish"
    form = publication_data_with_preview_digest((await client.get(url)).text)
    assert (await client.post(url, data=form)).status_code == 303
    listing = await db_session.scalar(
        select(CommunityProgram).where(CommunityProgram.author_id == follower.id)
    )
    saved = listing.snapshot["workouts"][0]["exercises"][0]
    assert saved["equipment"] == saved["exercise"]["equipment"] == "machine"
    assert saved["requirements"] is None
    url = f"/discover/programs/{listing.id}"
    assert "Rope attachment" in (await client.get(url)).text
    assert url not in (await client.get("/discover/programs?setup=full_gym")).text


async def test_legacy_follow_rejects_unicode_casefold_collision(
    client, db_session, follower, community_listing
):
    db_session.add_all([Exercise(name="Straße"), Exercise(name="STRASSE")])
    option = {"name": "STRASSE", "sets": 1, "reps": 5}
    community_listing.snapshot = {
        **community_listing.snapshot,
        "workouts": [{"name": "Day", "exercises": [option]}],
    }
    await db_session.commit()
    assert (await client.post(follow_url(community_listing))).status_code == 409


async def test_save_and_copy_workout_preserves_order_targets_and_private_edits(
    client, listing
):
    original = (await client.post(follow_url(listing))).headers["location"]
    workout = findall(
        f'href="({original}/workouts/[a-f0-9-]+)"', (await client.get(original)).text
    )[0]
    await client.post(
        workout + "/edit",
        data={"name": "Shared lift", "notes": "Warm up first.", "cover": "3"},
    )
    source = (await client.post(workout + "/save")).headers["location"]
    assert source in (await client.get("/workouts")).text
    copies = []
    for title in ("Weekends", "Travel"):
        program = (await client.post("/programs", data={"name": title})).headers[
            "location"
        ]
        assert (
            source.split("/")[-1] in (await client.get(program + "/workouts/new")).text
        )
        placement = (
            await client.post(
                program + "/workouts/copy", data={"source_id": source.split("/")[-1]}
            )
        ).headers["location"]
        copies.append(placement)
        page = (await client.get(placement)).text
        assert "var(--cover-3)" in page
        assert source in page and "Warm up first." in page
        assert (
            page.index("Dumbbell Bench Press")
            < page.index("First interval")
            < page.index("Second interval")
        )
        assert "0.3 km" in page and "4%" in page
    assert (
        await client.post(
            copies[0] + "/edit",
            data={"name": "Local change", "role": "supplementary", "cover": "1"},
        )
    ).status_code == 303
    assert "var(--cover-1)" in (await client.get(copies[0])).text
    assert "Local change" in (await client.get(copies[0])).text
    assert 'value="supplementary" selected' in compact_html(
        (await client.get(copies[0])).text
    )
    assert 'value="regular" selected' in compact_html(
        (await client.get(copies[1])).text
    )
    assert 'name="role"' not in (await client.get(source)).text
    assert (
        await client.post(source + "/edit", data={"name": "Test", "role": "regular"})
    ).status_code == 422
    for other in (workout, source, copies[1]):
        assert "var(--cover-3)" in (await client.get(other)).text
        assert "Local change" not in (await client.get(other)).text
    await client.post(source + "/archive")
    assert (
        await client.post(
            program + "/workouts/copy", data={"source_id": source.split("/")[-1]}
        )
    ).status_code == 409
    assert "First interval" in (await client.get(copies[1])).text


async def test_reviewed_bodyweight_hold_keeps_its_setup(
    client, db_session, community_listing
):
    option = {
        "name": "Leg Extension Hold",
        "equipment": "bodyweight",
        "requirements": [],
        "sets": 1,
        "seconds": 30,
    }
    community_listing.snapshot = {
        **community_listing.snapshot,
        "workouts": [{"name": "Training", "exercises": [option]}],
    }
    await db_session.commit()
    url = f"/discover/programs/{community_listing.id}"
    assert "No extra equipment" in (await client.get(url)).text
    discover = await client.get("/discover/programs?setup=bodyweight")
    assert url + "?" in discover.text


async def test_reserved_choice_reuses_bound_id_after_rename(
    client, db_session, listing, user
):
    from app.tendon_workouts_v1 import listings

    _, knee = next(listings())
    listing.workouts = knee["workouts"]
    db_session.add(
        Exercise(
            id="original",
            official_key="Wall Sit",
            name="Seated wall hold",
            strength_unit="seconds",
            equipment=Equipment.BODYWEIGHT,
        )
    )
    await db_session.commit()
    followed = await client.post(follow_url(listing))
    assert followed.status_code == 303
    copy = await ProgramRepository(db_session).get_by_id(
        followed.headers["location"].split("/")[-1], user.id
    )
    choice = next(
        row for row in copy.workouts[0].exercises if row.prescribed_name == "Wall Sit"
    )
    assert choice.exercise_id == "original"
    assert choice.reviewed_exercise["id"] == "original"
    assert choice.seconds == 30
    assert "original" in (await client.get("/discover/exercises?isometric=true")).text


async def test_follow_original_official_name_after_correction(
    client, db_session, listing, user, monkeypatch
):
    from app.exercise_catalog import DEFAULT_EXERCISES_BY_NAME, DEFAULT_EXERCISES_BY_ID
    from app.services.official_exercises import seed_exercises

    name = "Dumbbell Bench Press"
    original = DEFAULT_EXERCISES_BY_NAME[name]
    corrected = dict(original, name="Flat Dumbbell Press", requirements=["dumbbell"])
    monkeypatch.delitem(DEFAULT_EXERCISES_BY_NAME, name)
    monkeypatch.setitem(DEFAULT_EXERCISES_BY_NAME, corrected["name"], corrected)
    monkeypatch.setitem(DEFAULT_EXERCISES_BY_ID, original["id"], corrected)
    db_session.add(Exercise(id="local", official_key=name, name=name))
    await db_session.commit()
    await seed_exercises(db_session, [corrected])
    await db_session.commit()

    followed = await client.post(follow_url(listing))
    assert followed.status_code == 303
    copy = await ProgramRepository(db_session).get_by_id(
        followed.headers["location"].split("/")[-1], user.id
    )
    choice = copy.workouts[0].exercises[0]
    assert choice.exercise_id == "local"
    assert choice.prescribed_name == name
    assert choice.published_equipment["requirements"] == ["bench", "dumbbell"]
    assert await db_session.get(Exercise, original["id"]) is None
