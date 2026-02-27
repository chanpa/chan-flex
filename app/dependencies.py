import logging
from collections.abc import AsyncGenerator
from fastapi import HTTPException, Request, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.db import users, AsyncSessionLocal
from app.db.users import User


logger = logging.getLogger("uvicorn.error")


async def get_db() -> AsyncGenerator[AsyncSession,  None]:
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


async def get_current_user(request: Request, database = Depends(get_db)) -> User:
    user_id = request.session.get("user_id")
    if not user_id:
        raise HTTPException(status_code=401, detail="Not authenticated")

    user = await users.get_by_id(user_id, database)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    
    return user
