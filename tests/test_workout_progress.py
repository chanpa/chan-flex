from tests.html_helpers import compact_html
from datetime import date, datetime, timedelta, timezone

import pytest

from app.db.models import (
    Exercise,
    Program,
    SessionSet,
    User,
    Workout,
    WorkoutExercise,
    WorkoutSession,
)
from app.services.progress import ProgressService


@pytest.mark.asyncio
async def test_workout_progress_keeps_prior_attempt_for_changes_and_ignores_missing_metrics(
    db_session, user, workout_with_exercise
):
    workout = workout_with_exercise["workout"]
    first = workout_with_exercise["workout_exercise"]
    exercise = workout_with_exercise["exercise"]

    previous = WorkoutSession(
        user_id=user.id,
        workout_id=workout.id,
        started_at=datetime(2026, 2, 1, 10),
        finished_at=datetime(2026, 2, 1, 11),
        prescription=[
            {
                "workout_exercise_id": first.id,
                "exercise_id": exercise.id,
                "position": 1,
                "sets": 2,
                "reps": 8,
                "rest_seconds": 60,
            }
        ],
    )
    added_exercise = Exercise(
        name="Second Regression Exercise",
        category=exercise.category,
        equipment=exercise.equipment,
    )
    db_session.add(added_exercise)
    await db_session.flush()
    second_exercise = WorkoutExercise(
        workout_id=workout.id,
        exercise_id=added_exercise.id,
        position=2,
        sets=1,
        reps=5,
    )
    current = WorkoutSession(
        user_id=user.id,
        workout_id=workout.id,
        started_at=datetime(2026, 3, 2, 10),
        finished_at=datetime(2026, 3, 2, 10, 35),
        prescription=[
            {
                "workout_exercise_id": first.id,
                "exercise_id": exercise.id,
                "position": 1,
                "sets": 2,
                "reps": 10,
                "rest_seconds": 90,
            },
            {
                "workout_exercise_id": "new-row",
                "exercise_id": added_exercise.id,
                "position": 2,
                "sets": 1,
                "reps": 5,
                "rest_seconds": None,
            },
        ],
    )
    db_session.add_all([second_exercise, previous, current])
    await db_session.flush()
    db_session.add_all(
        [
            SessionSet(
                session_id=previous.id,
                workout_exercise_id=first.id,
                set_number=1,
                completed=True,
                weight_kg=50,
                reps_completed=8,
            ),
            SessionSet(
                session_id=current.id,
                workout_exercise_id=first.id,
                set_number=1,
                completed=True,
                weight_kg=None,
                reps_completed=7,
            ),
            SessionSet(
                session_id=current.id,
                workout_exercise_id=second_exercise.id,
                set_number=1,
                completed=False,
                weight_kg=100,
                reps_completed=None,
            ),
        ]
    )
    workout.is_archived = True
    await db_session.commit()

    data = await ProgressService(db_session).get_workout_progress(
        user.id,
        workout.id,
        range_key="custom",
        start_date=date(2026, 3, 1),
        end_date=date(2026, 3, 31),
        metric="volume",
        today=date(2026, 3, 31),
    )

    assert data["workout"].is_archived is True
    assert [attempt["id"] for attempt in data["attempts"]] == [current.id]
    attempt = data["attempts"][0]
    assert attempt["value"] is None
    assert attempt["completed_sets"] == 1
    assert attempt["total_reps"] == 7
    assert attempt["prescription_change"] is True
    assert attempt["previous_finished_date"] == date(2026, 2, 1)
    assert "Targets changed" in attempt["change_summary"]
    assert "Exercises changed" in attempt["change_summary"]

    for metric, expected in [("sets", 1), ("reps", 7), ("duration", 35)]:
        data = await ProgressService(db_session).get_workout_progress(
            user.id,
            workout.id,
            range_key="custom",
            start_date=date(2026, 3, 1),
            end_date=date(2026, 3, 31),
            metric=metric,
            today=date(2026, 3, 31),
        )
        assert data["attempts"][0]["value"] == expected


