"""Interpret saved results using only the prescription captured at Session start."""

from dataclasses import dataclass
from fractions import Fraction

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.repositories.workout_repo import owned_workouts
from app.db.models import (
    CardioResult,
    Program,
    Workout,
    WorkoutExercise,
    WorkoutSession,
)
from app.services.cardio_results import CardioOccurrence
from app.services.workout_prescriptions import cardio_occurrences


@dataclass(frozen=True)
class RecordedDistance:
    value: int | float
    unit: str

    @property
    def kilometres(self):
        return self.value / 1000 if self.unit == "m" else self.value

    @property
    def metres_per_unit(self):
        return 1000 if self.unit == "km" else 1

    @property
    def exact_metres(self):
        # Preserve decimal milestones and proportional ties without float rounding.
        return Fraction(str(self.value)) * self.metres_per_unit


@dataclass(frozen=True)
class CardioEffort:
    result: CardioResult
    occurrence: CardioOccurrence | None

    @property
    def exercise_id(self):
        return self.occurrence.exercise_id if self.occurrence else None

    @property
    def activity_type(self):
        return self.occurrence.activity_type if self.occurrence else None

    def supports(self, name: str) -> bool:
        return (
            self.occurrence is not None
            and name in self.occurrence.supported_measurements
        )

    @property
    def distance(self) -> RecordedDistance | None:
        value = self.result.measurements.get("distance")
        unit = self.occurrence.units.get("distance") if self.occurrence else None
        if value is None or unit not in {"km", "m"}:
            return None
        return RecordedDistance(value, unit)


def recorded_cardio_efforts(session: WorkoutSession):
    """Keep unmatched results for additive totals, after prescription-ordered efforts."""
    results = {result.workout_exercise_id: result for result in session.cardio_results}
    for key, occurrence in cardio_occurrences(session).items():
        if key in results:
            yield CardioEffort(results.pop(key), occurrence)
    for result in results.values():
        yield CardioEffort(result, None)


async def finished_cardio_sessions(db, user_id, *, exercise_ids=None):
    match = None
    if exercise_ids is not None:
        match = CardioResult.workout_exercise.has(
            WorkoutExercise.exercise_id.in_(exercise_ids)
        )
    statement = (
        select(WorkoutSession, Workout, Program)
        .join(Workout, Workout.id == WorkoutSession.workout_id)
        .where(
            WorkoutSession.user_id == user_id,
            WorkoutSession.finished_at.is_not(None),
            WorkoutSession.cardio_results.any(match),
        )
        .options(selectinload(WorkoutSession.cardio_results))
        .order_by(WorkoutSession.finished_at, WorkoutSession.id)
    )
    return await db.execute(owned_workouts(statement, user_id))
