from collections import Counter
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import User
from app.dependencies import get_db, require_current_user
from app.frontend import render
from app.routes.progress_navigation import ProgressNavigation, resolve_tab
from app.services.muscles import muscle_palette
from app.services.progress import ProgressService
from app.services.timezones import local_datetime, local_today
from app.services.workout_history import finished_session_totals

router = APIRouter(prefix="/progress", tags=["progress"])


@router.get("", response_class=HTMLResponse)
@router.get("/exercises", response_class=HTMLResponse)
@router.get("/programs", response_class=HTMLResponse)
@router.get("/workouts", response_class=HTMLResponse)
async def overview(
    request: Request,
    tab: str = "overview",
    range: str = "3m",
    start: date | None = None,
    end: date | None = None,
    bucket: str = "weekly",
    focus_start: date | None = None,
    focus_end: date | None = None,
    calendar: bool = False,
    q: str | None = None,
    exercise_id: str | None = None,
    program_id: str | None = None,
    run_id: str | None = None,
    workout_id: str | None = None,
    metric: str | None = None,
    return_to: str | None = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    tab = resolve_tab(request.url.path, tab)
    partial = request.headers.get("HX-Request") == "true"
    if tab == "programs":
        data = await ProgressService(db).get_program_progress(
            current_user.id,
            program_id=program_id,
            run_id=run_id,
            range_key=range,
            start_date=start,
            end_date=end,
            metric=metric or "sessions",
            timezone_name=current_user.timezone,
            focus_start=focus_start,
            focus_end=focus_end,
        )
        if (program_id or run_id) and data["program"] is None:
            raise HTTPException(status_code=404, detail="Program not found")
        template = "progress/_programs.html" if partial else "progress/overview.html"
    elif tab == "exercises":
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
        template = "progress/_exercise.html" if partial else "progress/exercises.html"
    elif tab == "workouts":
        data = await ProgressService(db).get_workout_progress(
            current_user.id,
            workout_id,
            range_key=range,
            start_date=start,
            end_date=end,
            metric=metric or "volume",
            timezone_name=current_user.timezone,
        )
        if workout_id is not None and data["workout"] is None:
            raise HTTPException(status_code=404, detail="Workout not found")
        template = "progress/_workouts.html" if partial else "progress/workouts.html"
    else:
        data = await ProgressService(db).get_overview(
            current_user.id,
            range_key=range,
            start_date=start,
            end_date=end,
            bucket=bucket,
            metric=metric or "sessions",
            timezone_name=current_user.timezone,
            focus_start=focus_start,
            focus_end=focus_end,
        )
        template = "progress/_overview.html" if partial else "progress/overview.html"

    data["muscle_palette"] = muscle_palette
    data["tab"] = tab
    data["progress_nav"] = ProgressNavigation(tab, data, return_to)
    if tab in {"overview", "programs"}:
        data["selection"] = data["progress_nav"].selected_period(data, calendar)
    if data.get("history_sessions") or data.get("focus_sessions"):
        data["today"] = local_today(current_user.timezone)
        if tab == "overview":
            # The calendar can select a day outside the chart's record scope.
            counts = data["focus_record_counts"]
        elif tab == "exercises":
            counts = {
                point["session_id"]: len(point["records"]) for point in data["points"]
            }
        else:
            counts = Counter(record["session_id"] for record in data["scope_records"])

        def row(session):
            return {
                "session": session,
                "date": local_datetime(
                    session.finished_at, current_user.timezone
                ).date(),
                "totals": finished_session_totals(session),
                "record_count": counts[session.id],
            }

        data["session_rows"] = [
            row(session) for session in data.get("history_sessions", ())
        ]
        data["focus_rows"] = [
            row(session) for session in data.get("focus_sessions", ())
        ]
    response = render(
        request,
        template,
        data,
        current_user=current_user,
        active_page="progress",
    )
    # A history navigation to a pushed URL needs the full page, never the cached fragment.
    response.headers.add_vary_header("HX-Request")
    return response
