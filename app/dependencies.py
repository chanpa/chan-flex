import logging
from collections.abc import AsyncGenerator

from fastapi import Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import AsyncSessionLocal
from app.db.models import User
from app.repositories.user_repo import UserRepository

logger = logging.getLogger("uvicorn.error")


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


async def get_current_user(
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> User | None:
    user_id = request.session.get("user_id")
    if not user_id:
        return None
    ur = UserRepository(db)
    return await ur.get_by_id(user_id)


async def require_current_user(
    user: User | None = Depends(get_current_user),
) -> User:
    """Use this on routes that require login. Raises 403 if not logged in."""
    if not user:
        raise HTTPException(status_code=403, detail="Login required")
    return user
