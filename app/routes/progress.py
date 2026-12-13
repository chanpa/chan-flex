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
    range: str = "3m",
    start: date | None = None,
    end: date | None = None,
    bucket: str = "weekly",
    tab: str = "overview",
    program_id: str | None = None,
    metric: str = "sessions",
    focus_start: date | None = None,
    focus_end: date | None = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    service = ProgressService(db)
    selected_tab = tab if tab in {"overview", "programs"} else "overview"
    if selected_tab == "programs":
        data = await service.get_program_progress(
            current_user.id,
            program_id=program_id,
            range_key=range,
            start_date=start,
            end_date=end,
            metric=metric,
            timezone_name=current_user.timezone,
            focus_start=focus_start,
            focus_end=focus_end,
        )
        if program_id and data["program"] is None:
            raise HTTPException(status_code=404, detail="Program not found")
    else:
        data = await service.get_overview(
            current_user.id,
            range_key=range,
            start_date=start,
            end_date=end,
            bucket=bucket,
            timezone_name=current_user.timezone,
            focus_start=focus_start,
            focus_end=focus_end,
        )
    data["tab"] = selected_tab
    if request.headers.get("HX-Request") == "true":
        template = (
            "progress/_programs.html"
            if selected_tab == "programs"
            else "progress/_overview.html"
        )
    else:
        template = "progress/overview.html"
    return render(
        request,
        template,
        data,
        current_user=current_user,
        active_page="progress",
    )
