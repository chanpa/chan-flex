from collections.abc import Awaitable, Callable

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Program
from app.repositories.program_repo import ProgramRepository
from app.repositories.workout_repo import WorkoutRepository
from app.schemas.workout import WorkoutCreate
from app.services.user_writes import lock_user_writes


class PlanNotFound(Exception):
    pass


class PlanUnavailable(Exception):
    pass


class InvalidWorkout(Exception):
    def __init__(self, program: Program, message: str):
        super().__init__(message)
        self.program = program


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

    async def _lock_owned_program(self, user_id: str, program_id: str) -> Program:
        await lock_user_writes(self.db, user_id)
        program = await ProgramRepository(self.db).get_by_id(
            program_id, user_id, fresh=True
        )
        if program is None:
            raise PlanNotFound("Program not found")
        return program