@pytest.mark.asyncio
async def test_workout_progress_ignores_identical_replacement_rows_and_performance_order(
    db_session, user, workout_with_exercise
):
    workout = workout_with_exercise["workout"]
    row = workout_with_exercise["workout_exercise"]
    exercise = workout_with_exercise["exercise"]
    prescription = [
        {
            "workout_exercise_id": "row-before-edit",
            "exercise_id": exercise.id,
            "position": 1,
            "sets": 2,
            "reps": 8,
            "rest_seconds": 60,
        }
    ]
    attempts = [
        WorkoutSession(
            user_id=user.id,
            workout_id=workout.id,
            started_at=datetime(2026, 2, 1, 10),
            finished_at=datetime(2026, 2, 1, 11),
            prescription=prescription,
            exercise_order=[row.id],
        ),
        WorkoutSession(
            user_id=user.id,
            workout_id=workout.id,
            started_at=datetime(2026, 3, 2, 10),
            finished_at=datetime(2026, 3, 2, 11),
            prescription=[{**prescription[0], "workout_exercise_id": row.id}],
            exercise_order=[row.id],
        ),
    ]
    db_session.add_all(attempts)
    await db_session.flush()
    db_session.add_all(
        [
            SessionSet(
                session_id=attempt.id,
                workout_exercise_id=row.id,
                set_number=1,
                completed=True,
                weight_kg=10,
                reps_completed=8,
            )
            for attempt in attempts
        ]
    )
    await db_session.commit()

    data = await ProgressService(db_session).get_workout_progress(
        user.id,
        workout.id,
        range_key="custom",
        start_date=date(2026, 3, 1),
        end_date=date(2026, 3, 31),
        today=date(2026, 3, 31),
    )

    assert data["attempts"][0]["prescription_change"] is False


@pytest.mark.asyncio
async def test_legacy_sessions_do_not_infer_target_changes_from_current_plan(
    db_session, user, workout_with_exercise
):
    workout = workout_with_exercise["workout"]
    row = workout_with_exercise["workout_exercise"]
    previous = WorkoutSession(
        user_id=user.id,
        workout_id=workout.id,
        started_at=datetime(2026, 2, 1, 10),
        finished_at=datetime(2026, 2, 1, 11),
    )
    current = WorkoutSession(
        user_id=user.id,
        workout_id=workout.id,
        started_at=datetime(2026, 3, 2, 10),
        finished_at=datetime(2026, 3, 2, 11),
    )
    db_session.add_all([previous, current])
    await db_session.flush()
    db_session.add_all(
        [
            SessionSet(
                session_id=attempt.id,
                workout_exercise_id=row.id,
                set_number=1,
                completed=True,
                reps_completed=8,
            )
            for attempt in (previous, current)
        ]
    )
    row.reps = 15
    await db_session.commit()

    data = await ProgressService(db_session).get_workout_progress(
        user.id,
        workout.id,
        range_key="custom",
        start_date=date(2026, 3, 1),
        end_date=date(2026, 3, 31),
        today=date(2026, 3, 31),
    )

    assert data["attempts"][0]["prescription_change"] is False


