from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.encoders import jsonable_encoder
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import CardioResult, SessionSet, User
from app.dependencies import get_db, require_current_user
from app.frontend import render
from app.repositories.session_repo import SessionRepository
from app.schemas.session import SessionExerciseOrder, SessionSetLog
from app.services.cardio_results import cardio_result_rows
from app.services.progress import ProgressService
from app.services.session_writes import (
    ActiveSessionsExist,
    CardioResultEditConflict,
    SessionSetEditConflict,
    SessionStateConflict,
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
    detail["personal_records"] = (
        (
            await ProgressService(db).get_personal_records(
                current_user.id,
                timezone_name=current_user.timezone,
                session_id=session_id,
            )
        )["for_session"]
        if detail["ws"].is_finished
        else {}
    )

    return render(
        request,
        "sessions/detail.html" if detail["ws"].is_finished else "sessions/active.html",
        detail,
        current_user=current_user,
        active_page="sessions",
    )


@router.post("/sessions/{session_id}/order", response_class=JSONResponse)
async def reorder_session_exercises(
    request: Request,
    session_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    try:
        order = SessionExerciseOrder.model_validate(await request.json())
    except (ValidationError, ValueError, TypeError) as exc:
        raise HTTPException(status_code=422, detail="Invalid exercise order") from exc

    try:
        await SessionWrites(db).reorder_exercises(
            current_user.id, session_id, order.exercise_ids
        )
    except SessionWriteNotFound as exc:
        raise HTTPException(status_code=404) from exc
    except SessionStateConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {"ok": True}


@router.post("/sessions/{session_id}/sets/{set_id}/log", response_class=JSONResponse)
async def log_set(
    request: Request,
    session_id: str,
    set_id: str,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_current_user),
):
    try:
        saved = await SessionWrites(db).log_set(
            current_user.id, session_id, set_id, lambda: _read_set(request)
        )
    except SessionWriteNotFound as exc:
        raise HTTPException(status_code=404) from exc

    return _saved_set(saved)


@router.post("/sessions/{session_id}/sets/{set_id}/edit", response_class=JSONResponse)
async def edit_set(
    request: Request,
    session_id: str,
    set_id: str,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_current_user),
):
    try:
        saved = await SessionWrites(db).edit_set(
            current_user.id, session_id, set_id, lambda: _read_set(request)
        )
    except SessionWriteNotFound as exc:
        raise HTTPException(status_code=404) from exc
    except SessionSetEditConflict as exc:
        return JSONResponse(
            status_code=409, content=jsonable_encoder(_saved_set(exc.saved, ok=False))
        )

    return _saved_set(saved)


async def _read_set(request: Request) -> SessionSetLog:
    form = await request.form()
    try:
        return SessionSetLog.from_form(form)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


def _saved_set(saved: SessionSet, *, ok: bool = True) -> dict:
    return {
        "ok": ok,
        "completed": saved.completed,
        "completed_at": saved.completed_at,
        "weight_kg": saved.weight_kg,
        "reps_completed": saved.reps_completed,
        "notes": saved.notes,
    }


@router.post(
    "/sessions/{session_id}/cardio/{occurrence_id}/{action}",
    response_class=JSONResponse,
)
async def record_cardio(
    request: Request,
    session_id: str,
    occurrence_id: str,
    action: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    if action not in {"log", "edit"}:
        raise HTTPException(status_code=404)
    try:
        saved, occurrence = await SessionWrites(db).record_cardio(
            current_user.id,
            session_id,
            occurrence_id,
            request.form,
            edit=action == "edit",
        )
    except SessionWriteNotFound as exc:
        raise HTTPException(status_code=404) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except CardioResultEditConflict as exc:
        return JSONResponse(
            status_code=409,
            content=jsonable_encoder(
                _saved_cardio(exc.saved, exc.occurrence, ok=False)
            ),
        )
    return _saved_cardio(saved, occurrence)


def _saved_cardio(saved: CardioResult, occurrence: dict, *, ok: bool = True) -> dict:
    return {
        "ok": ok,
        "completed_at": saved.completed_at,
        "measurements": saved.actuals,
        "notes": saved.notes,
        "rows": cardio_result_rows(saved, occurrence),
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


@router.post("/sessions/{session_id}/abandon", response_class=HTMLResponse)
async def abandon_session(
    session_id: str,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_current_user),
):
    try:
        await SessionWrites(db).abandon(current_user.id, session_id)
    except SessionWriteNotFound as exc:
        raise HTTPException(status_code=404, detail="Session not found") from exc
    except SessionStateConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc

    return RedirectResponse(url="/sessions", status_code=303)


@router.post("/sessions/{session_id}/delete", response_class=HTMLResponse)
async def delete_session(
    request: Request,
    session_id: str,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_current_user),
):
    form = await request.form()
    if form.get("intent") != "delete_finished":
        raise HTTPException(
            status_code=409,
            detail="Reload the session page to use the current action.",
        )

    try:
        await SessionWrites(db).delete(current_user.id, session_id)
    except SessionWriteNotFound as exc:
        raise HTTPException(status_code=404, detail="Session not found") from exc
    except SessionStateConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc

    return RedirectResponse(url="/sessions", status_code=303)
