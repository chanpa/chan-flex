from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models import WorkoutExercise
from app.dependencies import get_db, require_current_user
from app.frontend import render
from app.repositories.program_repo import ProgramRepository
from app.repositories.session_repo import SessionRepository
from app.repositories.workout_repo import WorkoutRepository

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
    program_repo = ProgramRepository(db)
    program = await program_repo.get_by_id(program_id, current_user.id)
    if not program:
        raise HTTPException(status_code=404, detail="Program not found")

    workout_repo = WorkoutRepository(db)
    workout = await workout_repo.get_by_id(workout_id, program_id)
    if not workout:
        raise HTTPException(status_code=404, detail="Workout not found")

    # Load exercises with full details for the session
    from sqlalchemy import select

    result = await db.execute(
        select(WorkoutExercise)
        .where(WorkoutExercise.workout_id == workout_id)
        .options(selectinload(WorkoutExercise.exercise))
        .order_by(WorkoutExercise.position)
    )
    exercises = result.scalars().all()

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
    current_user=Depends(require_current_user),
):
    session_repo = SessionRepository(db)
    ws = await session_repo.get_by_id(session_id, current_user.id)
    if not ws:
        raise HTTPException(status_code=404)

    if ws.is_finished:
        # Order by when the first set of each exercise was completed
        def exercise_completed_at(sets):
            completed = [s.completed_at for s in sets if s.completed_at]
            return min(completed) if completed else datetime.max

        grouped_dict = {}
        for s in ws.sets:
            we_id = s.workout_exercise_id
            if we_id not in grouped_dict:
                grouped_dict[we_id] = {
                    "workout_exercise": s.workout_exercise,
                    "sets": [],
                }
            grouped_dict[we_id]["sets"].append(s)

        grouped = sorted(
            grouped_dict.values(), key=lambda g: exercise_completed_at(g["sets"])
        )
    else:
        # Order by workout position (prescribed order)
        grouped_dict = {}
        for s in ws.sets:
            we_id = s.workout_exercise_id
            if we_id not in grouped_dict:
                grouped_dict[we_id] = {
                    "workout_exercise": s.workout_exercise,
                    "sets": [],
                }
            grouped_dict[we_id]["sets"].append(s)

        grouped = sorted(
            grouped_dict.values(), key=lambda g: g["workout_exercise"].position
        )

    return render(
        request,
        "sessions/active.html" if not ws.is_finished else "sessions/detail.html",
        {"ws": ws, "grouped": grouped},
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
    weight_raw = form.get("weight_kg", "").strip()
    reps_raw = form.get("reps_completed", "").strip()

    logged = await session_repo.log_set(
        session_set_id=set_id,
        session_id=session_id,
        weight_kg=float(weight_raw) if weight_raw else None,
        reps_completed=int(reps_raw) if reps_raw else None,
        notes=form.get("notes") or None,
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
    ws.notes = form.get("notes") or None

    await session_repo.finish(ws)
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
    request: Request,
    session_id: str,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_current_user),
):
    session_repo = SessionRepository(db)
    ws = await session_repo.get_by_id(session_id, current_user.id)
    if not ws:
        raise HTTPException(status_code=404, detail="Session not found")

    await db.delete(ws)
    await db.commit()
    return RedirectResponse(url="/sessions", status_code=303)
