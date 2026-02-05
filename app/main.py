from fastapi import FastAPI

from app import routes


def create_app() -> FastAPI:
    app = FastAPI()

    routes.register_routes(app)

    return app


app = create_app()
