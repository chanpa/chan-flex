from collections.abc import Awaitable, Callable, Iterable

from sqlalchemy import exists, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import (
    Program,
    Workout,
    WorkoutExercise,
    WorkoutSession,
)
from app.db.models.program import WEEKDAYS
from app.repositories.exercise_repo import ExerciseRepository
from app.repositories.workout_repo import WorkoutRepository
from app.schemas.workout import WorkoutCreate, WorkoutExerciseCreate
from app.services.cardio_targets import (
    PrescriptionValues,
    build_prescription,
    target_units,
)
from app.services.plan_writes import (
    PlanNotFound,
    PlanUnavailable,
    PlanHasActiveSession,
    lock_owned_program,
)


class InvalidProgramSetting(Exception):
    pass


class InvalidWorkout(Exception):
    def __init__(self, program: Program, message: str):
        super().__init__(message)
        self.program = program


class InvalidWorkoutExercise(Exception):
    def __init__(self, message: str):
        super().__init__(message)


def _find_anchor(rows: list[WorkoutExercise], anchor_id: str) -> WorkoutExercise:
    for row in rows:
        if row.id == anchor_id:
            return row
    raise PlanNotFound("Exercise not found in workout")


def _edit_prescription(row: WorkoutExercise, prescription: PrescriptionValues) -> None:
    if row.measurement_units is not None and prescription.targets:
        # A copied target can have an unknown unit. Only new measurements get defaults.
        added = prescription.targets.keys() - (row.targets or {}).keys()
        row.measurement_units = (
            target_units(row.exercise, added) | row.measurement_units
        )
    row.sets = prescription.sets
    row.reps = prescription.reps
    row.rest_seconds = prescription.rest_seconds
    row.targets = prescription.targets


