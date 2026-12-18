from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI
from fastapi.requests import Request
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from starlette.exceptions import HTTPException as StarletteHTTPException

from app import config, middleware, routes
from app.dependencies import get_db, get_error_page_user
from app.frontend import render

ERROR_MESSAGES = {
    400: ("Bad Request", "Something was wrong with your request."),
    401: ("Not Authenticated", "You need to be signed in to do that."),
    403: ("Login Required", "You need to be signed in to access this page."),
    404: ("Not Found", "The page you're looking for doesn't exist."),
    405: ("Not Allowed", "That action isn't allowed here."),
    422: ("Invalid Data", "The data you submitted wasn't valid."),
    500: ("Server Error", "Something went wrong on our end. Try again in a moment."),
}


async def healthz(db: AsyncSession = Depends(get_db)):
    await db.execute(text("SELECT 1"))
    return {"status": "ok"}


async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    title, message = ERROR_MESSAGES.get(exc.status_code, ("Error", str(exc.detail)))
    return render(
        request,
        "error.html",
        {"status_code": exc.status_code, "title": title, "message": message},
        current_user=await get_error_page_user(request),
        status_code=exc.status_code,
        headers=exc.headers,
    )


def create_app(settings: config.Settings | None = None) -> FastAPI:
    settings = settings or config.load_settings()
    engine = create_async_engine(settings.database_url)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        try:
            yield
        finally:
            await engine.dispose()

    app = FastAPI(lifespan=lifespan)
    app.state.sessions = async_sessionmaker(engine, expire_on_commit=False)
    app.state.settings = settings

    app.mount(
        "/static",
        StaticFiles(directory=Path(__file__).parent / "frontend/static"),
        name="static",
    )
    middleware.register_middleware(app, settings)
    routes.register_routes(app)
    app.add_api_route("/healthz", healthz, include_in_schema=False)

    app.add_exception_handler(StarletteHTTPException, http_exception_handler)

    return app
