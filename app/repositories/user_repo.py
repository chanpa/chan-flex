from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import User


class UserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, user_id: str) -> User | None:
        return await self.session.get(User, user_id)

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
