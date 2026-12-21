from fastapi import APIRouter, Depends, FastAPI, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import User
from app.dependencies import get_current_user, get_db, require_current_user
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
    workout_publication,
)
from app.services import visits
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
    dashboard_data["visit"] = await visits.read(db, current_user.id)
    progress_service = ProgressService(db)
    dashboard_data.update(
        await progress_service.get_activity_calendar(
            current_user.id, timezone_name=current_user.timezone
        )
    )

    dashboard_data["week"] = await progress_service.training_week(
        current_user.id, dashboard_data["activity_end"], dashboard_data["timezone_name"]
    )
    return render(
        request,
        "home/dashboard.html",
        dashboard_data,
        active_page="dashboard",
        current_user=current_user,
    )


@router.get("/discover", response_class=HTMLResponse)
async def discover(
    request: Request, current_user: User = Depends(require_current_user)
):
    return render(
        request,
        "home/discover.html",
        active_page="discover",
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
    app.include_router(exercises.catalog_router)
    for resource, catalog in (
        ("programs", program.catalog_router),
        ("workouts", workout_publication.catalog_router),
    ):
        app.include_router(catalog, prefix=f"/discover/{resource}")
        app.include_router(
            catalog, prefix=f"/{resource}/discover", include_in_schema=False
        )
    app.include_router(exercises.router)
    app.include_router(progress.router)
    app.include_router(program.router)
    app.include_router(workout_publication.router)
    app.include_router(workout.library_router)
    app.include_router(
        workout.router,
        prefix="/programs/{program_id}",
        dependencies=[Depends(workout.program_path)],
    )
    app.include_router(workout.router)
    app.include_router(sessions.router)
