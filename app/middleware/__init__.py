from fastapi import FastAPI
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from starlette.middleware.sessions import SessionMiddleware

from app.config import Settings


def register_middleware(app: FastAPI, settings: Settings):
    hosts = ["flex.chanpalizer.com"] if settings.production else ["*"]
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=hosts)
    app.add_middleware(
        SessionMiddleware,
        secret_key=settings.secret_key,
        session_cookie="session",
        max_age=60 * 60 * 24 * 7,
        https_only=settings.production,
        same_site="lax",
    )
