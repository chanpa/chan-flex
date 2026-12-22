from dataclasses import dataclass

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert as postgresql_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.isometric_exercises import HOLDS
from app.services.exercise_revisions import official_id
from app.db.models import Exercise, ExerciseMuscle
from app.db.models.exercise import (
    ActivityType,
    Equipment,
    ExerciseCategory,
    ExerciseType,
    MuscleGroup,
)


@dataclass(kw_only=True)
class ExerciseFilters:
    type: ExerciseType | None = None
    search: str | None = None
    equipment: Equipment | None = None
    muscle: MuscleGroup | None = None
    category: ExerciseCategory | None = None
    activity_type: ActivityType | None = None
    timed: bool = False
    isometric: bool | None = None
    body_area: str | None = None
    tendon: str | None = None
    source: str | None = None

    def __post_init__(self):
        if self.type is ExerciseType.STRENGTH:
            self.activity_type = None
        elif self.type is ExerciseType.CARDIO:
            self.muscle = self.category = None
            self.isometric = None
            self.body_area = self.tendon = None


def visible_to(user_id: str):
    return Exercise.is_shared | (Exercise.created_by == user_id)


def _official_exercises(keys: list[str]):
    return Exercise.official_key.in_(keys) | Exercise.id.in_(
        [official_id(key) for key in keys]
    )


class ExerciseRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    def _matching(self, filters: ExerciseFilters, scope):
        query = select(Exercise).where(scope)
        if filters.isometric is not None:
            isometric = _official_exercises(
                [hold.key for hold in HOLDS] + ["Plank", "Side Plank"]
            )
            # IS NOT TRUE also includes Community Exercises with a NULL official key.
            query = query.where(
                isometric if filters.isometric else isometric.is_not(True)
            )
        if filters.body_area or filters.tendon:
            keys = [
                hold.key
                for hold in HOLDS
                if (not filters.body_area or filters.body_area == hold.focus.area)
                and (not filters.tendon or filters.tendon == hold.focus.tendon)
            ]
            query = query.where(_official_exercises(keys))
        if filters.timed:
            query = query.where(Exercise.strength_unit == "seconds")
        if filters.muscle:
            query = query.join(ExerciseMuscle).where(
                ExerciseMuscle.muscle == filters.muscle
            )
        if filters.equipment:
            query = query.where(Exercise.equipment == filters.equipment)
        if filters.category:
            query = query.where(Exercise.category == filters.category)
        if filters.type:
            query = query.where(Exercise.exercise_type == filters.type)
        if filters.activity_type:
            query = query.where(Exercise.activity_type == filters.activity_type)
        if filters.search:
            label = Exercise.name + " by " + Exercise.public_author
            pattern = f"%{filters.search}%"
            query = query.where(Exercise.name.ilike(pattern) | label.ilike(pattern))
        return query.order_by(Exercise.name, Exercise.id)

    async def quick_matches(
        self, filters: ExerciseFilters, user_id: str
    ) -> list[Exercise]:
        query = self._matching(filters, visible_to(user_id) & ~Exercise.is_archived)
        if filters.search:
            exact = func.lower(Exercise.name) == func.lower(filters.search)
            query = query.order_by(None).order_by(
                exact.desc(), Exercise.name, Exercise.id
            )
        return list(await self.session.scalars(query.limit(10)))

    async def get_all(
        self,
        filters: ExerciseFilters | None = None,
        *,
        owner_id: str | None = None,
        archived: bool = False,
        offset: int = 0,
        limit: int = 20,
    ) -> tuple[list[Exercise], int]:
        scope = (
            Exercise.is_shared & ~Exercise.is_archived
            if owner_id is None
            else (
                ~Exercise.is_shared
                & (Exercise.created_by == owner_id)
                & Exercise.is_archived.is_(archived)
            )
        )
        if owner_id is None and filters:
            if filters.source == "official":
                scope &= Exercise.created_by.is_(None)
            elif filters.source == "community":
                scope &= Exercise.created_by.is_not(None)
        query = self._matching(filters or ExerciseFilters(), scope)
        count_query = select(func.count()).select_from(query.order_by(None).subquery())
        total = await self.session.scalar(count_query)

        results = await self.session.execute(
            query.options(selectinload(Exercise.muscles)).offset(offset).limit(limit)
        )
        return results.scalars().all(), total

    async def published_source_ids(
        self, user_id: str, exercise_ids: list[str]
    ) -> set[str]:
        query = select(Exercise.source_id).where(
            Exercise.created_by == user_id,
            Exercise.is_shared,
            ~Exercise.is_archived,
            Exercise.source_id.in_(exercise_ids),
        )
        return set(await self.session.scalars(query))

    async def get_exercise_count(self) -> int:
        return await self.session.scalar(
            select(func.count(Exercise.id)).where(
                Exercise.is_shared, ~Exercise.is_archived
            )
        )

    async def get_by_id(
        self, exercise_id: str, user_id: str | None = None
    ) -> Exercise | None:
        result = await self.session.execute(
            select(Exercise)
            .options(selectinload(Exercise.muscles))
            .where(
                Exercise.id == exercise_id,
                visible_to(user_id) if user_id else Exercise.is_shared,
            )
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
            .values(**values, created_by=user_id, is_shared=user_id is None)
            .on_conflict_do_nothing()
            .returning(Exercise.id)
        )
        exercise_id = await self.session.scalar(statement)
        if exercise_id is None:
            return None

        self.session.add_all(
            ExerciseMuscle(exercise_id=exercise_id, **muscle) for muscle in muscles
        )
        return exercise_id
