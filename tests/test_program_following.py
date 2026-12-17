from re import findall

import pytest
from sqlalchemy import select

from app.db.models import OfficialProgram, Program, ProgramRun, User, WorkoutSession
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


def follow_url(listing):
    return f"/programs/discover/{listing.id}/follow"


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
