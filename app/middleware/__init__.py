import os

from fastapi import FastAPI
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from starlette.middleware.sessions import SessionMiddleware


def register_middleware(app: FastAPI):
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=_get_allowed_hosts())
    app.add_middleware(
        SessionMiddleware,
        secret_key=os.getenv("SECRET_KEY"),
        session_cookie="session",
        max_age=60 * 60 * 24 * 7,
        https_only=os.getenv("ENV", "dev") == "prod",
        same_site="lax",
    )


def _get_allowed_hosts():
    env = os.getenv("ENV", "dev")
    if env == "prod":
        return ["flex.chanpalizer.com"]
    else:
        return ["*"]