class PlanMutations:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def set_schedule(
        self, user_id: str, program_id: str, assignments: Iterable[tuple[str, object]]
    ) -> None:
        program = await self._lock_program_for_settings(user_id, program_id)
        available = {workout.id for workout in program.available_workouts}
        schedule = {}
        for day, workout_id in assignments:
            if (
                day not in WEEKDAYS
                or not isinstance(workout_id, str)
                or (workout_id and workout_id not in available)
            ):
                raise InvalidProgramSetting("Invalid weekday or Workout")
            if workout_id:
                schedule[day] = workout_id
        program.schedule = schedule
        await self.db.commit()

    async def set_rest_days(self, user_id: str, program_id: str, value: object) -> None:
        program = await self._lock_program_for_settings(user_id, program_id)
        if not isinstance(value, str) or (
            value and (not value.isdecimal() or len(value) > 6)
        ):
            raise InvalidProgramSetting("Enter 0 to 999999 whole rest days")
        program.rest_days = int(value) if value else None
        await self.db.commit()

    async def create_workout(
        self,
        user_id: str,
        program_id: str,
        read_workout: Callable[[], Awaitable[WorkoutCreate]],
    ) -> str:
        program = await lock_owned_program(self.db, user_id, program_id)
        if program.is_archived:
            raise PlanUnavailable("This program is archived.")

        try:
            values = await read_workout()
        except ValueError as exc:
            raise InvalidWorkout(program, str(exc)) from exc

        workout = await WorkoutRepository(self.db).create(
            program_id=program_id,
            name=values.name,
            day_number=len(program.workouts) + 1,
            notes=values.notes,
        )
        workout_id = workout.id
        await self.db.commit()
        return workout_id

    async def append_exercise(
        self,
        user_id: str,
        program_id: str,
        workout_id: str,
        read_exercise: Callable[[], Awaitable[WorkoutExerciseCreate]],
    ) -> None:
        await self._lock_editable_workout(user_id, program_id, workout_id)
        try:
            values = await read_exercise()
        except ValueError as exc:
            raise InvalidWorkoutExercise(str(exc)) from exc

        exercise = await ExerciseRepository(self.db).get_by_id(values.exercise_id)
        if exercise is None:
            raise PlanNotFound("Exercise not found")

        try:
            prescription = build_prescription(exercise, values)
        except ValueError as exc:
            raise InvalidWorkoutExercise(str(exc)) from exc

        repo = WorkoutRepository(self.db)
        position = None
        option_index = 0
        anchor_id = values.edit_id or values.alternative_to
        if anchor_id:
            rows = await repo.get_exercises(workout_id)
            anchor = _find_anchor(rows, anchor_id)
            position = anchor.position
            if values.edit_id:
                if values.alternative_to:
                    raise InvalidWorkoutExercise(
                        "Choose either edit or add alternative."
                    )
                if anchor.exercise_id == exercise.id:
                    _edit_prescription(anchor, prescription)
                    anchor.notes = values.notes
                    await self.db.commit()
                    return
                # A replacement needs a new identity for historical results.
                option_index = anchor.option_index
                anchor.is_archived = True
            else:
                option_index = 1 + max(
                    row.option_index for row in rows if row.position == position
                )

        await repo.add_exercise(
            position=position,
            option_index=option_index,
            workout_id=workout_id,
            exercise_id=values.exercise_id,
            sets=prescription.sets,
            reps=prescription.reps,
            rest_seconds=prescription.rest_seconds,
            notes=values.notes,
            targets=prescription.targets,
        )
        await self.db.commit()

    async def move_position(
        self,
        user_id: str,
        program_id: str,
        workout_id: str,
        anchor_id: str,
        *,
        up: bool,
    ) -> None:
        await self._lock_editable_workout(user_id, program_id, workout_id)
        rows = await WorkoutRepository(self.db).get_exercises(workout_id)
        anchor = _find_anchor(rows, anchor_id)
        positions = list(dict.fromkeys(row.position for row in rows))
        current = anchor.position
        target = positions.index(current) + (-1 if up else 1)
        if 0 <= target < len(positions):
            other = positions[target]
            for row in rows:
                if row.position == current:
                    row.position = other
                elif row.position == other:
                    row.position = current
        await self.db.commit()

    async def remove_exercise(
        self,
        user_id: str,
        program_id: str,
        workout_id: str,
        workout_exercise_id: str,
    ) -> None:
        await self._lock_editable_workout(user_id, program_id, workout_id)
        removed = await WorkoutRepository(self.db).remove_exercise(
            workout_exercise_id, workout_id
        )
        if not removed:
            raise PlanNotFound("Exercise not found in workout")
        await self.db.commit()

    async def set_workout_archived(
        self, user_id: str, program_id: str, *, workout_id: str, archived: bool
    ) -> None:
        await lock_owned_program(self.db, user_id, program_id)
        workout = await self._get_workout(workout_id, program_id)
        if archived and not workout.is_archived:
            active = select(WorkoutSession.id).where(
                WorkoutSession.workout_id == workout.id,
                WorkoutSession.finished_at.is_(None),
            )
            if await self.db.scalar(select(exists(active))):
                raise PlanHasActiveSession(
                    "Finish or abandon the Active Session before archiving this plan."
                )
        workout.is_archived = archived
        await self.db.commit()

    async def _lock_editable_workout(
        self, user_id: str, program_id: str, workout_id: str
    ) -> None:
        program = await lock_owned_program(self.db, user_id, program_id)
        workout = await self._get_workout(workout_id, program_id)
        if not workout.is_available_in(program):
            raise PlanUnavailable("Restore the plan before editing it.")

    async def _lock_program_for_settings(
        self, user_id: str, program_id: str
    ) -> Program:
        program = await lock_owned_program(self.db, user_id, program_id)
        if program.is_archived:
            raise PlanNotFound("Program not found")
        return program

    async def _get_workout(self, workout_id: str, program_id: str) -> Workout:
        workout = await WorkoutRepository(self.db).get_by_id(
            workout_id, program_id, fresh=True
        )
        if workout is None:
            raise PlanNotFound("Workout not found")
        return workout
