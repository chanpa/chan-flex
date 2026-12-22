from fastapi import APIRouter, Depends, Form, HTTPException, Request, Response
from fastapi.encoders import jsonable_encoder
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import CardioResult, SessionSet, User
from app.dependencies import get_db, require_current_user
from app.frontend import render
from app.repositories.workout_repo import WorkoutRepository
from app.schemas.session import (
    CardioTimerChange,
    SessionExerciseOrder,
    SessionSetLog,
    UndoResult,
)
from app.services import visits
from app.services.cardio_results import CardioOccurrence, cardio_result_rows
from app.services.cardio_timers import CardioTimerConflict
from app.services.session_writes import (
    ActiveSessionsExist,
    CardioResultEditConflict,
    ResultState,
    SessionSetEditConflict,
    SessionStateConflict,
    SessionWriteNotFound,
    SessionWrites,
    WorkoutHasNoExercises,
    WorkoutUnavailable,
)
from app.services.timezones import local_today
from app.services.workout_history import WorkoutHistory

router = APIRouter()


@router.post("/visits/{token}/end")
async def end_visit(
    token: str,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_current_user),
):
    try:
        await SessionWrites(db).end_visit(current_user.id, token)
    except visits.VisitChanged as exc:
        raise HTTPException(
            status_code=409, detail="Review your visit on the dashboard."
        ) from exc
    return RedirectResponse("/", status_code=303)


@router.post("/visits/{token}/start")
async def next_session(
    request: Request,
    token: str,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_current_user),
):
    return await _start(request, db, current_user, token=token)


@router.post("/programs/{program_id}/workouts/{workout_id}/visit")
async def start_visit(
    request: Request,
    program_id: str,
    workout_id: str,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_current_user),
):
    return await _start(
        request,
        db,
        current_user,
        program_id=program_id,
        workout_id=workout_id,
        choices=dict(await request.form()),
    )


@router.post("/workouts/{workout_id}/start", response_class=HTMLResponse)
async def start_standalone_session(
    request: Request,
    workout_id: str,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_current_user),
):
    return await _start(request, db, current_user, workout_id=workout_id)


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
    return await _start(
        request, db, current_user, program_id=program_id, workout_id=workout_id
    )


async def _start(request, db, current_user, **options):
    try:
        session_id = await SessionWrites(db).start(current_user.id, **options)
    except visits.VisitChanged as exc:
        raise HTTPException(
            status_code=409, detail="Review your visit on the dashboard."
        ) from exc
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

    if request.headers.get("accept") == "application/json":
        return JSONResponse({"url": f"/sessions/{session_id}"})
    return RedirectResponse(url=f"/sessions/{session_id}", status_code=303)


