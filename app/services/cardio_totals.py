from collections.abc import Iterable

from app.db.models import WorkoutSession
from app.services.cardio_efforts import recorded_cardio_efforts


def cardio_totals(sessions: Iterable[WorkoutSession]) -> dict[str, int | float]:
    """Total recorded duration (seconds), distance (km), and calories (kcal)."""
    totals: dict[str, int | float] = {}
    for session in sessions:
        for effort in recorded_cardio_efforts(session):
            result = effort.result
            totals["duration"] = totals.get("duration", 0) + result.duration_seconds
            calories = result.measurements.get("calories")
            if calories is not None:
                totals["calories"] = totals.get("calories", 0) + calories
            distance = effort.distance
            if distance is not None:
                totals["distance"] = totals.get("distance", 0) + distance.kilometres
    return totals
