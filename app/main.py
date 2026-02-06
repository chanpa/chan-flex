from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app import middleware, routes


def create_app() -> FastAPI:
    app = FastAPI()
    
    app.mount("/static", StaticFiles(directory=Path(__file__).parent / "frontend/static"), name="static")
    middleware.register_middleware(app)
    routes.register_routes(app)

    return app


app = create_app()
