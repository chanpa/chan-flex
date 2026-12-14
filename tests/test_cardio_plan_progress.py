from datetime import date, datetime, timedelta

import pytest

from app.db.models import (
    CardioResult,
    Exercise,
    SessionSet,
    WorkoutExercise,
    WorkoutSession,
)
from app.db.models.exercise import ActivityType, ExerciseType
from app.services.progress import ProgressService


@pytest.fixture
async def cardio_attempts(db_session, user, workout_with_exercise):
    workout = workout_with_exercise["workout"]
    strength = workout_with_exercise["workout_exercise"]
    exercises = [
        Exercise(
            name="Progress Ride",
            exercise_type=ExerciseType.CARDIO,
            activity_type=ActivityType.CYCLING,
        ),
        Exercise(
            name="Progress Swim",
            exercise_type=ExerciseType.CARDIO,
            activity_type=ActivityType.SWIMMING,
        ),
    ]
    db_session.add_all(exercises)
    await db_session.flush()
    rows = [
        WorkoutExercise(
            workout_id=workout.id,
            exercise_id=exercise.id,
            position=position,
            targets={"duration": 900},
        )
        for position, exercise in enumerate([*exercises, exercises[0]], 2)
    ]
    db_session.add_all(rows)
    await db_session.flush()
    attempts = []
    for day, target, distances in [
        (1, 900, [None, None, None]),
        (8, 1200, [2, 500, None]),
        (15, 1200, [None, None, None]),
    ]:
        finished = datetime(2026, 3, day, 22, 30)
        attempt = WorkoutSession(
            user_id=user.id,
            workout_id=workout.id,
            started_at=finished - timedelta(minutes=60),
            finished_at=finished,
            prescription=[
                {
                    "workout_exercise_id": row.id,
                    "exercise_id": row.exercise_id,
                    "position": row.position,
                    "exercise_type": "cardio",
                    "targets": {"duration": target if index == 2 else 900},
                    "measurement_units": {"duration": "s", "distance": unit},
                }
                for index, (row, unit) in enumerate(
                    zip(rows, ["km", "m", "km"], strict=True)
                )
            ],
        )
        db_session.add(attempt)
        await db_session.flush()
        for index, (row, distance) in enumerate(zip(rows, distances, strict=True)):
            values = {"distance": distance} if distance is not None else {}
            if day == 8 and index == 2:
                values["calories"] = 0
            db_session.add(
                CardioResult(
                    session_id=attempt.id,
                    workout_exercise_id=row.id,
                    duration_seconds=900,
                    measurements=values,
                    completed_at=finished,
                )
            )
        if day == 8:
            db_session.add(
                SessionSet(
                    session_id=attempt.id,
                    workout_exercise_id=strength.id,
                    set_number=1,
                    completed=True,
                    weight_kg=10,
                    reps_completed=5,
                )
            )
        attempts.append(attempt)
    workout.is_archived = True
    workout_with_exercise["program"].is_archived = True
    await db_session.commit()
    return attempts


@pytest.mark.asyncio
async def test_workout_progress_compares_mixed_attempts_and_prior_repeated_targets(
    db_session, user, workout_with_exercise, cardio_attempts
):
    workout = workout_with_exercise["workout"]
    service = ProgressService(db_session)
    filters = dict(
        range_key="custom",
        start_date=date(2026, 3, 8),
        end_date=date(2026, 3, 21),
        today=date(2026, 3, 21),
    )
    for metric, expected in {
        "cardio_duration": [45, 45],
        "cardio_distance": [2.5, None],
        "cardio_calories": [0, None],
        "volume": [50, None],
        "sets": [1, 0],
        "duration": [60, 60],
    }.items():
        result = await service.get_workout_progress(
            user.id, workout.id, metric=metric, **filters
        )
        first, second = result["attempts"]
        assert [first["id"], second["id"]] == [
            attempt.id for attempt in cardio_attempts[1:]
        ]
        assert [first["value"], second["value"]] == expected
        assert first["previous_finished_date"] == date(2026, 3, 2)
        assert first["change_summary"] == ["Targets changed"]
        assert not second["prescription_change"]

    cardio_only = await service.get_workout_progress(
        user.id,
        workout.id,
        metric="cardio_calories",
        **{**filters, "start_date": date(2026, 3, 16)},
    )
    assert cardio_only["metric"] == "duration"
    assert set(cardio_only["metric_options"]) == {"duration", "cardio_duration"}


@pytest.mark.asyncio
async def test_workout_progress_compares_retained_cardio_occurrence_after_removal(
    db_session, user, workout_with_exercise, cardio_attempts
):
    attempt = cardio_attempts[2]
    removed, swim, retained = attempt.prescription
    attempt.prescription = [
        swim,
        {**retained, "targets": {"duration": 1500}},
    ]
    await db_session.delete(
        await db_session.get(CardioResult, (attempt.id, removed["workout_exercise_id"]))
    )
    await db_session.commit()
    result = await ProgressService(db_session).get_workout_progress(
        user.id,
        workout_with_exercise["workout"].id,
        range_key="all",
        today=date(2026, 3, 21),
    )
    assert result["attempts"][-1]["change_summary"] == [
        "Exercises changed",
        "Targets changed",
    ]


@pytest.mark.asyncio
async def test_program_progress_groups_cardio_and_mixed_sessions_into_local_weeks(
    db_session, user, workout_with_exercise, cardio_attempts
):
    program = workout_with_exercise["program"]
    service = ProgressService(db_session)
    for metric, expected in {
        "sessions": [1, 1, 1, 0],
        "cardio_duration": [45, 45, 45, None],
        "cardio_distance": [None, 2.5, None, None],
        "cardio_calories": [None, 0, None, None],
        "volume": [None, 50, None, 0],
        "sets": [0, 1, 0, 0],
        "time": [60, 60, 60, 0],
    }.items():
        result = await service.get_program_progress(
            user.id,
            program_id=program.id,
            metric=metric,
            range_key="custom",
            start_date=date(2026, 3, 2),
            end_date=date(2026, 3, 29),
            timezone_name="Europe/Helsinki",
            today=date(2026, 3, 29),
            focus_start=date(2026, 3, 16),
            focus_end=date(2026, 3, 22),
        )
        assert result["total_sessions"] == 3
        assert [point["start"].day for point in result["points"]] == [2, 9, 16, 23]
        assert [point["value"] for point in result["points"]] == expected
        assert [session.id for session in result["focus_sessions"]] == [
            cardio_attempts[2].id
        ]
