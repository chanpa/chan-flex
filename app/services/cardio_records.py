from fractions import Fraction

from sqlalchemy import select

from app.db.models import Exercise
from app.services.activity_types import RateUnit
from app.services.cardio_exercise_progress import finished_cardio_sessions
from app.services.cardio_results import cardio_occurrences, cardio_rates
from app.services.timezones import local_datetime

MILESTONE_METRES = {
    "running": (1000, 5000, 10000, Fraction("21097.5"), 42195),
    "cycling": (5000, 10000, 20000, 40000),
    "swimming": (100, 400, 1000),
    "rowing": (500, 1000, 2000, 5000),
}
PACE_INTERVAL_METRES = {
    RateUnit.PACE_PER_KM.value: 1000,
    RateUnit.PACE_PER_100M.value: 100,
    RateUnit.PACE_PER_500M.value: 500,
}


def _record_candidates(result, snapshot):
    duration = result.duration_seconds
    yield "duration", "Longest duration", duration, "s", 1
    supported = snapshot.get("supported_measurements") or []
    if "power" in supported and "power" in result.measurements:
        yield "power", "Highest average power", result.measurements["power"], "W", 1

    units = snapshot.get("measurement_units") or {}
    unit = units.get("distance")
    distance = result.measurements.get("distance")
    if "distance" not in supported or distance is None or unit not in {"km", "m"}:
        return
    # Compare exact recorded decimals in metres, including fractional milestones.
    # Rational rates also keep proportionally identical efforts tied.
    metres_per_unit = 1000 if unit == "km" else 1
    metres = Fraction(str(distance)) * metres_per_unit
    yield "distance", "Longest distance", metres, unit, Fraction(1, metres_per_unit)

    activity = snapshot.get("activity_type")
    rates = cardio_rates(duration, distance, unit, activity)
    if rates:
        pace_unit = rates["pace_unit"]
        interval = PACE_INTERVAL_METRES[pace_unit]
        yield (
            "pace",
            "Fastest average pace",
            duration / metres,
            pace_unit.replace("min/", "s/"),
            interval,
        )
        yield (
            "speed",
            "Highest average speed",
            metres / duration,
            "km/h",
            Fraction(18, 5),
        )

    if metres in MILESTONE_METRES.get(activity, ()):
        milestone = f"{float(metres / metres_per_unit):g} {unit}"
        yield f"time_{metres}", f"Fastest {milestone}", duration, "s", 1


async def cardio_records(db, user_id, timezone_name):
    """Return lifetime achievements for individual efforts in chronological order."""
    best = {}
    records = []
    for session, _, _ in await finished_cardio_sessions(db, user_id):
        results = {
            result.workout_exercise_id: result for result in session.cardio_results
        }
        efforts = [
            (results[occurrence_id], snapshot)
            for occurrence_id, snapshot in cardio_occurrences(session).items()
            if occurrence_id in results
        ]
        # Identical completion times retain the saved prescription order.
        efforts.sort(key=lambda effort: effort[0].completed_at)
        for result, snapshot in efforts:
            exercise_id = snapshot["exercise_id"]
            for metric, label, value, unit, scale in _record_candidates(
                result, snapshot
            ):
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
                        "workout_exercise_id": result.workout_exercise_id,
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
