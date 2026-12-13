from datetime import datetime

import pytest

from app.db.models import (
    Exercise,
    Program,
    SessionSet,
    Workout,
    WorkoutExercise,
    WorkoutSession,
)
from app.db.models.exercise import Equipment, ExerciseCategory
from app.services.progress import ProgressService


async def _session(db_session, user, workout, finished_at, rows):
    session = WorkoutSession(
        user_id=user.id,
        workout_id=workout.id,
        started_at=finished_at.replace(hour=9),
        finished_at=finished_at,
    )
    db_session.add(session)
    await db_session.flush()
    db_session.add_all(
        [
            SessionSet(
                session_id=session.id,
                workout_exercise_id=workout_exercise.id,
                set_number=index,
                completed=completed,
                weight_kg=weight,
                reps_completed=reps,
            )
            for index, (workout_exercise, completed, weight, reps) in enumerate(rows, 1)
        ]
    )
    return session


@pytest.mark.asyncio
async def test_exercise_progress_combines_repeated_occurrences_per_session(
    db_session, user, workout_with_exercise
):
    exercise = workout_with_exercise["exercise"]
    workout = workout_with_exercise["workout"]
    first_occurrence = workout_with_exercise["workout_exercise"]
    repeated_occurrence = WorkoutExercise(
        workout_id=workout.id,
        exercise_id=exercise.id,
        position=2,
        sets=1,
        reps=5,
    )
    db_session.add(repeated_occurrence)
    await db_session.flush()
    session = await _session(
        db_session,
        user,
        workout,
        datetime(2026, 3, 10, 10),
        [
            (first_occurrence, True, 100, 1),
            (repeated_occurrence, True, 80, 5),
            (repeated_occurrence, True, 90, 10),
            (first_occurrence, True, 200, 11),
            (first_occurrence, True, 120, 2),
            (first_occurrence, False, 180, 11),
        ],
    )
    await db_session.commit()

    result = await ProgressService(db_session).get_exercise_progress(
        user.id,
        exercise_id=exercise.id,
        range_key="all",
        timezone_name="UTC",
        today=datetime(2026, 3, 10).date(),
    )

    assert result["exercise"].id == exercise.id
    assert result["session_count"] == 1
    assert result["best_weight"] == 200
    assert result["best_e1rm"] == pytest.approx(128)
    assert len(result["points"]) == 1
    point = result["points"][0]
    assert point["session_id"] == session.id
    assert point["date"] == datetime(2026, 3, 10).date()
    assert point["max_weight"] == 200
    assert point["max_reps"] == 11
    assert point["best_e1rm"] == pytest.approx(128)
    assert point["volume"] == 3840
    assert [
        (item["weight_kg"], item["reps"]) for item in result["points"][0]["sets"]
    ] == [(100, 1), (200, 11), (120, 2), (80, 5), (90, 10)]


@pytest.mark.asyncio
async def test_exercise_progress_keeps_zero_distinct_from_missing_and_filters_owner(
    db_session, user, workout_with_exercise
):
    exercise = workout_with_exercise["exercise"]
    workout = workout_with_exercise["workout"]
    occurrence = workout_with_exercise["workout_exercise"]
    await _session(
        db_session,
        user,
        workout,
        datetime(2026, 3, 10, 10),
        [(occurrence, True, 0, 8)],
    )
    await _session(
        db_session,
        user,
        workout,
        datetime(2026, 3, 11, 10),
        [(occurrence, True, None, 9)],
    )
    outsider = type(user)(
        google_id="other-progress-user", email="other-progress@example.test"
    )
    db_session.add(outsider)
    await db_session.flush()
    await _session(
        db_session,
        outsider,
        workout,
        datetime(2026, 3, 12, 10),
        [(occurrence, True, 200, 20)],
    )
    await db_session.commit()

    result = await ProgressService(db_session).get_exercise_progress(
        user.id,
        exercise_id=exercise.id,
        range_key="all",
        timezone_name="UTC",
        today=datetime(2026, 3, 12).date(),
    )

    assert result["session_count"] == 2
    assert result["points"][0]["max_weight"] == 0
    assert result["points"][0]["volume"] == 0
    assert result["points"][1]["max_weight"] is None
    assert result["points"][1]["volume"] is None
    assert result["best_weight"] == 0
    assert result["best_e1rm"] is None


