from datetime import datetime, timezone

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

    async def get_active_for_user(self, user_id: str) -> WorkoutSession | None:
        """Returns an in-progress session if one exists."""
        result = await self.session.execute(
            self._base_query().where(
                WorkoutSession.user_id == user_id,
                WorkoutSession.finished_at.is_(None),
            )
        )
        return result.scalar_one_or_none()

    async def start(
        self, user_id: str, workout_id: str, exercises: list[WorkoutExercise]
    ) -> WorkoutSession:
        ws = WorkoutSession(user_id=user_id, workout_id=workout_id)
        self.session.add(ws)
        await self.session.flush()

        # Pre-populate all sets from the workout prescription
        for we in exercises:
            for set_num in range(1, we.sets + 1):
                self.session.add(
                    SessionSet(
                        session_id=ws.id,
                        workout_exercise_id=we.id,
                        set_number=set_num,
                        completed=False,
                    )
                )
        await self.session.flush()
        await self.session.refresh(ws)
        return ws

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

    async def log_set(
        self, session_set_id, session_id, weight_kg, reps_completed, notes
    ):
        result = await self.session.execute(
            select(SessionSet).where(
                SessionSet.id == session_set_id,
                SessionSet.session_id == session_id,
            )
        )
        s = result.scalar_one_or_none()
        if not s:
            return None
        s.weight_kg = weight_kg
        s.reps_completed = reps_completed
        s.notes = notes
        s.completed = True
        s.completed_at = datetime.now(timezone.utc)
        return s

    async def finish(
        self, workout_session: WorkoutSession, notes: str | None = None
    ) -> WorkoutSession:
        workout_session.notes = notes
        workout_session.finished_at = datetime.now(timezone.utc)
        return workout_session

    async def delete(self, workout_session: WorkoutSession) -> None:
        await self.session.delete(workout_session)
