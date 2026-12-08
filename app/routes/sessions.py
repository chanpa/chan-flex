from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import User
from app.dependencies import get_db, require_current_user
from app.frontend import render
from app.repositories.session_repo import SessionRepository
from app.schemas.session import SessionSetLog
from app.services.session_writes import (
    ActiveSessionsExist,
    SessionWriteNotFound,
    SessionWrites,
    WorkoutHasNoExercises,
    WorkoutUnavailable,
)
from app.services.workout_history import WorkoutHistory

router = APIRouter()


@router.post(
    "/programs/{program_id}/workouts/{workout_id}/start", response_class=HTMLResponse
)
async def start_session(
    request: Request,
    program_id: str,
    workout_id: str,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_current_user),
):
    try:
        session_id = await SessionWrites(db).start(
            current_user.id, program_id, workout_id
        )
    except SessionWriteNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except WorkoutUnavailable as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except WorkoutHasNoExercises as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except ActiveSessionsExist as exc:
        return render(
            request,
            "sessions/start_conflict.html",
            {"sessions": exc.sessions},
            current_user=current_user,
            active_page="sessions",
            status_code=409,
        )

    return RedirectResponse(url=f"/sessions/{session_id}", status_code=303)


@router.get("/sessions/{session_id}", response_class=HTMLResponse)
async def view_session(
    request: Request,
    session_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    detail = await WorkoutHistory(db).session_detail(session_id, current_user.id)
    if detail is None:
        raise HTTPException(status_code=404)

    return render(
        request,
        "sessions/detail.html" if detail["ws"].is_finished else "sessions/active.html",
        detail,
        current_user=current_user,
        active_page="sessions",
    )


@router.post("/sessions/{session_id}/sets/{set_id}/log", response_class=JSONResponse)
async def log_set(
    request: Request,
    session_id: str,
    set_id: str,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_current_user),
):
    async def read_log() -> SessionSetLog:
        form = await request.form()
        try:
            return SessionSetLog.from_form(form)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    try:
        saved = await SessionWrites(db).log_set(
            current_user.id, session_id, set_id, read_log
        )
    except SessionWriteNotFound as exc:
        raise HTTPException(status_code=404) from exc

    return {
        "ok": True,
        "completed": saved.completed,
        "completed_at": saved.completed_at,
        "weight_kg": saved.weight_kg,
        "reps_completed": saved.reps_completed,
        "notes": saved.notes,
    }


@router.post("/sessions/{session_id}/finish", response_class=HTMLResponse)
async def finish_session(
    request: Request,
    session_id: str,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_current_user),
):
    async def read_notes() -> str | None:
        form = await request.form()
        return form.get("notes") or None

    try:
        await SessionWrites(db).finish(current_user.id, session_id, read_notes)
    except SessionWriteNotFound as exc:
        raise HTTPException(status_code=404) from exc

    return RedirectResponse(url=f"/sessions/{session_id}", status_code=303)


@router.get("/sessions", response_class=HTMLResponse)
async def list_sessions(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_current_user),
):
    session_repo = SessionRepository(db)
    sessions = await session_repo.get_all_for_user(current_user.id)
    return render(
        request,
        "sessions/list.html",
        {
            "sessions": sessions,
        },
        current_user=current_user,
        active_page="sessions",
    )


@router.post("/sessions/{session_id}/delete", response_class=HTMLResponse)
async def delete_session(
    session_id: str,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_current_user),
):
    try:
        await SessionWrites(db).delete(current_user.id, session_id)
    except SessionWriteNotFound as exc:
        raise HTTPException(status_code=404, detail="Session not found") from exc

    return RedirectResponse(url="/sessions", status_code=303)
