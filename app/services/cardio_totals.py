from collections.abc import Iterable

from app.db.models import WorkoutSession
from app.services.cardio_results import cardio_occurrences


def cardio_totals(sessions: Iterable[WorkoutSession]) -> dict[str, int | float]:
    """Total recorded duration (seconds), distance (km), and calories (kcal)."""
    totals: dict[str, int | float] = {}
    for session in sessions:
        occurrences = cardio_occurrences(session)
        for result in session.cardio_results:
            totals["duration"] = totals.get("duration", 0) + result.duration_seconds
            calories = result.measurements.get("calories")
            if calories is not None:
                totals["calories"] = totals.get("calories", 0) + calories
            distance = result.measurements.get("distance")
            occurrence = occurrences.get(result.workout_exercise_id, {})
            unit = (occurrence.get("measurement_units") or {}).get("distance")
            if distance is not None and unit in {"km", "m"}:
                totals["distance"] = totals.get("distance", 0) + (
                    distance / 1000 if unit == "m" else distance
                )
    return totals
