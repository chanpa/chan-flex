from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import User
from app.dependencies import get_db, require_current_user
from app.frontend import render
from app.services.timezones import DEFAULT_TIMEZONE, timezone_choices

router = APIRouter()


@router.get("/settings", response_class=HTMLResponse)
async def settings_page(
    request: Request,
    current_user: User = Depends(require_current_user),
):
    return render(
        request,
        "settings.html",
        {
            "timezone_value": current_user.timezone or DEFAULT_TIMEZONE,
            "timezone_choices": timezone_choices(),
        },
        current_user=current_user,
        active_page="settings",
    )


@router.post("/settings/timezone", response_class=HTMLResponse)
async def update_timezone(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    form = await request.form()
    timezone_name = str(form.get("timezone", "")).strip()
    try:
        ZoneInfo(timezone_name)
    except ZoneInfoNotFoundError, ValueError:
        return render(
            request,
            "settings.html",
            {
                "timezone_value": current_user.timezone or DEFAULT_TIMEZONE,
                "timezone_choices": timezone_choices(),
                "error": "Choose a valid IANA time zone.",
            },
            current_user=current_user,
            active_page="settings",
            status_code=422,
        )

    current_user.timezone = timezone_name
    await db.commit()
    return RedirectResponse("/settings", status_code=303)
