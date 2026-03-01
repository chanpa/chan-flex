from fastapi import APIRouter, Depends, FastAPI, Request
from fastapi.responses import HTMLResponse
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models import Exercise, Program, User, Workout
from app.dependencies import get_current_user, get_db
from app.frontend import render
from app.repositories.session_repo import SessionRepository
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

    # Fetch stats
    program_count = await db.scalar(
        select(func.count(Program.id)).where(Program.user_id == current_user.id)
    )
    workout_count = await db.scalar(
        select(func.count(Workout.id))
        .join(Program)
        .where(Program.user_id == current_user.id)
    )
    exercise_count = await db.scalar(select(func.count(Exercise.id)))

    # Most recently updated program
    result = await db.execute(
        select(Program)
        .where(Program.user_id == current_user.id)
        .options(selectinload(Program.workouts))
        .order_by(Program.updated_at.desc())
        .limit(1)
    )
    recent_program = result.scalar_one_or_none()

    recent_sessions = await SessionRepository(db).get_all_for_user(
        current_user.id, limit=3
    )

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
