from datetime import date

from fastapi import APIRouter, Depends, Request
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
    focus_start: date | None = None,
    focus_end: date | None = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    data = await ProgressService(db).get_overview(
        current_user.id,
        range_key=range,
        start_date=start,
        end_date=end,
        bucket=bucket,
        timezone_name=getattr(current_user, "timezone", "Europe/Helsinki"),
        focus_start=focus_start,
        focus_end=focus_end,
    )
    template = (
        "progress/_overview.html"
        if request.headers.get("HX-Request") == "true"
        else "progress/overview.html"
    )
    return render(
        request,
        template,
        data,
        current_user=current_user,
        active_page="progress",
    )
