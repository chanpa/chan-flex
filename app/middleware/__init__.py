import logging
import os

from fastapi import FastAPI
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from starlette.middleware.sessions import SessionMiddleware

from app import is_prod

logger = logging.getLogger("uvicorn.error")


def register_middleware(app: FastAPI):
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=_get_allowed_hosts())
    app.add_middleware(
        SessionMiddleware,
        secret_key=os.getenv("SECRET_KEY"),
        session_cookie="session",
        max_age=60 * 60 * 24 * 7,
        https_only=is_prod(),
        same_site="lax",
    )


def _get_allowed_hosts():
    _is_prod = is_prod()
    logger.info(f"{_is_prod=}")
    if _is_prod:
        return ["flex.chanpalizer.com"]
    else:
        return ["*"]
