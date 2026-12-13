from datetime import date, datetime, timedelta

import pytest
from app.db.models import (
    Program,
    SessionSet,
    User,
    Workout,
    WorkoutExercise,
    WorkoutSession,
)
from app.services.progress import ProgressService


async def _finished_session(
    db_session, user_id, workout, workout_exercise_id, finished_at, entries
):
    session = WorkoutSession(
        user_id=user_id,
        workout_id=workout.id,
        started_at=finished_at - timedelta(minutes=45),
        finished_at=finished_at,
    )
    db_session.add(session)
    await db_session.flush()
    for index, (completed, weight, reps) in enumerate(entries, start=1):
        db_session.add(
            SessionSet(
                session_id=session.id,
                workout_exercise_id=workout_exercise_id,
                set_number=index,
                completed=completed,
                weight_kg=weight,
                reps_completed=reps,
            )
        )
    return session


@pytest.mark.asyncio
async def test_program_progress_groups_owned_archived_program_workouts_by_local_week(
    db_session, user, workout_with_exercise
):
    program = workout_with_exercise["program"]
    first_workout = workout_with_exercise["workout"]
    exercise_row = workout_with_exercise["workout_exercise"]
    second_workout = Workout(program_id=program.id, name="Second day", day_number=2)
    other_program = Program(user_id=user.id, name="Other plan")
    other_user = User(
        google_id="other-program-user",
        email="other-program-user@example.test",
        email_verified=True,
        name="Other lifter",
    )
    db_session.add_all([second_workout, other_program, other_user])
    await db_session.flush()
    other_workout = Workout(program_id=other_program.id, name="Other workout")
    db_session.add(other_workout)
    await db_session.flush()
    second_row = WorkoutExercise(
        workout_id=second_workout.id,
        exercise_id=exercise_row.exercise_id,
        position=1,
        sets=1,
        reps=10,
    )
    other_row = WorkoutExercise(
        workout_id=other_workout.id,
        exercise_id=exercise_row.exercise_id,
        position=1,
        sets=1,
        reps=10,
    )
    db_session.add_all([second_row, other_row])
    await db_session.flush()
    program.is_archived = True

    await _finished_session(
        db_session,
        user.id,
        first_workout,
        exercise_row.id,
        datetime(2026, 3, 2, 22, 30),
        [(True, 0, 10), (True, None, None), (False, 50, 8)],
    )
    await _finished_session(
        db_session,
        user.id,
        second_workout,
        second_row.id,
        datetime(2026, 3, 8, 20, 30),
        [(True, None, None)],
    )
    await _finished_session(
        db_session,
        user.id,
        first_workout,
        exercise_row.id,
        datetime(2026, 3, 9, 10),
        [(True, None, None)],
    )
    await _finished_session(
        db_session,
        user.id,
        other_workout,
        other_row.id,
        datetime(2026, 3, 10, 10),
        [(True, 20, 10)],
    )
    await _finished_session(
        db_session,
        other_user.id,
        first_workout,
        exercise_row.id,
        datetime(2026, 3, 11, 10),
        [(True, 40, 5)],
    )
    await db_session.commit()

    result = await ProgressService(db_session).get_program_progress(
        user.id,
        program_id=program.id,
        range_key="custom",
        start_date=date(2026, 3, 2),
        end_date=date(2026, 3, 22),
        metric="volume",
        timezone_name="Europe/Helsinki",
        today=date(2026, 3, 22),
    )

    assert result["program"].id == program.id
    assert {item.id for item in result["programs"]} == {program.id, other_program.id}
    assert [point["start"] for point in result["points"]] == [
        date(2026, 3, 2),
        date(2026, 3, 9),
        date(2026, 3, 16),
    ]
    assert [point["value"] for point in result["points"]] == [0, None, 0]
    assert [point["session_count"] for point in result["points"]] == [2, 1, 0]
    assert result["total_sessions"] == 3
    assert result["unit"] == "kg"

    set_result = await ProgressService(db_session).get_program_progress(
        user.id,
        program_id=program.id,
        range_key="custom",
        start_date=date(2026, 3, 2),
        end_date=date(2026, 3, 22),
        metric="sets",
        timezone_name="Europe/Helsinki",
        today=date(2026, 3, 22),
    )
    assert [point["value"] for point in set_result["points"]] == [3, 1, 0]

    time_result = await ProgressService(db_session).get_program_progress(
        user.id,
        program_id=program.id,
        range_key="custom",
        start_date=date(2026, 3, 2),
        end_date=date(2026, 3, 22),
        metric="time",
        timezone_name="Europe/Helsinki",
        today=date(2026, 3, 22),
    )
    assert [point["value"] for point in time_result["points"]] == [90, 45, 0]


@pytest.mark.asyncio
async def test_program_progress_rejects_another_persons_program(
    client, db_session, user
):
    another_user = User(
        google_id="private-program-owner",
        email="private-program-owner@example.test",
        email_verified=True,
        name="Private owner",
    )
    db_session.add(another_user)
    await db_session.flush()
    private_program = Program(user_id=another_user.id, name="Private plan")
    db_session.add(private_program)
    await db_session.commit()

    response = await client.get(
        f"/progress?tab=programs&program_id={private_program.id}"
    )

    assert response.status_code == 404
