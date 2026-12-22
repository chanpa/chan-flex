import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import User
from app.repositories.user_repo import UserRepository

logger = logging.getLogger("uvicorn.error")


async def get_db(request: Request) -> AsyncGenerator[AsyncSession, None]:
    async with request.app.state.sessions() as session:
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
    # Dashboard and Library Current already load their Active Sessions.
    if (
        request.method == "GET"
        and request.url.path not in ("/", "/programs", "/exercises/search")
        and request.headers.get("HX-Request") != "true"
        and request.query_params.get("count_only") != "true"
    ):
        user, request.state.resume_sessions = await ur.get_for_navigation(user_id)
        return user
    return await ur.get_by_id(user_id)


async def get_error_page_user(request: Request) -> User | None:
    if not request.scope.get("session", {}).get("user_id"):
        return None

    try:
        async with asynccontextmanager(get_db)(request) as db:
            return await get_current_user(request, db)
    except Exception:
        logger.debug("Could not resolve identity for HTTP error page", exc_info=True)
        return None


async def require_current_user(
    user: User | None = Depends(get_current_user),
) -> User:
    """Use this on routes that require login. Raises 403 if not logged in."""
    if not user:
        raise HTTPException(status_code=403, detail="Login required")
    return user
