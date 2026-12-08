from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models import Exercise, SessionSet, WorkoutExercise, WorkoutSession


class SessionRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    def _base_query(self):
        return select(WorkoutSession).options(
            selectinload(WorkoutSession.workout),
            selectinload(WorkoutSession.sets)
            .selectinload(SessionSet.workout_exercise)
            .selectinload(WorkoutExercise.exercise)
            .selectinload(Exercise.muscles),
        )

    async def get_by_id(self, session_id: str, user_id: str) -> WorkoutSession | None:
        result = await self.session.execute(
            select(WorkoutSession)
            .options(
                selectinload(WorkoutSession.workout),
                selectinload(WorkoutSession.sets)
                .selectinload(SessionSet.workout_exercise)
                .selectinload(WorkoutExercise.exercise)
                .selectinload(Exercise.muscles),
            )
            .where(
                WorkoutSession.id == session_id,
                WorkoutSession.user_id == user_id,
            )
        )
        return result.scalar_one_or_none()

    async def get_for_workout(
        self, workout_id: str, user_id: str
    ) -> list[WorkoutSession]:
        result = await self.session.execute(
            self._base_query()
            .where(
                WorkoutSession.workout_id == workout_id,
                WorkoutSession.user_id == user_id,
            )
            .order_by(WorkoutSession.started_at.desc())
        )
        return result.scalars().all()

    async def get_all_for_user(
        self, user_id: str, limit: int = 20
    ) -> list[WorkoutSession]:
        result = await self.session.execute(
            self._base_query()
            .where(WorkoutSession.user_id == user_id)
            .order_by(WorkoutSession.started_at.desc())
            .limit(limit)
        )
        return result.scalars().all()

    async def get_active_for_user(self, user_id: str) -> list[WorkoutSession]:
        result = await self.session.scalars(
            select(WorkoutSession)
            .options(selectinload(WorkoutSession.workout))
            .where(
                WorkoutSession.user_id == user_id,
                WorkoutSession.finished_at.is_(None),
            )
            .order_by(WorkoutSession.started_at.desc(), WorkoutSession.id)
        )
        return list(result)

    async def get_last_completed_for_workout(
        self,
        workout_id: str,
        user_id: str,
        exclude_session_id: str,
        before_finished_at: datetime | None = None,
    ) -> WorkoutSession | None:
        """Return the latest finished session, optionally before a given finish time."""
        query = (
            select(WorkoutSession)
            .options(
                selectinload(WorkoutSession.sets).selectinload(
                    SessionSet.workout_exercise
                )
            )
            .where(
                WorkoutSession.workout_id == workout_id,
                WorkoutSession.user_id == user_id,
                WorkoutSession.finished_at.is_not(None),
                WorkoutSession.id != exclude_session_id,
            )
        )
        if before_finished_at is not None:
            query = query.where(WorkoutSession.finished_at < before_finished_at)

        result = await self.session.execute(
            query.order_by(WorkoutSession.finished_at.desc()).limit(1)
        )
        return result.scalar_one_or_none()
