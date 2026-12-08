import logging
from contextlib import asynccontextmanager
from functools import lru_cache
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException
from fastapi.requests import Request
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.exceptions import HTTPException as StarletteHTTPException

from app import config, middleware, routes
from app.auth.adapters import get_auth_adapter
from app.dependencies import get_db
from app.frontend import render

logger = logging.getLogger("uvicorn.error")
ERROR_MESSAGES = {
    400: ("Bad Request", "Something was wrong with your request."),
    401: ("Not Authenticated", "You need to be signed in to do that."),
    403: ("Login Required", "You need to be signed in to access this page."),
    404: ("Not Found", "The page you're looking for doesn't exist."),
    405: ("Not Allowed", "That action isn't allowed here."),
    422: ("Invalid Data", "The data you submitted wasn't valid."),
    500: ("Server Error", "Something went wrong on our end. Try again in a moment."),
}


@lru_cache
def get_settings() -> config.Settings:
    return config.Settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    get_auth_adapter()
    yield


async def healthz(db: AsyncSession = Depends(get_db)):
    await db.execute(text("SELECT 1"))
    return {"status": "ok"}


def create_app() -> FastAPI:
    app = FastAPI(lifespan=lifespan)

    app.mount(
        "/static",
        StaticFiles(directory=Path(__file__).parent / "frontend/static"),
        name="static",
    )
    middleware.register_middleware(app)
    routes.register_routes(app)
    app.add_api_route("/healthz", healthz, include_in_schema=False)

    return app


app = create_app()


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    current_user = None
    try:
        from app.dependencies import get_db
        from app.repositories.user_repo import UserRepository

        async for db in get_db():
            user_id = request.session.get("user_id")
            if user_id:
                current_user = await UserRepository(db).get_by_id(user_id)
    except Exception:
        pass

    title, message = ERROR_MESSAGES.get(exc.status_code, ("Error", str(exc.detail)))
    return render(
        request,
        "error.html",
        {"status_code": exc.status_code, "title": title, "message": message},
        current_user=current_user,
        status_code=exc.status_code,
    )
