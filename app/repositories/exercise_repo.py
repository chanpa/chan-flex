from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models import Exercise, ExerciseMuscle
from app.db.models.exercise import Equipment, ExerciseCategory, MuscleGroup


class ExerciseRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    def _base_query(self):
        return select(Exercise).options(selectinload(Exercise.muscles))

    async def get_all(
        self,
        *,
        muscle: MuscleGroup | None = None,
        equipment: Equipment | None = None,
        category: ExerciseCategory | None = None,
        search: str | None = None,
        offset: int = 0,
        limit: int = 20,
    ) -> tuple[list[Exercise], int]:
        query = self._base_query()

        if muscle:
            query = query.join(ExerciseMuscle).where(ExerciseMuscle.muscle == muscle)
        if equipment:
            query = query.where(Exercise.equipment == equipment)
        if category:
            query = query.where(Exercise.category == category)
        if search:
            query = query.where(Exercise.name.ilike(f"%{search}%"))

        # Get total count before applying pagination
        count_query = select(func.count()).select_from(query.subquery())
        total = await self.session.scalar(count_query)

        results = await self.session.execute(
            query.order_by(Exercise.name).offset(offset).limit(limit)
        )
        return results.scalars().all(), total

    async def get_exercise_count(self) -> int:
        return await self.session.scalar(select(func.count(Exercise.id)))

    async def get_by_id(self, exercise_id: str) -> Exercise | None:
        result = await self.session.execute(
            self._base_query().where(Exercise.id == exercise_id)
        )
        return result.scalar_one_or_none()

    async def get_by_name(self, name: str) -> Exercise | None:
        result = await self.session.execute(
            self._base_query().where(Exercise.name == name)
        )
        return result.scalar_one_or_none()

    async def create(self, data: dict, user_id: str) -> Exercise:
        muscles = data.pop("muscles")

        exercise = Exercise(**data, created_by=user_id)
        exercise.muscles = [ExerciseMuscle(**m) for m in muscles]

        self.session.add(exercise)
        await self.session.flush()
        await self.session.refresh(exercise)
        return exercise
