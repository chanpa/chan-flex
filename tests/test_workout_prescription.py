import re

import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import async_sessionmaker

from app.db.models import (
    Exercise,
    SessionSet,
    User,
    Workout,
    WorkoutExercise,
    WorkoutSession,
)
from app.db.models.exercise import (
    ActivityType,
    Equipment,
    ExerciseCategory,
    ExerciseType,
)
from app.dependencies import get_db
from tests.html_helpers import compact_html


def prescription(page):
    return [
        (int(position), name)
        for position, name in re.findall(
            r'>(\d+)</span\s*>.*?href="/discover/exercises/[^"]+"[^>]*>([^<]+)</a',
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
    original_id = original.id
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
    assert (
        await db_session.get(WorkoutExercise, original_id, populate_existing=True)
        is None
    )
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


async def test_missing_session_order_keeps_captured_positions_through_reorder_and_removal(
    client, db_session, workout_with_exercise
):
    strength = workout_with_exercise["workout_exercise"]
    workout = workout_with_exercise["workout"]
    strength.position = 2
    walk = WorkoutExercise(
        workout_id=workout.id,
        exercise=Exercise(
            name="Outdoor Walk",
            exercise_type=ExerciseType.CARDIO,
            activity_type=ActivityType.WALKING,
        ),
        position=1,
        sets=None,
        reps=None,
        targets={"duration": 600},
    )
    db_session.add(walk)
    await db_session.commit()
    url = f"/programs/{workout.program_id}/workouts/{workout.id}"
    started = await client.post(f"{url}/start")
    session_url = started.headers["location"]
    session = await db_session.get(WorkoutSession, session_url.rsplit("/", 1)[-1])
    original = session.prescription
    session.exercise_order = None
    await db_session.commit()
    assert (await client.post(f"{url}/exercises/{walk.id}/delete")).status_code == 303
    await db_session.refresh(walk)
    assert walk.is_archived
    assert prescription(await client.get(url)) == [(1, "Regression Exercise")]
    active = await client.get(session_url)
    assert re.findall(r'data-exercise-id="([^"]+)"', active.text) == [
        walk.id,
        strength.id,
    ]
    order = [strength.id, walk.id]
    reordered = await client.post(f"{session_url}/order", json={"exercise_ids": order})
    assert reordered.status_code == 200
    resumed = await client.get(session_url)
    assert re.findall(r'data-exercise-id="([^"]+)"', resumed.text) == order
    assert "10 min" in resumed.text
    assert 'aria-label="Time target"' in resumed.text
    assert 'max="600"' in resumed.text
    await db_session.refresh(session)
    assert session.prescription == original
    assert session.exercise_order == order


async def test_started_session_keeps_original_workout_prescription(
    client, db_session, workout_with_exercise
):
    program = workout_with_exercise["program"]
    workout = workout_with_exercise["workout"]
    original = workout_with_exercise["workout_exercise"]
    second_exercise = Exercise(
        name="Second Movement",
        category=ExerciseCategory.STRENGTH,
        equipment=Equipment.BARBELL,
    )
    db_session.add(second_exercise)
    await db_session.flush()
    second = WorkoutExercise(
        workout_id=workout.id,
        exercise_id=second_exercise.id,
        position=2,
        sets=3,
        reps=5,
        rest_seconds=90,
    )
    original.sets = 2
    original.reps = 8
    original.rest_seconds = 60
    db_session.add(second)
    await db_session.commit()

    workout_url = f"/programs/{program.id}/workouts/{workout.id}"
    started = await client.post(f"{workout_url}/start")
    assert started.status_code == 303
    session_url = started.headers["location"]
    session_id = session_url.rsplit("/", 1)[1]
    resumed = await client.post(f"{workout_url}/start")
    assert resumed.headers["location"] == session_url

    expected = [
        {
            "workout_exercise_id": original.id,
            "exercise_id": original.exercise_id,
            "is_shared": True,
            "name": "Regression Exercise",
            "position": 1,
            "sets": 2,
            "reps": 8,
            "rest_seconds": 60,
            "exercise_type": "strength",
            "activity_type": None,
            "supported_measurements": None,
            "measurement_units": None,
            "targets": None,
            "notes": original.notes,
        },
        {
            "workout_exercise_id": second.id,
            "exercise_id": second_exercise.id,
            "is_shared": True,
            "name": "Second Movement",
            "position": 2,
            "sets": 3,
            "reps": 5,
            "rest_seconds": 90,
            "exercise_type": "strength",
            "activity_type": None,
            "supported_measurements": None,
            "measurement_units": None,
            "targets": None,
            "notes": None,
        },
    ]
    session = await db_session.get(WorkoutSession, session_id)
    assert session.prescription == expected

    original.position = 2
    original.sets = 4
    original.reps = 12
    original.rest_seconds = 120
    second.position = 1
    second.sets = 1
    second.reps = 1
    second.rest_seconds = None
    await db_session.commit()

    reordered = await client.post(
        f"{session_url}/order",
        json={"exercise_ids": [second.id, original.id]},
    )
    assert reordered.status_code == 200
    session = await db_session.get(WorkoutSession, session_id)
    assert session.prescription == expected

    session_set = await db_session.scalar(
        select(SessionSet).where(SessionSet.session_id == session_id)
    )
    logged = await client.post(
        f"{session_url}/sets/{session_set.id}/log",
        data={"weight_kg": "40", "reps_completed": "8"},
    )
    assert logged.status_code == 200
    await db_session.refresh(session)
    assert session.prescription == expected

    finished = await client.post(f"{session_url}/finish")
    assert finished.status_code == 303
    archived = await client.post(f"{workout_url}/archive")
    assert archived.status_code == 303
    session = await db_session.get(WorkoutSession, session_id)
    assert session.prescription == expected

    deleted = await client.post(
        f"{session_url}/delete", data={"intent": "delete_finished"}
    )
    assert deleted.status_code == 303
    assert await db_session.get(WorkoutSession, session_id) is None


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
            saved_session = await verification.get(WorkoutSession, session_id)
            expected_prescription = [
                {
                    "workout_exercise_id": original_id,
                    "exercise_id": workout_with_exercise["exercise"].id,
                    "is_shared": True,
                    "name": "Regression Exercise",
                    "position": 1,
                    "sets": 2,
                    "reps": 8,
                    "rest_seconds": None,
                    "exercise_type": "strength",
                    "activity_type": None,
                    "supported_measurements": None,
                    "measurement_units": None,
                    "targets": None,
                    "notes": None,
                }
            ]
            if first == "append":
                expected_prescription.append(
                    {
                        "workout_exercise_id": added.id,
                        "exercise_id": exercise_id,
                        "is_shared": True,
                        "name": "Second Movement",
                        "position": 2,
                        "sets": 3,
                        "reps": 5,
                        "rest_seconds": 90,
                        "exercise_type": "strength",
                        "activity_type": None,
                        "supported_measurements": None,
                        "measurement_units": None,
                        "targets": None,
                        "notes": "Pause at the top",
                    }
                )
            assert saved_session.prescription == expected_prescription


async def test_prescribe_an_explicit_alternative(client, workout_with_exercise):
    row = workout_with_exercise["workout_exercise"]
    url = f"/programs/{workout_with_exercise['program'].id}/workouts/{row.workout_id}"
    data = {"exercise_id": row.exercise_id, "sets": 2, "reps": 8}
    assert (await client.post(f"{url}/exercises", data=data)).status_code == 303
    data["alternative_to"] = row.id
    assert (await client.post(f"{url}/exercises", data=data)).status_code == 303
    page = await client.get(url)
    assert [n for n, _ in prescription(page)] == [1, 1, 2]
    assert re.search(r">\s*or\s*<", page.text)


async def test_edit_alternative_validates_and_preserves_its_position(
    client, workout_with_exercise
):
    row = workout_with_exercise["workout_exercise"]
    url = f"/programs/{workout_with_exercise['program'].id}/workouts/{row.workout_id}"
    data = {
        "exercise_id": row.exercise_id,
        "sets": 2,
        "reps": 8,
        "alternative_to": row.id,
    }
    assert (await client.post(f"{url}/exercises", data=data)).status_code == 303
    edit_url = f"{url}?edit_id={row.id}"
    assert 'name="edit_id"' in (await client.get(edit_url)).text
    data.pop("alternative_to")
    data.update(edit_id=row.id, notes="Slow tempo", sets=0)
    invalid = await client.post(f"{url}/exercises", data=data)
    assert invalid.status_code == 422
    assert 'name="edit_id"' in invalid.text
    data["sets"] = 4
    assert (await client.post(f"{url}/exercises", data=data)).status_code == 303
    page = await client.get(url)
    assert "Slow tempo" in page.text
    assert [n for n, _ in prescription(page)] == [1, 1]


async def test_move_and_remove_keep_positions_together(client, workout_with_exercise):
    row = workout_with_exercise["workout_exercise"]
    url = f"/programs/{workout_with_exercise['program'].id}/workouts/{row.workout_id}"
    data = {"exercise_id": row.exercise_id}
    for anchor in (None, row.id, row.id):
        response = await client.post(
            f"{url}/exercises", data=dict(data, alternative_to=anchor)
        )
        assert response.status_code == 303
    assert (await client.get(f"{url}?alternative_to={row.id}")).status_code == 200
    path = f"{url}/exercises/{row.id}"
    assert (await client.post(f"{path}/move/down")).status_code == 303
    assert [n for n, _ in prescription(await client.get(url))] == [1, 2, 2, 2]
    assert (await client.post(f"{path}/delete")).status_code == 303
    assert [n for n, _ in prescription(await client.get(url))] == [1, 2, 2]


def strength_option(workout, name, position, index=0):
    return WorkoutExercise(
        workout_id=workout.id,
        exercise=Exercise(name=name, category=ExerciseCategory.STRENGTH),
        position=position,
        option_index=index,
        sets=3,
        reps=12,
    )


async def test_move_group_then_remove_each_option_after_start(
    client, db_session, workout_with_exercise
):
    workout = workout_with_exercise["workout"]
    first = workout_with_exercise["workout_exercise"]
    url = f"/programs/{workout.program_id}/workouts/{workout.id}"
    alternative = strength_option(workout, "Press", 1, 1)
    db_session.add_all(
        [
            alternative,
            strength_option(workout, "Squat", 2),
            strength_option(workout, "Row", 3),
        ]
    )
    await db_session.commit()
    first_url = f"{url}/exercises/{first.id}"
    alternative_id = alternative.id
    other_url = f"{url}/exercises/{alternative_id}"

    async def reload():
        db_session.expire_all()
        return prescription(await client.get(url))

    assert (await client.post(f"{other_url}/move/down")).status_code == 303
    assert await reload() == [
        (1, "Squat"),
        (2, "Regression Exercise"),
        (2, "Press"),
        (3, "Row"),
    ]
    session_url = (await client.post(f"{url}/start")).headers["location"]
    assert (await client.post(f"{first_url}/delete")).status_code == 303
    assert await reload() == [(1, "Squat"), (2, "Press"), (3, "Row")]
    assert (await client.post(f"{other_url}/delete")).status_code == 303
    assert await reload() == [(1, "Squat"), (2, "Row")]
    chosen = await client.post(
        f"{session_url}/choose", data={"option_id": alternative_id}
    )
    assert chosen.status_code == 303
    assert f'id="exercise-{alternative_id}"' in (await client.get(session_url)).text


async def test_replace_middle_option_after_start_keeps_original_history(
    client, db_session, workout_with_exercise
):
    workout = workout_with_exercise["workout"]
    url = f"/programs/{workout.program_id}/workouts/{workout.id}"
    original = strength_option(workout, "Overhead Press", 1, 1)
    last = strength_option(workout, "Bench Press", 1, 2)
    replacement = Exercise(name="Floor Press", category=ExerciseCategory.STRENGTH)
    db_session.add_all([original, last, replacement])
    await db_session.commit()
    original_id = original.id
    session_url = (await client.post(f"{url}/start")).headers["location"]
    edited = await client.post(
        f"{url}/exercises",
        data={
            "edit_id": original_id,
            "exercise_id": replacement.id,
            "sets": 4,
            "reps": 5,
        },
    )
    assert edited.status_code == 303
    db_session.expire_all()
    detail = await client.get(url)
    assert prescription(detail) == [
        (1, "Regression Exercise"),
        (1, "Floor Press"),
        (1, "Bench Press"),
    ]
    assert re.findall(
        r'data-strength-target="(?:sets|reps)"><p[^>]*>(\d+)</p>',
        compact_html(detail.text),
    ) == ["2", "8", "4", "5", "3", "12"]
    chosen = await client.post(f"{session_url}/choose", data={"option_id": original_id})
    assert chosen.status_code == 303
    active = await client.get(session_url)
    set_urls = re.findall(r'data-set-url="([^"]+)"', active.text)
    assert len(set_urls) == 3
    logged = await client.post(
        f"{set_urls[0]}/log", data={"reps_completed": 11, "notes": "Standing press"}
    )
    assert logged.status_code == 200
    assert (await client.post(f"{session_url}/finish")).status_code == 303
    db_session.expire_all()
    history = compact_html((await client.get(session_url)).text)
    assert "Standing press" in history
    assert "Overhead Press" in history
    assert "3 × 12" in history
    assert "Floor Press" not in history
    assert "4 × 5" not in history


async def test_resume_from_detail_needs_no_new_choice(client, workout_with_exercise):
    row = workout_with_exercise["workout_exercise"]
    url = f"/programs/{workout_with_exercise['program'].id}/workouts/{row.workout_id}"
    started = await client.post(f"{url}/start")
    assert started.status_code == 303
    data = {"exercise_id": row.exercise_id, "alternative_to": row.id}
    assert (await client.post(f"{url}/exercises", data=data)).status_code == 303
    detail = await client.get(url)
    assert 'name="choice"' not in detail.text
    assert (await client.post(f"{url}/start")).headers["location"] == started.headers[
        "location"
    ]


async def test_finished_session_keeps_name_and_progress_after_rename(
    client, db_session, workout_with_exercise
):
    from app.exercise_catalog import CORE_EXERCISES, catalog_rows
    from app.services.official_exercises import seed_exercises

    source = workout_with_exercise
    lift = source["exercise"]
    lift.official_key = "Barbell Bench Press"
    await db_session.commit()
    workout = f"/programs/{source['program'].id}/workouts/{source['workout'].id}"
    session = (await client.post(workout + "/start")).headers["location"]
    set_id = re.search('data-set-url="([^"]+)"', (await client.get(session)).text)[1]
    assert (
        await client.post(
            set_id + "/log", data={"weight_kg": "42", "reps_completed": "8"}
        )
    ).status_code == 200
    assert (await client.post(session + "/finish")).status_code == 303
    edited = source["workout_exercise"]
    edited.notes = "Use a close grip"
    edited.reps = 11
    await db_session.commit()
    active = (await client.post(workout + "/start")).headers["location"]
    await seed_exercises(
        db_session, catalog_rows([dict(CORE_EXERCISES[0], name="Corrected press")])
    )
    await db_session.commit()
    resumed = (await client.get(active)).raise_for_status().text
    assert "Regression Exercise" in resumed and 'data-suggestion="11"' in resumed
    await db_session.refresh(edited)
    assert edited.notes == "Use a close grip" and edited.reps == 11
    detail = (await client.get(session)).text
    assert "Regression Exercise" in detail
    progress = (await client.get(f"/progress/exercises?exercise_id={lift.id}")).text
    assert "Corrected press" in progress and "42" in progress
