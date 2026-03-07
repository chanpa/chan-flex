from fastapi import APIRouter, Depends, FastAPI, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import User
from app.dependencies import get_current_user, get_db
from app.frontend import render
from app.repositories.exercise_repo import ExerciseRepository
from app.repositories.program_repo import ProgramRepository
from app.repositories.session_repo import SessionRepository
from app.repositories.workout_repo import WorkoutRepository
from app.routes import auth, exercises, program, sessions, user, workout

router = APIRouter()


@router.get("/", response_class=HTMLResponse)
async def root(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User | None = Depends(get_current_user),
):
    if not current_user:
        return render(request, "home/landing.html", current_user=current_user)

    program_repo = ProgramRepository(db)
    program_count = await program_repo.get_program_count(current_user.id)
    recent_program = await program_repo.get_most_recent_program(current_user.id)

    workout_repo = WorkoutRepository(db)
    workout_count = await workout_repo.get_workout_count(current_user.id)

    exercise_repo = ExerciseRepository(db)
    exercise_count = await exercise_repo.get_exercise_count()

    session_repo = SessionRepository(db)
    recent_sessions = await session_repo.get_all_for_user(current_user.id, limit=3)

    return render(
        request,
        "home/dashboard.html",
        {
            "program_count": program_count,
            "workout_count": workout_count,
            "exercise_count": exercise_count,
            "recent_program": recent_program,
            "recent_sessions": recent_sessions,
        },
        current_user=current_user,
    )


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
    app.include_router(sessions.router)
