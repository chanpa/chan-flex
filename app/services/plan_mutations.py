from collections.abc import Awaitable, Callable

from sqlalchemy import exists, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Program, ProgramRun, Workout, WorkoutSession
from app.repositories.exercise_repo import ExerciseRepository
from app.repositories.program_repo import ProgramRepository
from app.repositories.workout_repo import WorkoutRepository
from app.schemas.workout import WorkoutCreate, WorkoutExerciseCreate
from app.services.cardio_targets import build_prescription
from app.services.user_writes import lock_user_writes


class PlanNotFound(Exception):
    pass


class PlanUnavailable(Exception):
    pass


class PlanHasActiveSession(Exception):
    pass


class InvalidWorkout(Exception):
    def __init__(self, program: Program, message: str):
        super().__init__(message)
        self.program = program


class InvalidWorkoutExercise(Exception):
    def __init__(self, message: str):
        super().__init__(message)


class PlanMutations:
    def __init__(self, db: AsyncSession):
        self.db = db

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

        await WorkoutRepository(self.db).add_exercise(
            workout_id=workout_id,
            exercise_id=values.exercise_id,
            sets=prescription.sets,
            reps=prescription.reps,
            rest_seconds=prescription.rest_seconds,
            notes=values.notes,
            targets=prescription.targets,
        )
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

    async def set_archived(
        self,
        user_id: str,
        program_id: str,
        *,
        archived: bool,
        workout_id: str | None = None,
    ) -> None:
        program = await self._lock_owned_program(user_id, program_id)
        plan: Program | Workout = program
        if workout_id is not None:
            plan = await self._get_workout(workout_id, program_id)

        if archived and not plan.is_archived:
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
            if await self.db.scalar(select(exists(active))):
                raise PlanHasActiveSession(
                    "Finish or abandon the Active Session before archiving this plan."
                )

        if workout_id is None and archived != program.is_archived:
            await self._set_program_run_state(user_id, program, archived)

        plan.is_archived = archived
        await self.db.commit()

    async def _set_program_run_state(
        self, user_id: str, program: Program, archived: bool
    ) -> None:
        if archived:
            run = await self.db.scalar(
                select(ProgramRun).where(
                    ProgramRun.program_id == program.id, ProgramRun.is_closed.is_(False)
                )
            )
            if run is not None and run.started_on is not None:
                run.is_closed = True
            return

        if program.source_listing_id is not None and await ProgramRepository(
            self.db
        ).get_followed_copy(user_id, program.source_listing_id):
            raise PlanUnavailable("You already follow another copy of this Program.")

        has_closed_run = await self.db.scalar(
            select(
                exists().where(
                    ProgramRun.program_id == program.id,
                    ProgramRun.is_closed.is_(True),
                )
            )
        )
        open_run = await self.db.scalar(
            select(
                exists().where(
                    ProgramRun.program_id == program.id,
                    ProgramRun.is_closed.is_(False),
                )
            )
        )
        if has_closed_run and not open_run:
            self.db.add(ProgramRun(program_id=program.id))

    async def _lock_editable_workout(
        self, user_id: str, program_id: str, workout_id: str
    ) -> None:
        program = await self._lock_owned_program(user_id, program_id)
        workout = await self._get_workout(workout_id, program_id)
        if not workout.is_available_in(program):
            raise PlanUnavailable("Restore the plan before editing it.")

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
