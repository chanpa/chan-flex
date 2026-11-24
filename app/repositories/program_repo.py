from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models import Program, Workout, WorkoutExercise


class ProgramRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    def _base_query(self):
        return select(Program).options(
            selectinload(Program.workouts).selectinload(
                Workout.exercises.and_(WorkoutExercise.is_archived.is_(False))
            )
        )

    async def get_all_for_user(self, user_id: str) -> list[Program]:
        result = await self.session.execute(
            self._base_query()
            .where(Program.user_id == user_id)
            .order_by(Program.created_at.desc())
        )
        return result.scalars().all()

    async def get_by_id(self, program_id: str, user_id: str) -> Program | None:
        result = await self.session.execute(
            self._base_query().where(
                Program.id == program_id, Program.user_id == user_id
            )
        )
        return result.scalar_one_or_none()

    async def get_program_count(self, user_id: str) -> int:
        return await self.session.scalar(
            select(func.count(Program.id)).where(Program.user_id == user_id)
        )

    async def get_most_recent_program(self, user_id: str) -> Program:
        result = await self.session.execute(
            self._base_query()
            .where(Program.user_id == user_id)
            .order_by(Program.updated_at.desc())
            .limit(1)
        )
        return result.scalar_one_or_none()

    async def create(
        self,
        user_id: str,
        name: str,
        description: str | None,
        duration_weeks: int | None,
    ) -> Program:
        program = Program(
            user_id=user_id,
            name=name,
            description=description,
            duration_weeks=duration_weeks,
        )
        self.session.add(program)
        await self.session.flush()
        await self.session.refresh(program)
        return program

    async def delete(self, program: Program) -> None:
        await self.session.delete(program)
