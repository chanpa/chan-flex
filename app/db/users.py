from datetime import datetime, timezone
from uuid import uuid4, UUID
from sqlalchemy import Boolean, Column, DateTime, String, select
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from app.db import Base


class User(Base):
    __tablename__ = "users"
    id = Column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid4()),
        unique=True,
        index=True,
    )
    google_id = Column(String, unique=True, nullable=False)
    email = Column(String, unique=True, nullable=False)
    email_verified = Column(Boolean)
    name = Column(String)
    picture_url = Column(String)
    created_at = Column(DateTime, default=datetime.now(timezone.utc))
    last_login_at = Column(DateTime, onupdate=datetime.now(timezone.utc))


async def get_by_id(user_id: UUID, database: AsyncSession) -> User | None:
    return await database.get(User, user_id)


async def get_by_google_id(google_id: str, database: AsyncSession) -> User | None:
    result = await database.execute(
        select(User).where(User.google_id == google_id)
    )
    return result.scalar_one_or_none()


async def upsert_user(user_info: dict, database: AsyncSession):
    google_id = user_info["sub"]
    user = await get_by_google_id(google_id, database)
    if not user:
        user = User(google_id=google_id)

    user.email = user_info["email"]
    user.email_verified = user_info.get("email_verified")
    user.name = user_info.get("name")
    user.picture_url = user_info.get("picture")
    user.last_login_at = datetime.now(timezone.utc)

    database.add(user)
    await database.commit()
    await database.refresh(user)
    return user
