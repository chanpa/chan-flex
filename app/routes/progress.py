from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import User
from app.dependencies import get_db, require_current_user
from app.frontend import render
from app.services.progress import ProgressService

router = APIRouter(prefix="/progress", tags=["progress"])


@router.get("", response_class=HTMLResponse)
async def overview(
    request: Request,
    tab: str = "overview",
    range: str = "3m",
    start: date | None = None,
    end: date | None = None,
    bucket: str = "weekly",
    focus_start: date | None = None,
    focus_end: date | None = None,
    q: str = "",
    exercise_id: str | None = None,
    program_id: str | None = None,
    workout_id: str | None = None,
    metric: str | None = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    if tab == "programs":
        data = await ProgressService(db).get_program_progress(
            current_user.id,
            program_id=program_id,
            range_key=range,
            start_date=start,
            end_date=end,
            metric=metric or "sessions",
            timezone_name=current_user.timezone,
            focus_start=focus_start,
            focus_end=focus_end,
        )
        if program_id is not None and data["program"] is None:
            raise HTTPException(status_code=404, detail="Program not found")
        template = (
            "progress/_programs.html"
            if request.headers.get("HX-Request") == "true"
            else "progress/overview.html"
        )
        data["tab"] = "programs"
        return render(
            request,
            template,
            data,
            current_user=current_user,
            active_page="progress",
        )

    if tab == "exercises":
        data = await ProgressService(db).get_exercise_progress(
            current_user.id,
            exercise_id=exercise_id,
            query=q,
            program_id=program_id,
            workout_id=workout_id,
            range_key=range,
            start_date=start,
            end_date=end,
            timezone_name=current_user.timezone,
            metric=metric,
        )
        template = (
            "progress/_exercise.html"
            if request.headers.get("HX-Request") == "true"
            else "progress/exercises.html"
        )
        data["tab"] = "exercises"
        return render(
            request,
            template,
            data,
            current_user=current_user,
            active_page="progress",
        )

    data = await ProgressService(db).get_overview(
        current_user.id,
        range_key=range,
        start_date=start,
        end_date=end,
        bucket=bucket,
        timezone_name=current_user.timezone,
        focus_start=focus_start,
        focus_end=focus_end,
    )
    template = (
        "progress/_overview.html"
        if request.headers.get("HX-Request") == "true"
        else "progress/overview.html"
    )
    data["tab"] = "overview"
    return render(
        request,
        template,
        data,
        current_user=current_user,
        active_page="progress",
    )


@router.get("/workouts", response_class=HTMLResponse)
async def workout_progress(
    request: Request,
    workout_id: str | None = None,
    range: str = "3m",
    start: date | None = None,
    end: date | None = None,
    metric: str = "volume",
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    data = await ProgressService(db).get_workout_progress(
        current_user.id,
        workout_id,
        range_key=range,
        start_date=start,
        end_date=end,
        metric=metric,
        timezone_name=current_user.timezone,
    )
    if workout_id is not None and data["workout"] is None:
        raise HTTPException(status_code=404, detail="Workout not found")
    template = (
        "progress/_workouts.html"
        if request.headers.get("HX-Request") == "true"
        else "progress/workouts.html"
    )
    data["tab"] = "workouts"
    return render(
        request,
        template,
        data,
        current_user=current_user,
        active_page="progress",
    )