@router.post("/sessions/{session_id}/discomfort/{occurrence_id}")
async def rate_discomfort(
    session_id: str,
    occurrence_id: str,
    rating: int | None = Form(None, ge=0, le=10),
    effort_id: list[str] | None = Form(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    try:
        await SessionWrites(db).rate_discomfort(
            current_user.id, session_id, occurrence_id, rating, effort_ids=effort_id
        )
    except SessionWriteNotFound as exc:
        raise HTTPException(status_code=404) from exc
    except SessionStateConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return {"rating": rating}


@router.post("/sessions/{session_id}/undo")
async def undo_result(
    session_id: str,
    result: UndoResult,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    try:
        await SessionWrites(db).undo_result(current_user.id, session_id, result)
    except SessionWriteNotFound as exc:
        raise HTTPException(status_code=404) from exc
    except SessionStateConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return RedirectResponse(url=f"/sessions/{session_id}", status_code=303)


@router.post("/sessions/{session_id}/choose")
async def choose_exercise(
    session_id: str,
    option_id: str = Form(...),
    previous_id: str | None = Form(None),
    timer_revision: int = Form(0),
    selection_id: str | None = Form(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    try:
        await SessionWrites(db).choose(
            current_user.id,
            session_id,
            option_id,
            previous_id,
            timer_revision,
            selection_id,
        )
    except SessionWriteNotFound as exc:
        raise HTTPException(status_code=404) from exc
    except SessionStateConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return RedirectResponse(url=f"/sessions/{session_id}", status_code=303)


@router.get("/sessions/{session_id}", response_class=HTMLResponse)
async def view_session(
    request: Request,
    session_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    detail = await WorkoutHistory(db).session_detail(
        session_id, current_user.id, timezone_name=current_user.timezone
    )
    if detail is None:
        raise HTTPException(status_code=404)

    if detail["ws"].is_finished:
        detail["just_finished"] = (
            request.session.pop("finished_session", None) == session_id
        )
        detail["can_review_targets"] = await WorkoutRepository(db).can_review_targets(
            detail["ws"].workout_id, current_user.id
        )
    detail["visit"] = await visits.read(db, current_user.id)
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
    response: Response,
    session_id: str,
    set_id: str,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_current_user),
):
    try:
        saved, state = await SessionWrites(db).log_set(
            current_user.id, session_id, set_id, lambda: _read_set(request)
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except SessionWriteNotFound as exc:
        raise HTTPException(status_code=404) from exc
    except SessionStateConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc

    _result_headers(response, state)
    return _saved_set(saved)


@router.post("/sessions/{session_id}/sets/{set_id}/edit", response_class=JSONResponse)
async def edit_set(
    request: Request,
    response: Response,
    session_id: str,
    set_id: str,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_current_user),
):
    try:
        saved, state = await SessionWrites(db).edit_set(
            current_user.id, session_id, set_id, lambda: _read_set(request)
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except SessionWriteNotFound as exc:
        raise HTTPException(status_code=404) from exc
    except SessionSetEditConflict as exc:
        return JSONResponse(
            status_code=409, content=jsonable_encoder(_saved_set(exc.saved, ok=False))
        )

    _result_headers(response, state)
    return _saved_set(saved)


def _result_headers(response: Response, state: ResultState) -> None:
    response.headers["X-Result-Revision"] = str(state.revision)
    if state.undo_result_id:
        response.headers["X-Undo-Result"] = state.undo_result_id
    if state.completion_index is not None:
        response.headers["X-Exercise-Completion-Index"] = str(state.completion_index)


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
        **(
            {"duration_seconds": saved.duration_seconds}
            if saved.duration_seconds
            else {}
        ),
        "notes": saved.notes,
    }


@router.post(
    "/sessions/{session_id}/sets/{set_id}/timer",
    response_class=JSONResponse,
)
async def change_hold_timer(
    session_id: str,
    set_id: str,
    change: CardioTimerChange,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    try:
        timers = await SessionWrites(db).change_hold_timer(
            current_user.id, session_id, set_id, change
        )
    except SessionWriteNotFound as exc:
        raise HTTPException(status_code=404) from exc
    except CardioTimerConflict as exc:
        return _timer_conflict(exc)
    except SessionStateConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return {"timers": timers}


@router.post(
    "/sessions/{session_id}/cardio/{occurrence_id}/timer",
    response_class=JSONResponse,
)
async def change_cardio_timer(
    session_id: str,
    occurrence_id: str,
    change: CardioTimerChange,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    try:
        timers = await SessionWrites(db).change_cardio_timer(
            current_user.id, session_id, occurrence_id, change
        )
    except SessionWriteNotFound as exc:
        raise HTTPException(status_code=404) from exc
    except CardioTimerConflict as exc:
        return _timer_conflict(exc)
    except SessionStateConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return {"timers": timers}


def _timer_conflict(exc: CardioTimerConflict) -> JSONResponse:
    return JSONResponse(
        status_code=409, content={"detail": str(exc), "timers": exc.timers}
    )


@router.post(
    "/sessions/{session_id}/cardio/{occurrence_id}/{action}",
    response_class=JSONResponse,
)
async def record_cardio(
    request: Request,
    response: Response,
    session_id: str,
    occurrence_id: str,
    action: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    if action not in {"log", "edit"}:
        raise HTTPException(status_code=404)
    try:
        saved, occurrence, state = await SessionWrites(db).record_cardio(
            current_user.id,
            session_id,
            occurrence_id,
            request.form,
            edit=action == "edit",
        )
    except SessionWriteNotFound as exc:
        raise HTTPException(status_code=404) from exc
    except ValueError as exc:
        return JSONResponse(status_code=422, content={"detail": str(exc)})
    except SessionStateConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except CardioResultEditConflict as exc:
        return JSONResponse(
            status_code=409,
            content=jsonable_encoder(
                _saved_cardio(exc.saved, exc.occurrence, ok=False)
            ),
        )
    _result_headers(response, state)
    return _saved_cardio(saved, occurrence)


def _saved_cardio(
    saved: CardioResult,
    occurrence: CardioOccurrence,
    *,
    ok: bool = True,
) -> dict:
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
    wants_json = request.headers.get("accept") == "application/json"
    try:
        await SessionWrites(db).finish(current_user.id, session_id, request.form)
    except SessionWriteNotFound as exc:
        raise HTTPException(status_code=404) from exc
    except CardioTimerConflict as exc:
        if wants_json:
            return _timer_conflict(exc)
        raise HTTPException(status_code=409, detail=str(exc)) from exc

    request.session["finished_session"] = session_id
    url = f"/sessions/{session_id}"
    if wants_json:
        return JSONResponse({"url": url})
    return RedirectResponse(url=url, status_code=303)


@router.get("/sessions", response_class=HTMLResponse)
async def list_sessions(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_current_user),
):
    months = await WorkoutHistory(db).months(current_user.id, current_user.timezone)
    return render(
        request,
        "sessions/list.html",
        {
            "months": months,
            "today": local_today(current_user.timezone),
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
        retry = await SessionWrites(db).abandon(current_user.id, session_id)
    except SessionWriteNotFound as exc:
        raise HTTPException(status_code=404, detail="Session not found") from exc
    except SessionStateConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc

    return RedirectResponse(url="/" if retry else "/sessions", status_code=303)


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
