from fractions import Fraction

from sqlalchemy import select

from app.db.models import Exercise
from app.services.activity_types import pace_interval
from app.services.cardio_efforts import (
    finished_cardio_sessions,
    recorded_cardio_efforts,
)
from app.services.cardio_results import cardio_rates
from app.services.timezones import local_datetime

MILESTONE_METRES = {
    "running": (1000, 5000, 10000, Fraction("21097.5"), 42195),
    "cycling": (5000, 10000, 20000, 40000),
    "swimming": (100, 400, 1000),
    "rowing": (500, 1000, 2000, 5000),
}


def _record_candidates(effort):
    result = effort.result
    duration = result.duration_seconds
    yield "duration", "Longest duration", duration, "s", 1
    if effort.supports("power") and "power" in result.measurements:
        yield "power", "Highest average power", result.measurements["power"], "W", 1

    distance = effort.distance
    if not effort.supports("distance") or distance is None:
        return
    metres = distance.exact_metres
    yield (
        "distance",
        "Longest distance",
        metres,
        distance.unit,
        Fraction(1, distance.metres_per_unit),
    )

    activity = effort.activity_type
    rates = cardio_rates(duration, distance.value, distance.unit, activity)
    if rates:
        pace_unit, interval = pace_interval(activity)
        yield (
            "pace",
            "Fastest average pace",
            duration / metres,
            pace_unit.value.replace("min/", "s/"),
            interval,
        )
        yield (
            "speed",
            "Highest average speed",
            metres / duration,
            "km/h",
            Fraction(18, 5),
        )

    if activity and metres in MILESTONE_METRES.get(activity.value, ()):
        milestone = f"{distance.value:g} {distance.unit}"
        yield f"time_{metres}", f"Fastest {milestone}", duration, "s", 1


async def cardio_records(db, user_id, timezone_name, *, exercise_ids=None):
    """Return lifetime achievements for individual efforts in chronological order."""
    best = {}
    records = []
    for session, _, _ in await finished_cardio_sessions(
        db, user_id, exercise_ids=exercise_ids
    ):
        # Identical completion times retain the saved prescription order.
        efforts = sorted(
            recorded_cardio_efforts(session),
            key=lambda effort: effort.result.completed_at,
        )
        for effort in efforts:
            exercise_id = effort.exercise_id
            if exercise_id is None or (
                exercise_ids is not None and exercise_id not in exercise_ids
            ):
                continue
            for metric, label, value, unit, scale in _record_candidates(effort):
                milestone = metric.startswith("time_")
                direction = -1 if milestone or metric == "pace" else 1
                key = (exercise_id, metric)
                previous = best.setdefault(key, value)
                improvement = direction * (value - previous)
                if improvement <= 0:
                    continue
                best[key] = value
                records.append(
                    {
                        "session_id": session.id,
                        "finished_at": session.finished_at,
                        "exercise_id": exercise_id,
                        "workout_exercise_id": effort.result.workout_exercise_id,
                        "date": local_datetime(
                            session.finished_at, timezone_name
                        ).date(),
                        "metric": metric,
                        "chart_metric": "duration" if milestone else metric,
                        "label": label,
                        "unit": unit,
                        "value": float(value * scale),
                        "previous_best": float(previous * scale),
                        "improvement": float(improvement * scale),
                    }
                )

    if records:
        exercises = await db.scalars(
            select(Exercise).where(
                Exercise.id.in_({record["exercise_id"] for record in records})
            )
        )
        names = {exercise.id: exercise.name for exercise in exercises}
        for record in records:
            record["exercise_name"] = names.get(
                record["exercise_id"], "Removed exercise"
            )
    return records
