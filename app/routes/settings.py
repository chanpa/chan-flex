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


@router.post("/settings/weight-step")
async def update_weight_step(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    grams = (await request.form()).get("grams")
    if grams not in {str(step) for step in current_user.weight_steps}:
        return render(
            request,
            "settings.html",
            {
                "timezone_value": current_user.timezone or DEFAULT_TIMEZONE,
                "timezone_choices": timezone_choices(),
                "weight_error": "Choose a listed weight increment.",
            },
            current_user=current_user,
            active_page="settings",
            status_code=422,
        )
    current_user.weight_step_grams = int(grams)
    await db.commit()
    if request.headers.get("Accept") == "application/json":
        return {"grams": current_user.weight_step_grams}
    return RedirectResponse("/settings", status_code=303)


@router.post("/settings/weekly-goal")
async def update_weekly_goal(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    goal = (await request.form()).get("goal")
    if goal not in {str(value) for value in current_user.weekly_goals}:
        return render(
            request,
            "settings.html",
            {
                "timezone_value": current_user.timezone or DEFAULT_TIMEZONE,
                "timezone_choices": timezone_choices(),
                "goal_error": "Choose a weekly goal of 1–7 sessions.",
            },
            current_user=current_user,
            active_page="settings",
            status_code=422,
        )
    current_user.weekly_goal = int(goal)
    await db.commit()
    return RedirectResponse("/#weekly-goal", status_code=303)


@router.post("/settings/hold")
async def update_hold_preferences(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    form = await request.form()
    seconds = form.get("seconds")
    cues = form.get("cues")
    valid_seconds = seconds in {str(value) for value in current_user.hold_preparations}
    if not valid_seconds or cues not in (None, "on"):
        return render(
            request,
            "settings.html",
            {
                "timezone_value": current_user.timezone or DEFAULT_TIMEZONE,
                "timezone_choices": timezone_choices(),
                "hold_error": "Choose a listed preparation and valid cue setting.",
                "hold_seconds": int(seconds)
                if valid_seconds
                else current_user.hold_preparation,
                "hold_cues": cues == "on"
                if cues in (None, "on")
                else current_user.timer_cues,
            },
            current_user=current_user,
            active_page="settings",
            status_code=422,
        )
    current_user.hold_preparation = int(seconds)
    current_user.timer_cues = cues == "on"
    await db.commit()
    if request.headers.get("Accept") == "application/json":
        return {
            "seconds": current_user.hold_preparation,
            "cues": current_user.timer_cues,
        }
    return RedirectResponse("/settings", status_code=303)
