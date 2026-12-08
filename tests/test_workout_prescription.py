import re

import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import async_sessionmaker

from app.db.models import Exercise, SessionSet, User, Workout, WorkoutExercise
from app.db.models.exercise import Equipment, ExerciseCategory
from app.dependencies import get_db


def prescription(page):
    return [
        (int(position), name)
        for position, name in re.findall(
            r'>(\d+)</span\s*>.*?href="/exercises/[^"]+"[^>]*>([^<]+)</a',
            page.text,
            re.DOTALL,
        )
    ]


async def test_append_and_remove_keep_active_prescription_order(
    client, db_session, workout_with_exercise
):
    program = workout_with_exercise["program"]
    workout = workout_with_exercise["workout"]
    original = workout_with_exercise["workout_exercise"]
    original.position = 4
    second = Exercise(
        name="Second Movement",
        category=ExerciseCategory.STRENGTH,
        equipment=Equipment.BARBELL,
    )
    third = Exercise(
        name="Third Movement",
        category=ExerciseCategory.STRENGTH,
        equipment=Equipment.BARBELL,
    )
    db_session.add_all([second, third])
    await db_session.commit()
    workout_url = f"/programs/{program.id}/workouts/{workout.id}"
    delete_url = f"{workout_url}/exercises/{original.id}/delete"

    for movement_id in (second.id, third.id):
        added = await client.post(
            f"{workout_url}/exercises",
            data={"exercise_id": movement_id, "sets": 2, "reps": 8},
        )
        assert added.status_code == 303

    db_session.expire_all()
    page = await client.get(workout_url)
    assert prescription(page) == [
        (4, "Regression Exercise"),
        (5, "Second Movement"),
        (6, "Third Movement"),
    ]

    assert (await client.post(delete_url)).status_code == 303
    db_session.expire_all()
    page = await client.get(workout_url)
    assert prescription(page) == [(1, "Second Movement"), (2, "Third Movement")]
    assert (await client.post(delete_url)).status_code == 404


async def test_prescription_edits_respect_workout_and_owner(
    client, anonymous_client, db_session, workout_with_exercise, login_as
):
    program = workout_with_exercise["program"]
    workout = workout_with_exercise["workout"]
    original = workout_with_exercise["workout_exercise"]
    visitor = User(
        google_id="prescription-visitor",
        email="visitor@example.test",
        email_verified=True,
        name="Visitor",
    )
    sibling = Workout(program_id=program.id, name="Sibling Workout", day_number=2)
    db_session.add_all([visitor, sibling])
    await db_session.commit()
    workout_url = f"/programs/{program.id}/workouts/{workout.id}"
    sibling_url = f"/programs/{program.id}/workouts/{sibling.id}"
    delete_path = f"/exercises/{original.id}/delete"

    assert (await client.post(sibling_url + delete_path)).status_code == 404

    login_as(anonymous_client, visitor.id)
    assert (await anonymous_client.post(workout_url + delete_path)).status_code == 404
    add = await anonymous_client.post(
        f"{workout_url}/exercises",
        data={"exercise_id": original.exercise_id, "sets": 1, "reps": 5},
    )
    assert add.status_code == 404

    db_session.expire_all()
    assert prescription(await client.get(workout_url)) == [(1, "Regression Exercise")]
    assert prescription(await client.get(sibling_url)) == []


class TestPrescriptionRace:
    @pytest.fixture
    def db_session(self, file_db_session):
        return file_db_session

    @pytest.mark.parametrize("plan", ["program", "workout"])
    async def test_prescription_edits_recheck_archive_status(
        self, app, client, db_session, monkeypatch, workout_with_exercise, plan
    ):
        program_id = workout_with_exercise["program"].id
        workout_id = workout_with_exercise["workout"].id
        original_id = workout_with_exercise["workout_exercise"].id
        program_url = f"/programs/{program_id}"
        workout_url = f"{program_url}/workouts/{workout_id}"
        archive_url = program_url if plan == "program" else workout_url
        sessions = async_sessionmaker(db_session.bind, expire_on_commit=False)

        async def independent_db():
            async with sessions() as session:
                yield session

        with monkeypatch.context() as patch:
            patch.setitem(app.dependency_overrides, get_db, independent_db)
            assert (await client.post(f"{archive_url}/archive")).status_code == 303

        added = await client.post(f"{workout_url}/exercises", data={"sets": "invalid"})
        assert added.status_code == 409
        assert "Restore the plan before editing it." in added.text
        removed = await client.post(f"{workout_url}/exercises/{original_id}/delete")
        assert removed.status_code == 409

        async with sessions() as verification:
            persisted = await verification.scalars(
                select(WorkoutExercise.id).where(
                    WorkoutExercise.workout_id == workout_id
                )
            )
            assert persisted.all() == [original_id]

    @pytest.mark.parametrize("first", ["start", "append"])
    async def test_start_snapshots_prescription_in_commit_order(
        self, db_session, workout_with_exercise, race_posts, first
    ):
        program_id = workout_with_exercise["program"].id
        workout_id = workout_with_exercise["workout"].id
        original_id = workout_with_exercise["workout_exercise"].id
        exercise = Exercise(
            name="Second Movement",
            category=ExerciseCategory.STRENGTH,
            equipment=Equipment.BARBELL,
        )
        db_session.add(exercise)
        await db_session.commit()
        exercise_id = exercise.id

        workout_url = f"/programs/{program_id}/workouts/{workout_id}"
        start_url = f"{workout_url}/start"
        append_url = f"{workout_url}/exercises"
        append_data = {
            "exercise_id": exercise_id,
            "sets": 3,
            "reps": 5,
            "rest_seconds": 90,
            "notes": "Pause at the top",
        }
        if first == "start":
            started, appended = await race_posts(
                start_url, append_url, second_data=append_data
            )
        else:
            appended, started = await race_posts(
                append_url, start_url, first_data=append_data
            )

        assert started.status_code == 303
        assert appended.status_code == 303
        assert appended.headers["location"] == workout_url
        session_id = started.headers["location"].rsplit("/", 1)[1]
        async with async_sessionmaker(db_session.bind)() as verification:
            prescription = await verification.scalars(
                select(WorkoutExercise)
                .where(WorkoutExercise.workout_id == workout_id)
                .order_by(WorkoutExercise.position)
            )
            original, added = prescription.all()
            assert original.id == original_id
            assert added.exercise_id == exercise_id
            assert (added.position, added.sets, added.reps) == (2, 3, 5)
            assert (added.rest_seconds, added.notes) == (90, "Pause at the top")
            saved_sets = await verification.execute(
                select(SessionSet.workout_exercise_id, SessionSet.set_number).where(
                    SessionSet.session_id == session_id
                )
            )
            expected_sets = [(original_id, 1), (original_id, 2)]
            if first == "append":
                expected_sets.extend([(added.id, 1), (added.id, 2), (added.id, 3)])
            assert sorted(saved_sets.all()) == sorted(expected_sets)
