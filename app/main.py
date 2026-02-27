import logging
from contextlib import asynccontextmanager
from functools import lru_cache
from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app import config, middleware, routes
from app.db import Base, engine


logger = logging.getLogger("uvicorn.error")


@lru_cache
def get_settings() -> config.Settings:
    return config.Settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        
    yield


def create_app() -> FastAPI:
    app = FastAPI(lifespan=lifespan)
    
    app.mount("/static", StaticFiles(directory=Path(__file__).parent / "frontend/static"), name="static")
    middleware.register_middleware(app)
    routes.register_routes(app)

    return app


app = create_app()
