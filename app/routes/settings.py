from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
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
    return _render_settings(request, current_user)


def _render_settings(request, current_user, **errors):
    return render(
        request,
        "settings.html",
        {
            "timezone_value": current_user.timezone or DEFAULT_TIMEZONE,
            "timezone_choices": timezone_choices(),
            **errors,
        },
        current_user=current_user,
        active_page="settings",
        status_code=422 if errors else 200,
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
        return _render_settings(
            request,
            current_user,
            error="Choose a valid IANA time zone.",
        )

    current_user.timezone = timezone_name
    await db.commit()
    return RedirectResponse("/settings", status_code=303)


def _listed(value, choices):
    return value in {str(choice) for choice in choices}


def _valid_cues(value):
    return value in (None, "on")


@router.post("/settings/weight-step")
async def update_weight_step(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    grams = (await request.form()).get("grams")
    if not _listed(grams, current_user.weight_steps):
        return _render_settings(
            request,
            current_user,
            weight_error="Choose a listed weight increment.",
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
    if not _listed(goal, current_user.weekly_goals):
        return _render_settings(
            request,
            current_user,
            goal_error="Choose a weekly goal of 1–7 sessions.",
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
    valid_seconds = _listed(seconds, current_user.hold_preparations)
    if not valid_seconds or not _valid_cues(cues):
        return _render_settings(
            request,
            current_user,
            hold_error="Choose a listed preparation and valid cue setting.",
            hold_seconds=int(seconds)
            if valid_seconds
            else current_user.hold_preparation,
            hold_cues=cues == "on" if _valid_cues(cues) else current_user.timer_cues,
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


@router.post("/settings/preferences")
async def update_training_preferences(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    form = await request.form()
    choices = (
        ("goal", current_user.weekly_goals, "Choose a weekly goal of 1–7 sessions."),
        ("grams", current_user.weight_steps, "Choose a listed weight increment."),
        ("seconds", current_user.hold_preparations, "Choose a listed hold countdown."),
    )
    for field, values, message in choices:
        if not _listed(form.get(field), values):
            return JSONResponse({"detail": message}, status_code=422)
    if not _valid_cues(form.get("cues")):
        return JSONResponse({"detail": "Choose a valid cue setting."}, status_code=422)

    current_user.weekly_goal = int(form["goal"])
    current_user.weight_step_grams = int(form["grams"])
    current_user.hold_preparation = int(form["seconds"])
    current_user.timer_cues = form.get("cues") == "on"
    await db.commit()
    return {
        "detail": "Preferences updated",
        "goal": current_user.weekly_goal,
        "grams": current_user.weight_step_grams,
        "seconds": current_user.hold_preparation,
        "cues": current_user.timer_cues,
    }
