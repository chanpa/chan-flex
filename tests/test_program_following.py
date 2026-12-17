from re import findall

import pytest
from sqlalchemy import select

from app.db.models import (
    CommunityProgram,
    OfficialProgram,
    Program,
    ProgramRun,
    User,
    WorkoutSession,
)
from app.db.models.exercise import ActivityType, Equipment, ExerciseType
from app.repositories.exercise_repo import ExerciseRepository
from app.repositories.program_repo import ProgramRepository


@pytest.fixture
def db_session(file_db_session):
    return file_db_session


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
    return f"/programs/discover/{listing.id}/follow"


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


async def test_preview_restores_the_selected_archived_copy(
    client, catalog_listing, two_archived_copies
):
    url = f"/programs/discover/{catalog_listing.id}"
    (older, monday, history), (newer, friday, _) = two_archived_copies
    preview = (await client.get(url)).text
    assert "Start fresh" in preview
    for copy in (older, newer):
        assert f'href="{copy}"' in preview
        assert f'action="{copy}/restore"' in preview

    assert f'name="listing_id" value="{catalog_listing.id}"' in " ".join(
        preview.split()
    )
    form = {"listing_id": catalog_listing.id}
    for _ in range(2):
        restored = await client.post(f"{older}/restore", data=form)
        assert restored.headers["location"] == older
    assert (await client.post(f"{newer}/restore", data=form)).status_code == 409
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
    preview = await client.get(f"/programs/discover/{catalog_listing.id}")
    assert "Start fresh" in preview.text
    follow = follow_url(catalog_listing)
    fresh = (await client.post(follow)).headers["location"]
    assert (await client.post(follow)).headers["location"] == fresh
    assert (await client.get("/programs")).text.count("Mixed Plan") == 1
    detail = (await client.get(fresh)).text
    assert "New edition" in detail
    assert "Clear schedule" not in detail and "Private day" not in detail
    past = (await client.get("/programs?archived=true")).text
    for copy, _, history in two_archived_copies:
        assert copy != fresh and copy in past
        assert "Private day" in (await client.get(copy)).text
        assert "Intervals" in (await client.get(history)).text


async def test_withdrawal_blocks_preview_confirmation_but_allows_personal_restore(
    client, db_session, follower, community_listing
):
    def review_fields(response):
        return dict(
            findall(r'name="(listing_id|review)"\s+value="([^"]+)"', response.text)
        )

    copy = (await client.post(follow_url(community_listing))).headers["location"]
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

    community_listing.withdrawn = True
    await db_session.commit()
    for choice in ("keep", "adopt"):
        result = await client.post(
            restore, data={**review_fields(stale), "choice": choice}
        )
        assert result.status_code == 404
    assert copy in (await client.get("/programs?archived=true")).text
    kept = await client.post(
        restore, data={**review_fields(personal), "choice": "keep"}
    )
    assert kept.headers["location"] == copy


async def test_preview_scopes_matching_listing_ids_by_source(
    client, db_session, follower, listing, community_listing
):
    copy = (await client.post(follow_url(community_listing))).headers["location"]
    assert (await client.post(f"{copy}/archive")).status_code == 303
    listing.id = community_listing.id
    await db_session.commit()
    official_preview = f"/programs/discover/{listing.id}"
    assert copy not in (await client.get(official_preview)).text
    restore = f"{copy}/restore"
    rejected = await client.post(restore, data={"listing_id": listing.id})
    assert rejected.status_code == 404
    assert (await client.post(restore)).status_code == 303
    followed = await client.post(follow_url(listing))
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
    client, listing, official_alias_taken
):
    names = ["Treadmill Walking"]
    if official_alias_taken:
        names.append("Treadmill Walking (Official)")
    for name in names:
        collision = await client.post(
            "/exercises",
            data={
                "name": name,
                "exercise_type": "strength",
                "category": "strength",
                "equipment": "barbell",
                "muscles[0][muscle]": "chest",
                "muscles[0][role]": "primary",
            },
        )
        assert collision.status_code == 303
    followed = await client.post(follow_url(listing))
    if official_alias_taken:
        assert followed.status_code == 409
        assert "Treadmill Walking" in followed.text
        assert "Mixed Plan" not in (await client.get("/programs")).text
        return
    assert followed.status_code == 303
    copy = followed.headers["location"]
    detail = await client.get(copy)
    workout, _ = findall(f'href="({copy}/workouts/[a-f0-9-]+)"', detail.text)
    started = await client.post(f"{workout}/start")
    assert started.status_code == 303
    session_url = started.headers["location"]
    active = await client.get(session_url)
    assert active.text.count(f'data-cardio-url="{session_url}/cardio/') == 2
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

    custom = await exercises.get_by_id(custom_id)
    assert custom.name == "Treadmill Walking"
    assert custom.created_by == user.id
    assert custom.description == "My uphill walk"


async def test_concurrent_follow_opens_one_copy(client, listing, race_posts):
    first, second = await race_posts(follow_url(listing), follow_url(listing))
    assert first.status_code == second.status_code == 303
    assert first.headers["location"] == second.headers["location"]
    assert (await client.get("/programs")).text.count("Mixed Plan") == 1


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
        assert "Mixed Plan" not in (await client.get("/programs?archived=true")).text
    else:
        followed, restored = await race_posts(follow, restore)
        assert followed.status_code == 303
        assert followed.headers["location"] != copy
        assert restored.status_code == 409
        assert "Mixed Plan" in (await client.get("/programs?archived=true")).text
    assert (await client.get("/programs")).text.count("Mixed Plan") == 1


async def test_followed_workout_and_runs_keep_prescription_and_history(
    client, db_session, listing
):

    copy = (await client.post(follow_url(listing))).headers["location"]
    detail = await client.get(copy)
    assert "6 weeks" in detail.text
    assert "Increase effort when ready." in detail.text
    assert detail.text.index("Intervals") < detail.text.index("Recovery")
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
    assert "Recovery" not in (await client.get(copy)).text
    assert "Recovery" in (await client.get(f"{copy}?archived_workouts=true")).text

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
    assert "Updated guidance." in (await client.get(fresh)).text
    assert "Increase effort when ready." in (await client.get(copy)).text
    assert (await client.get(history)).status_code == 200
    original = await db_session.get(Program, program_id)
    replacement = await db_session.get(Program, fresh.rsplit("/", 1)[-1])
    assert original.is_archived and original.source_revision == 1
    assert replacement.source_revision == 2
    assert replacement.source_listing_id == original.source_listing_id == listing.id

    assert (await client.post(f"{fresh}/archive")).status_code == 303
    preview = await client.get(f"/programs/discover/{listing.id}")
    assert f'action="{fresh}/restore"' in preview.text
    assert f'action="{copy}/restore"' in preview.text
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
    discover = "/programs/discover?equipment=barbell"
    assert listing.name not in (await client.get(discover)).text
    assert listing.name in (await client.get(discover + "&equipment=machine")).text
    preview = await client.get(f"/programs/discover/{listing.id}")
    assert "Slow press" in preview.text
    assert "3 sets × 8 reps" in " ".join(preview.text.split())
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
    preview = await client.get(f"/programs/discover/{listing.id}")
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
