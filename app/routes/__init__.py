from fastapi import APIRouter, FastAPI
from app.routes import user


router = APIRouter()


@router.get("/")
def root():
    return {"hello": "dude"}


@router.get("/health")
def health():
    return {"ok": True}


def register_routes(app: FastAPI):
    app.include_router(router)
    app.include_router(user.router)
