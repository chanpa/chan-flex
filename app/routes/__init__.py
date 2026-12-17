from fastapi import APIRouter, Depends, FastAPI, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import User
from app.dependencies import get_current_user, get_db
from app.frontend import render
from app.routes import (
    auth,
    exercises,
    program,
    progress,
    sessions,
    settings,
    user,
    workout,
)
from app.services.dashboard import DashboardService
from app.services.progress import ProgressService

router = APIRouter()


@router.get("/", response_class=HTMLResponse)
async def root(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User | None = Depends(get_current_user),
):
    if not current_user:
        return render(request, "home/landing.html", current_user=current_user)

    dashboard_data = await DashboardService(db).get_data(
        current_user.id, current_user.timezone
    )
    activity_data = await ProgressService(db).get_overview(
        current_user.id,
        range_key="1y",
        timezone_name=current_user.timezone,
    )
    dashboard_data.update(
        activity_days=activity_data["activity_days"],
        activity_weeks=activity_data["activity_weeks"],
        activity_start=activity_data["activity_start"],
        activity_end=activity_data["activity_end"],
        timezone_name=activity_data["timezone_name"],
    )

    return render(
        request,
        "home/dashboard.html",
        dashboard_data,
        current_user=current_user,
    )


@router.get("/health")
def health():
    return {"ok": True}


def register_routes(app: FastAPI):
    app.include_router(router)
    app.include_router(user.router)
    app.include_router(settings.router)
    app.include_router(auth.router)
    app.include_router(exercises.router)
    app.include_router(progress.router)
    app.include_router(program.router)
    app.include_router(workout.router)
    app.include_router(sessions.router)
