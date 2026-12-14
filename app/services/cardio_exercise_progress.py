from collections import defaultdict

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.db.models import Program, Workout, WorkoutSession
from app.services.activity_types import (
    MEASUREMENT_ORDER,
    DistanceUnit,
    Measurement,
    RateUnit,
    measurement_label,
    measurement_unit,
    rules_for,
)
from app.services.cardio_results import (
    cardio_occurrences,
    cardio_rates,
    cardio_result_rows,
)
from app.services.cardio_targets import format_duration, format_measurement_value
from app.services.timezones import local_datetime

WEIGHTED_MEASUREMENTS = {
    Measurement.HEART_RATE,
    Measurement.INCLINE,
    Measurement.RESISTANCE,
    Measurement.POWER,
}


async def finished_cardio_sessions(db, user_id):
    statement = (
        select(WorkoutSession, Workout, Program)
        .join(Workout, Workout.id == WorkoutSession.workout_id)
        .join(Program, Program.id == Workout.program_id)
        .where(
            WorkoutSession.user_id == user_id,
            Program.user_id == user_id,
            WorkoutSession.finished_at.is_not(None),
            WorkoutSession.cardio_results.any(),
        )
        .options(selectinload(WorkoutSession.cardio_results))
        .order_by(WorkoutSession.finished_at, WorkoutSession.id)
    )
    return await db.execute(statement)


async def cardio_exercise_history(db, user_id, exercise, timezone_name):
    """Return recorded Exercise IDs and the selected Exercise's session efforts."""
    exercise_ids = set()
    points = []
    for session, workout, program in await finished_cardio_sessions(db, user_id):
        snapshots = cardio_occurrences(session)
        selected = []
        for result in session.cardio_results:
            snapshot = snapshots.get(result.workout_exercise_id)
            if snapshot is None:
                continue
            exercise_ids.add(snapshot["exercise_id"])
            if exercise is not None and snapshot["exercise_id"] == exercise.id:
                selected.append((result, snapshot))
        if not selected:
            continue
        selected.sort(key=lambda effort: effort[1]["position"])
        local_finished = local_datetime(session.finished_at, timezone_name)
        assert local_finished is not None
        points.append(
            {
                "session_id": session.id,
                "date": local_finished.date(),
                "finished_at": session.finished_at,
                "workout_id": workout.id,
                "workout_name": workout.name,
                "program_id": program.id,
                "program_name": program.name,
                **_aggregate_efforts(selected, exercise.activity_type),
                "efforts": [
                    {
                        "workout_exercise_id": result.workout_exercise_id,
                        "rows": cardio_result_rows(result, snapshot),
                        "notes": result.notes,
                    }
                    for result, snapshot in selected
                ],
            }
        )
    points.sort(key=lambda point: (point["finished_at"], point["session_id"]))
    return exercise_ids, points


def _aggregate_efforts(efforts, activity_type):
    observed = defaultdict(list)
    paired_duration = 0
    paired_distance_km = 0.0
    for result, snapshot in efforts:
        duration = result.duration_seconds
        actuals = result.actuals
        supported = snapshot.get("supported_measurements") or []
        units = snapshot.get("measurement_units") or {}
        for measurement in MEASUREMENT_ORDER:
            name = measurement.value
            if name not in supported or name not in actuals:
                continue
            value = actuals[name]
            if measurement is Measurement.DISTANCE:
                if units.get(name) == DistanceUnit.METRES.value:
                    value /= 1000
                elif units.get(name) != DistanceUnit.KILOMETRES.value:
                    continue
                if value > 0:
                    paired_distance_km += value
                    paired_duration += duration
            observed[measurement].append((value, duration))

    totals = {}
    for measurement, samples in observed.items():
        if measurement in WEIGHTED_MEASUREMENTS:
            value = sum(value * duration for value, duration in samples) / sum(
                duration for _, duration in samples
            )
        else:
            value = sum(value for value, _ in samples)
            if (
                measurement is Measurement.DISTANCE
                and measurement_unit(measurement, activity_type)
                == DistanceUnit.METRES.value
            ):
                value *= 1000
        totals[measurement.value] = value
    rates = cardio_rates(
        paired_duration,
        paired_distance_km,
        DistanceUnit.KILOMETRES.value,
        activity_type.value if activity_type else None,
    )
    if rates:
        totals.update(pace=rates["pace_seconds"], speed=rates["speed_kmh"])
    return totals


def cardio_metric_details(activity_type):
    preferred = rules_for(activity_type).preferred_rate if activity_type else None
    pace_unit = (
        preferred
        if preferred in (RateUnit.PACE_PER_100M, RateUnit.PACE_PER_500M)
        else RateUnit.PACE_PER_KM
    )
    return {
        **{
            measurement.value: (
                measurement_label(measurement),
                measurement_unit(measurement, activity_type),
            )
            for measurement in MEASUREMENT_ORDER
        },
        "pace": ("Average pace", pace_unit.value),
        "speed": ("Average speed", RateUnit.SPEED_KMH.value),
    }


def cardio_metric_display(metric, value, unit):
    if value is None:
        return "—"
    if metric == "pace":
        return f"{format_duration(round(value))} {unit}"
    if metric == "speed":
        return f"{value:g} {unit}"
    return format_measurement_value(Measurement(metric), value, unit)
