from collections.abc import Awaitable, Callable, Iterable
from datetime import UTC, date, datetime

from sqlalchemy import exists, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import (
    Program,
    ProgramRun,
    User,
    Workout,
    WorkoutExercise,
    WorkoutSession,
)
from app.db.models.program import WEEKDAYS
from app.repositories.exercise_repo import ExerciseRepository
from app.repositories.program_repo import ProgramRepository
from app.repositories.workout_repo import WorkoutRepository
from app.schemas.workout import WorkoutCreate, WorkoutExerciseCreate
from app.services.cardio_targets import (
    PrescriptionValues,
    build_prescription,
    target_units,
)
from app.services.user_writes import lock_user_writes


class PlanNotFound(Exception):
    pass


class PlanUnavailable(Exception):
    pass


class PlanHasActiveSession(Exception):
    pass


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
        program = await self._lock_owned_program(user_id, program_id)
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

    async def complete_run(self, user_id: str, program_id: str, run_id: str) -> None:
        program = await self._lock_owned_program(user_id, program_id)
        if program.is_archived:
            return
        run = await ProgramRepository(self.db).get_open_run(program_id)
        if await self._has_active_session(program_id):
            raise PlanHasActiveSession(
                "Finish or abandon the Active Session before completing this Run."
            )
        if program.following_paused or run_id != (run.id if run else "new"):
            raise PlanUnavailable("The current Run has changed.")
        await self._end_run(user_id, program_id, run, completed=True)
        program.is_archived = True
        await self.db.commit()

    async def _end_run(
        self,
        user_id: str,
        program_id: str,
        run: ProgramRun | None,
        *,
        completed: bool = False,
    ) -> None:
        if run is None:
            run = ProgramRun(program_id=program_id)
            self.db.add(run)
        user = await self.db.get(User, user_id)
        run.end(
            datetime.now(UTC).replace(tzinfo=None), user.timezone, completed=completed
        )

    @staticmethod
    def _check_attempt(program: Program, expected_run: str | None) -> None:
        run = program.current_run
        if expected_run is not None and expected_run != (run.id if run else "new"):
            raise PlanUnavailable("The current Run has changed.")

    async def _check_archive_allowed(
        self, program_id: str, workout_id: str | None = None
    ) -> None:
        if await self._has_active_session(program_id, workout_id):
            raise PlanHasActiveSession(
                "Finish or abandon the Active Session before archiving this plan."
            )

    async def archive_program(
        self, user_id: str, program_id: str, *, expected_run: str | None = None
    ) -> None:
        program = await self._lock_owned_program(user_id, program_id)
        if not program.is_archived:
            await self._check_archive_allowed(program_id)
            self._check_attempt(program, expected_run)
            if not program.following_paused:
                await self._end_run(user_id, program.id, program.current_run)
            program.is_archived = True
        await self.db.commit()

    async def set_workout_archived(
        self, user_id: str, program_id: str, *, workout_id: str, archived: bool
    ) -> None:
        await self._lock_owned_program(user_id, program_id)
        workout = await self._get_workout(workout_id, program_id)
        if archived and not workout.is_archived:
            await self._check_archive_allowed(program_id, workout_id)
        workout.is_archived = archived
        await self.db.commit()

    async def set_run_paused(
        self, user_id: str, program_id: str, *, paused: bool, today: date
    ) -> None:
        program = await self._lock_owned_program(user_id, program_id)
        run = program.current_run
        if paused and await self._has_active_session(program_id):
            raise PlanHasActiveSession(
                "Finish or abandon the Active Session before pausing."
            )
        if (
            program.is_archived
            or program.following_paused
            or not run
            or not run.started_on
        ):
            raise PlanUnavailable(
                "Only a started, followed Program can be paused or resumed."
            )
        if paused:
            run.pause(today)
        else:
            run.resume(today)
        await self.db.commit()

    async def set_following(
        self,
        user_id: str,
        program_id: str,
        *,
        following: bool,
        expected_run: str | None = None,
    ) -> None:
        program = await self._lock_owned_program(user_id, program_id)
        if program.is_archived or not program.is_created:
            raise PlanUnavailable(
                "Only an unarchived Program you created can change following here."
            )
        if program.following_paused == (not following):
            await self.db.commit()
            return

        self._check_attempt(program, expected_run)
        if following:
            self.db.add(ProgramRun(program_id=program_id))
        else:
            if await self._has_active_session(program_id):
                raise PlanHasActiveSession(
                    "Finish or abandon the Active Session before stopping following."
                )
            run = await ProgramRepository(self.db).get_open_run(program_id)
            await self._end_run(user_id, program_id, run)
        program.following_paused = not following
        await self.db.commit()

    async def _has_active_session(
        self, program_id: str, workout_id: str | None = None
    ) -> bool:
        active = (
            select(WorkoutSession.id)
            .join(WorkoutSession.workout)
            .where(
                Workout.program_id == program_id,
                WorkoutSession.finished_at.is_(None),
            )
        )
        if workout_id is not None:
            active = active.where(Workout.id == workout_id)
        return bool(await self.db.scalar(select(exists(active))))

    async def _lock_editable_workout(
        self, user_id: str, program_id: str, workout_id: str
    ) -> None:
        program = await self._lock_owned_program(user_id, program_id)
        workout = await self._get_workout(workout_id, program_id)
        if not workout.is_available_in(program):
            raise PlanUnavailable("Restore the plan before editing it.")

    async def _lock_program_for_settings(
        self, user_id: str, program_id: str
    ) -> Program:
        program = await self._lock_owned_program(user_id, program_id)
        if program.is_archived:
            raise PlanNotFound("Program not found")
        return program

    async def _lock_owned_program(self, user_id: str, program_id: str) -> Program:
        await lock_user_writes(self.db, user_id)
        program = await ProgramRepository(self.db).get_by_id(
            program_id, user_id, fresh=True
        )
        if program is None:
            raise PlanNotFound("Program not found")
        return program

    async def _get_workout(self, workout_id: str, program_id: str) -> Workout:
        workout = await WorkoutRepository(self.db).get_by_id(
            workout_id, program_id, fresh=True
        )
        if workout is None:
            raise PlanNotFound("Workout not found")
        return workout