@pytest.mark.asyncio
async def test_bodyweight_exercise_has_reps_without_estimated_one_rep_max(
    db_session, user, workout_with_exercise
):
    bodyweight = Exercise(
        name="Bodyweight Progress Exercise",
        category=ExerciseCategory.STRENGTH,
        equipment=Equipment.BODYWEIGHT,
    )
    program = workout_with_exercise["program"]
    workout = Workout(program_id=program.id, name="Bodyweight Day")
    db_session.add_all([bodyweight, workout])
    await db_session.flush()
    occurrence = WorkoutExercise(
        workout_id=workout.id,
        exercise_id=bodyweight.id,
        position=1,
        sets=1,
        reps=8,
    )
    db_session.add(occurrence)
    await db_session.flush()
    await _session(
        db_session,
        user,
        workout,
        datetime(2026, 3, 10, 10),
        [(occurrence, True, 10, 8)],
    )
    await db_session.commit()

    result = await ProgressService(db_session).get_exercise_progress(
        user.id,
        exercise_id=bodyweight.id,
        range_key="all",
        timezone_name="UTC",
        today=datetime(2026, 3, 10).date(),
    )

    assert result["default_metric"] == "reps"
    assert result["metrics"] == ["reps", "weight", "volume"]
    assert result["best_reps"] == 8
    assert result["best_weight"] == 10
    assert result["best_e1rm"] is None
    assert result["points"][0]["volume"] == 80


@pytest.mark.asyncio
async def test_exercise_progress_search_filters_archived_program_and_date_range(
    db_session, client, user, workout_with_exercise
):
    exercise = workout_with_exercise["exercise"]
    archived_program = workout_with_exercise["program"]
    archived_program.is_archived = True
    archived_workout = workout_with_exercise["workout"]
    archived_workout.is_archived = True
    archived_occurrence = workout_with_exercise["workout_exercise"]
    old_program = Program(user_id=user.id, name="Earlier Plan")
    db_session.add(old_program)
    await db_session.flush()
    old_workout = Workout(program_id=old_program.id, name="Earlier Day")
    db_session.add(old_workout)
    await db_session.flush()
    old_occurrence = WorkoutExercise(
        workout_id=old_workout.id,
        exercise_id=exercise.id,
        position=1,
    )
    db_session.add(old_occurrence)
    await db_session.flush()
    archived_session = await _session(
        db_session,
        user,
        archived_workout,
        datetime(2026, 3, 10, 10),
        [(archived_occurrence, True, 50, 5)],
    )
    await _session(
        db_session,
        user,
        old_workout,
        datetime(2026, 2, 10, 10),
        [(old_occurrence, True, 40, 4)],
    )
    await db_session.commit()

    result = await ProgressService(db_session).get_exercise_progress(
        user.id,
        exercise_id=exercise.id,
        query="Regression",
        program_id=archived_program.id,
        workout_id=archived_workout.id,
        range_key="custom",
        start_date=datetime(2026, 3, 1).date(),
        end_date=datetime(2026, 3, 31).date(),
        timezone_name="UTC",
        today=datetime(2026, 3, 31).date(),
    )

    assert result["exercise"].id == exercise.id
    assert {option.id for option in result["programs"]} == {
        archived_program.id,
        old_program.id,
    }
    assert archived_workout.id in {option.id for option in result["workouts"]}
    assert result["program_id"] == archived_program.id
    assert result["workout_id"] == archived_workout.id
    assert result["session_count"] == 1
    assert result["points"][0]["session_id"] == archived_session.id

    page = await client.get(
        f"/progress?tab=exercises&exercise_id={exercise.id}&range=all"
    )
    assert page.status_code == 200
    assert "Exercise progression" in page.text
    assert "Heaviest weight" in page.text
    assert "/sessions/" in page.text
    assert "Recorded sets" in page.text
