from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import User, Workout, WorkoutSession


class UserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, user_id: str) -> User | None:
        return await self.session.get(User, user_id)

    async def get_for_navigation(self, user_id: str):
        """Resolve the account and its resume links without loading prescriptions."""
        rows = await self.session.execute(
            select(
                User,
                WorkoutSession.id,
                WorkoutSession.started_at,
                WorkoutSession.workout_name,
                Workout.name,
                Workout.id,
                Workout.program_id,
            )
            .outerjoin(
                WorkoutSession,
                and_(
                    WorkoutSession.user_id == User.id,
                    WorkoutSession.finished_at.is_(None),
                ),
            )
            .outerjoin(Workout, Workout.id == WorkoutSession.workout_id)
            .where(User.id == user_id)
            .order_by(WorkoutSession.started_at.desc(), WorkoutSession.id)
        )
        user = None
        links = []
        for (
            user,
            session_id,
            started_at,
            snapshot,
            name,
            workout_id,
            program_id,
        ) in rows:
            if session_id:
                links.append(
                    {
                        "id": session_id,
                        "started_at": started_at,
                        "program_id": program_id,
                        "workout_id": workout_id,
                        "display_workout_name": snapshot or name,
                    }
                )
        return user, links

    async def get_by_google_id(self, google_id: str) -> User | None:
        result = await self.session.execute(
            select(User).where(User.google_id == google_id)
        )
        return result.scalar_one_or_none()

    async def upsert(self, userinfo: dict) -> User:
        user = await self.get_by_google_id(userinfo["sub"])
        if not user:
            user = User(google_id=userinfo["sub"])
            self.session.add(user)

        user.email = userinfo["email"]
        user.email_verified = userinfo.get("email_verified")
        user.name = userinfo.get("name")
        user.picture_url = userinfo.get("picture")

        await self.session.flush()
        await self.session.refresh(user)
        return user
