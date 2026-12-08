from datetime import datetime

from app.db.models import SessionSet, WorkoutSession


async def record_session(db_session, workout, user, *, start, finish, sets):
    session = WorkoutSession(
        user_id=user.id,
        workout_id=workout.id,
        started_at=datetime(2026, 3, start, 10),
        finished_at=datetime(2026, 3, finish, 11) if finish else None,
    )
    db_session.add(session)
    await db_session.flush()
    db_session.add_all(
        [
            SessionSet(
                session_id=session.id,
                workout_exercise_id=exercise_id,
                set_number=index,
                completed=completed,
                weight_kg=weight,
                reps_completed=reps,
            )
            for index, (exercise_id, completed, weight, reps) in enumerate(sets, 1)
        ]
    )
    return session


async def test_history_pages_use_their_own_session_chronology(
    client, db_session, user, workout_with_exercise
):
    program = workout_with_exercise["program"]
    workout = workout_with_exercise["workout"]
    exercise_id = workout_with_exercise["workout_exercise"].id

    await record_session(
        db_session,
        workout,
        user,
        start=1,
        finish=9,
        sets=[(exercise_id, True, 40, 4)],
    )
    await record_session(
        db_session,
        workout,
        user,
        start=5,
        finish=8,
        sets=[(exercise_id, True, 60, 6)],
    )
    current = await record_session(
        db_session,
        workout,
        user,
        start=3,
        finish=10,
        sets=[(exercise_id, True, 50, 5)],
    )
    await record_session(
        db_session,
        workout,
        user,
        start=2,
        finish=11,
        sets=[(exercise_id, True, 90, 9)],
    )
    await db_session.commit()

    session_detail = await client.get(f"/sessions/{current.id}")
    assert session_detail.status_code == 200
    assert "Weight up 10 kg" in session_detail.text
    assert "Reps up 1" in session_detail.text

    workout_detail = await client.get(f"/programs/{program.id}/workouts/{workout.id}")
    assert workout_detail.status_code == 200
    assert "Last · Mar 8" in workout_detail.text
    assert "1 × 6 @ 60 kg" in workout_detail.text
    assert "Weight up 10 kg" in workout_detail.text
    assert "Reps up 1" in workout_detail.text


async def test_history_keeps_bodyweight_and_removed_exercises_in_their_views(
    client, db_session, user, workout_with_exercise
):
    program = workout_with_exercise["program"]
    workout = workout_with_exercise["workout"]
    exercise_id = workout_with_exercise["workout_exercise"].id
    removed_id = "legacy-missing-workout-exercise"

    await record_session(
        db_session,
        workout,
        user,
        start=1,
        finish=1,
        sets=[(exercise_id, True, 40, 4), (removed_id, True, 20, 3)],
    )
    bodyweight = await record_session(
        db_session,
        workout,
        user,
        start=2,
        finish=2,
        sets=[
            (exercise_id, True, None, 7),
            (exercise_id, False, 120, 99),
            (exercise_id, True, 140, None),
            (removed_id, True, 25, 5),
        ],
    )
    await record_session(
        db_session,
        workout,
        user,
        start=3,
        finish=3,
        sets=[(exercise_id, False, 160, 99), (exercise_id, True, 170, None)],
    )
    await record_session(
        db_session,
        workout,
        user,
        start=4,
        finish=None,
        sets=[(exercise_id, True, 180, 99)],
    )
    await db_session.commit()

    workout_detail = await client.get(f"/programs/{program.id}/workouts/{workout.id}")
    assert workout_detail.status_code == 200
    assert "Last · Mar 2" in workout_detail.text
    assert "1 × 7 reps" in workout_detail.text
    assert "Reps up 3" in workout_detail.text
    assert "Weight up" not in workout_detail.text
    assert "Weight down" not in workout_detail.text
    assert "Removed exercise" not in workout_detail.text

    session_detail = await client.get(f"/sessions/{bodyweight.id}")
    assert session_detail.status_code == 200
    assert "Reps up 3" in session_detail.text
    assert "Removed exercise" in session_detail.text
    assert "Weight up 5 kg" in session_detail.text
    assert "Reps up 2" in session_detail.text
