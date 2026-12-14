from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert as postgresql_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models import Exercise, ExerciseMuscle
from app.db.models.exercise import (
    ActivityType,
    Equipment,
    ExerciseCategory,
    ExerciseType,
    MuscleGroup,
)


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
        exercise_type: ExerciseType | None = None,
        activity_type: ActivityType | None = None,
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
        if exercise_type:
            query = query.where(Exercise.exercise_type == exercise_type)
        if activity_type:
            query = query.where(Exercise.activity_type == activity_type)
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

    async def create(self, data: dict, user_id: str | None) -> str | None:
        """Return the new Exercise ID, or None if the name is already in use."""
        insert = {
            "postgresql": postgresql_insert,
            "sqlite": sqlite_insert,
        }[self.session.get_bind().dialect.name]
        values = {**data}
        muscles = values.pop("muscles")
        statement = (
            insert(Exercise)
            .values(**values, created_by=user_id)
            .on_conflict_do_nothing(index_elements=[Exercise.name])
            .returning(Exercise.id)
        )
        exercise_id = await self.session.scalar(statement)
        if exercise_id is None:
            return None

        self.session.add_all(
            ExerciseMuscle(exercise_id=exercise_id, **muscle) for muscle in muscles
        )
        return exercise_id
