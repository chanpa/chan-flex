"""Edit the active, ordered options of one freshly loaded and locked Workout."""

from collections.abc import Iterable
from itertools import groupby

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Exercise, Workout, WorkoutExercise
from app.repositories.exercise_repo import ExerciseRepository
from app.repositories.workout_repo import WorkoutRepository
from app.schemas.workout import WorkoutExerciseCreate
from app.services.cardio_targets import (
    PrescriptionValues,
    build_prescription,
    target_units,
)
from app.services.exercise_revisions import prescribed_exercise
from app.services.plan_writes import PlanNotFound, PlanUnavailable


def check_selection(exercise: Exercise, revision: object) -> None:
    if exercise.revisions and revision != str(exercise.revision_number):
        raise PlanUnavailable(
            "Review the current Exercise before adding it to this Workout."
        )


class WorkoutEditor:
    def __init__(self, db: AsyncSession, workout: Workout):
        self.db = db
        self.workout = workout
        self.groups = [
            list(options)
            for _, options in groupby(workout.exercises, key=lambda row: row.position)
        ]

    def _find(self, option_id: str) -> tuple[int, WorkoutExercise]:
        for index, group in enumerate(self.groups):
            for option in group:
                if option.id == option_id:
                    return index, option
        raise PlanNotFound("Exercise not found in workout")

    def _number_positions(self, positions: Iterable[int]) -> None:
        for position, group in zip(positions, self.groups, strict=True):
            for option in group:
                option.position = position

    def move(self, option_id: str, *, up: bool) -> None:
        index, _ = self._find(option_id)
        target = index + (-1 if up else 1)
        if 0 <= target < len(self.groups):
            # A move swaps existing positions, including any gaps in older plans.
            positions = [group[0].position for group in self.groups]
            self.groups.insert(target, self.groups.pop(index))
            self._number_positions(positions)

    async def remove(self, option_id: str) -> None:
        index, option = self._find(option_id)
        await WorkoutRepository(self.db).remove_exercise(option)
        self.groups[index].remove(option)
        if not self.groups[index]:
            self.groups.pop(index)
        self._number_positions(range(1, len(self.groups) + 1))

    def adopt(self, option_id: str, revision: str):
        _, option = self._find(option_id)
        exercise = option.exercise
        if (
            not exercise.revisions
            or exercise.is_archived
            or str(exercise.revision_number) != revision
        ):
            raise PlanUnavailable("Review the current Exercise before adopting.")
        self._retain(option, exercise.revisions[-1])

    @staticmethod
    def _retain(option: WorkoutExercise, details: dict):
        option.published_equipment = {
            "exercise": details,
            "requirements": details["requirements"],
        }

    async def prescribe(self, values: WorkoutExerciseCreate, user_id: str) -> None:
        original = self._find(values.edit_id)[1] if values.edit_id else None
        if original and original.exercise_id == values.exercise_id:
            exercise = prescribed_exercise(original)
        else:
            exercise = await ExerciseRepository(self.db).get_by_id(
                values.exercise_id, user_id
            )
            if exercise is None or exercise.is_archived:
                raise PlanNotFound("Exercise not found")
            check_selection(exercise, values.exercise_revision)
        prescription = build_prescription(exercise, values)
        option = self._option_for(values)
        if option is not original and exercise.revisions:
            self._retain(option, exercise.revisions[-1])
        _edit_prescription(option, prescription)
        option.notes = values.notes

    def _option_for(self, values: WorkoutExerciseCreate) -> WorkoutExercise:
        if values.edit_id:
            index, original = self._find(values.edit_id)
            if values.alternative_to:
                raise ValueError("Choose either edit or add alternative.")
            if original.exercise_id == values.exercise_id:
                return original
            # Earlier results must still resolve to the original Exercise.
            original.is_archived = True
            group = self.groups[index]
            group.remove(original)
            position = original.position
            option_index = original.option_index
        elif values.alternative_to:
            index, anchor = self._find(values.alternative_to)
            group = self.groups[index]
            position = anchor.position
            option_index = group[-1].option_index + 1
        else:
            position = self.groups[-1][0].position + 1 if self.groups else 1
            option_index = 0
            group = []
            self.groups.append(group)

        option = WorkoutExercise(
            workout_id=self.workout.id,
            exercise_id=values.exercise_id,
            position=position,
            option_index=option_index,
        )
        group.append(option)
        group.sort(key=lambda row: row.option_index)
        self.db.add(option)
        return option


def _edit_prescription(row: WorkoutExercise, prescription: PrescriptionValues) -> None:
    if row.measurement_units is not None and prescription.targets:
        # A copied target can have an unknown unit. Only new measurements get defaults.
        added = prescription.targets.keys() - (row.targets or {}).keys()
        row.measurement_units = (
            target_units(prescribed_exercise(row), added) | row.measurement_units
        )
    row.sets = prescription.sets
    row.reps = prescription.reps
    row.seconds = prescription.seconds
    row.load_kg = prescription.load_kg
    row.side = prescription.side
    row.rest_seconds = prescription.rest_seconds
    row.targets = prescription.targets