@pytest.mark.asyncio
async def test_legacy_sessions_mark_provable_exercise_changes(
    db_session, user, workout_with_exercise
):
    workout = workout_with_exercise["workout"]
    old_row = workout_with_exercise["workout_exercise"]
    original_exercise = workout_with_exercise["exercise"]
    exercise = Exercise(
        name="Replacement movement",
        category=original_exercise.category,
        equipment=original_exercise.equipment,
    )
    db_session.add(exercise)
    await db_session.flush()
    new_row = WorkoutExercise(
        workout_id=workout.id,
        exercise_id=exercise.id,
        position=1,
        sets=2,
        reps=8,
    )
    previous = WorkoutSession(
        user_id=user.id,
        workout_id=workout.id,
        started_at=datetime(2026, 2, 1, 10),
        finished_at=datetime(2026, 2, 1, 11),
    )
    current = WorkoutSession(
        user_id=user.id,
        workout_id=workout.id,
        started_at=datetime(2026, 3, 2, 10),
        finished_at=datetime(2026, 3, 2, 11),
    )
    db_session.add_all([new_row, previous, current])
    await db_session.flush()
    db_session.add_all(
        [
            SessionSet(
                session_id=previous.id,
                workout_exercise_id=old_row.id,
                set_number=1,
                completed=True,
                reps_completed=8,
            ),
            SessionSet(
                session_id=current.id,
                workout_exercise_id=new_row.id,
                set_number=1,
                completed=True,
                reps_completed=8,
            ),
        ]
    )
    await db_session.commit()

    data = await ProgressService(db_session).get_workout_progress(
        user.id,
        workout.id,
        range_key="custom",
        start_date=date(2026, 3, 1),
        end_date=date(2026, 3, 31),
        today=date(2026, 3, 31),
    )

    assert data["attempts"][0]["change_summary"] == [
        "Recorded Exercises or set counts changed"
    ]


@pytest.mark.asyncio
async def test_workout_progress_route_lists_archived_plans_and_preserves_filters(
    client, workout_with_exercise
):
    workout = workout_with_exercise["workout"]
    workout.is_archived = True

    response = await client.get(
        f"/progress/workouts?workout_id={workout.id}&range=4w&metric=sets"
    )

    assert response.status_code == 200
    assert "Progress views" in response.text
    assert "Regression Program · Regression Workout (archived)" in compact_html(
        response.text
    )
    assert 'value="4w" selected' in compact_html(response.text)
    assert 'value="sets" selected' in compact_html(response.text)
    assert "No qualifying Finished Sessions" in compact_html(response.text)


@pytest.mark.asyncio
async def test_workout_progress_chart_and_table_keep_recorded_zero_and_link_sessions(
    client, db_session, user, workout_with_exercise
):
    workout = workout_with_exercise["workout"]
    row = workout_with_exercise["workout_exercise"]
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    session = WorkoutSession(
        user_id=user.id,
        workout_id=workout.id,
        started_at=now - timedelta(minutes=30),
        finished_at=now,
    )
    db_session.add(session)
    await db_session.flush()
    db_session.add(
        SessionSet(
            session_id=session.id,
            workout_exercise_id=row.id,
            set_number=1,
            completed=True,
            weight_kg=0,
            reps_completed=6,
        )
    )
    await db_session.commit()

    response = await client.get(
        f"/progress/workouts?workout_id={workout.id}&range=all&metric=volume"
    )

    assert response.status_code == 200
    assert "Training volume by Workout attempt" in response.text
    assert "0 kg" in response.text
    assert f'href="/sessions/{session.id}"' in response.text
    assert 'caption class="sr-only"' in response.text


@pytest.mark.asyncio
async def test_workout_progress_rejects_another_persons_workout(client, db_session):
    owner = User(
        google_id="other-workout-owner",
        email="other@example.test",
        email_verified=True,
        name="Other Owner",
    )
    db_session.add(owner)
    await db_session.flush()
    program = Program(user_id=owner.id, name="Private Program")
    db_session.add(program)
    await db_session.flush()
    workout = Workout(program_id=program.id, name="Private Workout", day_number=1)
    db_session.add(workout)
    await db_session.commit()

    response = await client.get(f"/progress/workouts?workout_id={workout.id}")

    assert response.status_code == 404
    assert "Private Workout" not in response.text


@pytest.mark.asyncio
async def test_progress_distinguishes_repeated_placements(
    client, db_session, workout_with_exercise
):
    placed = workout_with_exercise["workout"]
    db_session.add(
        Workout(program_id=placed.program_id, day_number=2, name=placed.name)
    )
    await db_session.commit()
    response = await client.get(f"/progress/workouts?workout_id={placed.id}")
    labels = compact_html(response.text)
    for position in (1, 2):
        assert f"Regression Program · Regression Workout · #{position}" in labels
