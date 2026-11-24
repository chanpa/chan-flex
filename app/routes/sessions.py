from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import User
from app.dependencies import get_db, require_current_user
from app.frontend import render
from app.repositories.program_repo import ProgramRepository
from app.repositories.session_repo import SessionRepository
from app.repositories.workout_repo import WorkoutRepository
from app.schemas.session import SessionSetLog
from app.services.workout_views import build_session_comparisons, group_session_sets

router = APIRouter()


@router.post(
    "/programs/{program_id}/workouts/{workout_id}/start", response_class=HTMLResponse
)
async def start_session(
    program_id: str,
    workout_id: str,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_current_user),
):
    program_repo = ProgramRepository(db)
    program = await program_repo.get_by_id(program_id, current_user.id)
    if not program:
        raise HTTPException(status_code=404, detail="Program not found")

    workout_repo = WorkoutRepository(db)
    workout = await workout_repo.get_by_id(workout_id, program_id)
    if not workout:
        raise HTTPException(status_code=404, detail="Workout not found")

    exercises = await workout_repo.get_exercises(workout_id)

    if not exercises:
        raise HTTPException(status_code=422, detail="This workout has no exercises")

    session_repo = SessionRepository(db)
    ws = await session_repo.start(
        user_id=current_user.id,
        workout_id=workout_id,
        exercises=exercises,
    )
    await db.commit()

    return RedirectResponse(url=f"/sessions/{ws.id}", status_code=303)


@router.get("/sessions/{session_id}", response_class=HTMLResponse)
async def view_session(
    request: Request,
    session_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    session_repo = SessionRepository(db)
    ws = await session_repo.get_by_id(session_id, current_user.id)
    if not ws:
        raise HTTPException(status_code=404)

    # Build previous session lookup: (workout_exercise_id, set_number) -> SessionSet
    prev = await session_repo.get_last_completed_for_workout(
        workout_id=ws.workout_id,
        user_id=current_user.id,
        exclude_session_id=session_id,
        before_finished_at=ws.finished_at if ws.is_finished else None,
    )
    prev_lookup = {
        (session_set.workout_exercise_id, session_set.set_number): session_set
        for session_set in (prev.sets if prev else [])
    }
    comparisons = build_session_comparisons(ws, prev)
    grouped = group_session_sets(ws)

    return render(
        request,
        "sessions/active.html" if not ws.is_finished else "sessions/detail.html",
        {
            "ws": ws,
            "grouped": grouped,
            "prev_lookup": prev_lookup,
            "comparisons": comparisons,
        },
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
    # Verify session belongs to user
    session_repo = SessionRepository(db)
    ws = await session_repo.get_by_id(session_id, current_user.id)
    if not ws or ws.is_finished:
        raise HTTPException(status_code=404)

    form = await request.form()
    try:
        set_log = SessionSetLog.from_form(form)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    logged = await session_repo.log_set(
        session_set_id=set_id,
        session_id=session_id,
        weight_kg=set_log.weight_kg,
        reps_completed=set_log.reps_completed,
        notes=set_log.notes,
    )
    if not logged:
        raise HTTPException(status_code=404)

    await db.commit()
    return {"ok": True, "completed": True}


@router.post("/sessions/{session_id}/finish", response_class=HTMLResponse)
async def finish_session(
    request: Request,
    session_id: str,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_current_user),
):
    session_repo = SessionRepository(db)
    ws = await session_repo.get_by_id(session_id, current_user.id)
    if not ws:
        raise HTTPException(status_code=404)

    form = await request.form()
    await session_repo.finish(ws, form.get("notes") or None)
    await db.commit()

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
    session_repo = SessionRepository(db)
    ws = await session_repo.get_by_id(session_id, current_user.id)
    if not ws:
        raise HTTPException(status_code=404, detail="Session not found")

    await session_repo.delete(ws)
    await db.commit()
    return RedirectResponse(url="/sessions", status_code=303)
