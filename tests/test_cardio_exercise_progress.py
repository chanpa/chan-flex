from datetime import datetime

import pytest

from app.db.models import CardioResult, Exercise, WorkoutExercise, WorkoutSession
from app.db.models.exercise import ActivityType, ExerciseType
from app.services.activity_types import (
    exercise_supported_measurements,
    measurement_unit,
)
from app.services.progress import ProgressService


async def _finished_session(db, user, workout, finished_at, efforts):
    session = WorkoutSession(
        user_id=user.id,
        workout_id=workout.id,
        started_at=finished_at.replace(hour=8),
        finished_at=finished_at,
    )
    db.add(session)
    await db.flush()
    prescription = []
    for position, (exercise, duration, actuals) in enumerate(efforts, 2):
        occurrence = WorkoutExercise(
            workout_id=workout.id,
            exercise_id=exercise.id,
            position=position,
            targets={"duration": 900},
        )
        db.add(occurrence)
        await db.flush()
        measurements = exercise_supported_measurements(exercise.activity_type)
        prescription.append(
            {
                "exercise_type": "cardio",
                "activity_type": exercise.activity_type.value,
                "exercise_id": exercise.id,
                "workout_exercise_id": occurrence.id,
                "position": position,
                "targets": occurrence.targets,
                "supported_measurements": [item.value for item in measurements],
                "measurement_units": {
                    item.value: measurement_unit(item, exercise.activity_type)
                    for item in measurements
                },
            }
        )
        db.add(
            CardioResult(
                session_id=session.id,
                workout_exercise_id=occurrence.id,
                duration_seconds=duration,
                measurements=actuals,
                completed_at=finished_at,
            )
        )
    session.prescription = prescription
    await db.commit()
    return session


@pytest.mark.asyncio
async def test_two_walks_make_one_duration_point_for_the_selected_exercise(
    db_session, user, workout_with_exercise
):
    walk, other_walk = [
        Exercise(
            name=name,
            exercise_type=ExerciseType.CARDIO,
            activity_type=ActivityType.TREADMILL,
        )
        for name in ("Treadmill walk", "Hill walk")
    ]
    db_session.add_all([walk, other_walk])
    await db_session.flush()
    session = await _finished_session(
        db_session,
        user,
        workout_with_exercise["workout"],
        datetime(2026, 3, 10, 10),
        [(walk, 900, {}), (other_walk, 600, {}), (walk, 900, {})],
    )
    result = await ProgressService(db_session).get_exercise_progress(
        user.id, exercise_id=walk.id, range_key="all"
    )

    assert result["metrics"] == ["duration"]
    (point,) = result["points"]
    assert point["session_id"] == session.id
    assert point["duration"] == 1800
    assert len(point["efforts"]) == 2
    assert {exercise.name for exercise in result["exercise_choices"]} == {
        "Treadmill walk",
        "Hill walk",
    }


@pytest.mark.asyncio
async def test_cardio_chart_uses_paired_rates_weighted_values_and_missing_gaps(
    db_session, user, workout_with_exercise
):
    bike = Exercise(
        name="Stationary bike",
        exercise_type=ExerciseType.CARDIO,
        activity_type=ActivityType.STATIONARY_CYCLING,
    )
    db_session.add(bike)
    await db_session.flush()
    workout = workout_with_exercise["workout"]
    await _finished_session(
        db_session,
        user,
        workout,
        datetime(2026, 3, 10, 10),
        [
            (bike, 600, {"distance": 2, "calories": 0, "power": 90, "heart_rate": 120}),
            (bike, 1200, {"distance": 7, "power": 150, "resistance": 0}),
            (bike, 900, {"resistance": 7, "heart_rate": 150}),
            (bike, 1800, {"distance": 0}),
        ],
    )
    await _finished_session(
        db_session,
        user,
        workout,
        datetime(2026, 3, 11, 10),
        [(bike, 900, {})],
    )
    result = await ProgressService(db_session).get_exercise_progress(
        user.id, exercise_id=bike.id, range_key="all", metric="speed"
    )

    assert result["metric_unit"] == "km/h"
    first, second = result["points"]
    assert first["metric_display"] == "18 km/h"
    assert first["distance"] == 9
    assert first["pace"] == 200
    assert first["calories"] == 0
    assert first["power"] == 130
    assert first["resistance"] == 3
    assert first["heart_rate"] == 138
    assert second["metric_display"] == "—"
    assert second["calories"] is None
    assert second["speed"] is None
    assert "incline" not in result["metrics"]

    filtered = await ProgressService(db_session).get_exercise_progress(
        user.id,
        exercise_id=bike.id,
        range_key="custom",
        start_date=datetime(2026, 3, 11).date(),
        end_date=datetime(2026, 3, 11).date(),
        program_id=workout.program_id,
        workout_id=workout.id,
        metric="speed",
    )
    assert filtered["metrics"] == ["duration"]
    assert filtered["metric"] == "duration"
