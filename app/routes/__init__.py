from fastapi import APIRouter, Depends, FastAPI, Request
from fastapi.responses import HTMLResponse

from app.db.models.user import User
from app.dependencies import get_current_user
from app.frontend import render
from app.routes import auth, exercises, program, user, workout

router = APIRouter()


@router.get("/", response_class=HTMLResponse)
def root(request: Request, current_user: User | None = Depends(get_current_user)):
    return render(request, "base.html", current_user=current_user)


@router.get("/health")
def health():
    return {"ok": True}


def register_routes(app: FastAPI):
    app.include_router(router)
    app.include_router(user.router)
    app.include_router(auth.router)
    app.include_router(exercises.router)
    app.include_router(program.router)
    app.include_router(workout.router)
