from collections import defaultdict

from app.services.activity_types import (
    MEASUREMENT_ORDER,
    DistanceUnit,
    Measurement,
    RateUnit,
    measurement_label,
    measurement_unit,
    pace_interval,
)
from app.services.cardio_efforts import (
    finished_cardio_sessions,
    recorded_cardio_efforts,
)
from app.services.cardio_results import (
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


async def cardio_exercise_history(db, user_id, exercise, timezone_name):
    """Return recorded Exercise IDs and the selected Exercise's session efforts."""
    exercise_ids = set()
    points = []
    for session, workout, program in await finished_cardio_sessions(db, user_id):
        selected = []
        for effort in recorded_cardio_efforts(session):
            if effort.exercise_id is None:
                continue
            exercise_ids.add(effort.exercise_id)
            if exercise is not None and effort.exercise_id == exercise.id:
                selected.append(effort)
        if not selected:
            continue
        selected.sort(key=lambda effort: effort.occurrence.position)
        local_finished = local_datetime(session.finished_at, timezone_name)
        assert local_finished is not None
        points.append(
            {
                "session_id": session.id,
                "date": local_finished.date(),
                "finished_at": session.finished_at,
                "workout_id": workout.id,
                "workout_name": session.display_workout_name,
                "program_id": workout.program_id,
                "program_name": program.name if program else "Standalone",
                **_aggregate_efforts(selected, exercise.activity_type),
                "efforts": [
                    {
                        "workout_exercise_id": effort.result.workout_exercise_id,
                        "rating": (session.discomfort or {}).get(
                            effort.result.workout_exercise_id
                        ),
                        "rows": cardio_result_rows(effort.result, effort.occurrence),
                        "notes": effort.result.notes,
                    }
                    for effort in selected
                ],
            }
        )
    points.sort(key=lambda point: (point["finished_at"], point["session_id"]))
    return exercise_ids, points


def _aggregate_efforts(efforts, activity_type):
    observed = defaultdict(list)
    paired_duration = 0
    paired_distance_km = 0.0
    for effort in efforts:
        result = effort.result
        duration = result.duration_seconds
        actuals = result.actuals
        for measurement in MEASUREMENT_ORDER:
            name = measurement.value
            if not effort.supports(name) or name not in actuals:
                continue
            value = actuals[name]
            if measurement is Measurement.DISTANCE:
                distance = effort.distance
                if distance is None:
                    continue
                value = distance.kilometres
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
        activity_type,
    )
    if rates:
        totals.update(pace=rates["pace_seconds"], speed=rates["speed_kmh"])
    return totals


def cardio_metric_details(activity_type):
    pace_unit, _ = pace_interval(activity_type)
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
