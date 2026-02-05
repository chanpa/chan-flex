from fastapi import FastAPI

from app import middleware, routes


def create_app() -> FastAPI:
    app = FastAPI()

    middleware.register_middleware(app)
    routes.register_routes(app)

    return app


app = create_app()
