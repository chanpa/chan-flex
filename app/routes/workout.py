from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import User
from app.dependencies import get_db, require_current_user
from app.frontend import render
from app.repositories.exercise_repo import ExerciseRepository
from app.repositories.program_repo import ProgramRepository
from app.repositories.session_repo import SessionRepository
from app.repositories.workout_repo import WorkoutRepository
from app.schemas.workout import WorkoutCreate, WorkoutExerciseCreate
from app.services.workout_views import (
    build_exercise_progress,
    build_workout_muscle_colors,
)

router = APIRouter(prefix="/programs/{program_id}/workouts", tags=["workouts"])


@router.get("/new", response_class=HTMLResponse)
async def new_workout_form(
    request: Request,
    program_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    program = await ProgramRepository(db).get_by_id(program_id, current_user.id)
    if not program:
        raise HTTPException(status_code=404, detail="Program not found")

    return render(
        request,
        "workouts/new.html",
        {
            "program": program,
        },
        current_user=current_user,
        active_page="programs",
    )


@router.get("/{workout_id}", response_class=HTMLResponse)
async def get_workout(
    request: Request,
    program_id: str,
    workout_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    program = await ProgramRepository(db).get_by_id(program_id, current_user.id)
    if not program:
        raise HTTPException(status_code=404, detail="Program not found")

    workout = await WorkoutRepository(db).get_by_id(workout_id, program_id)
    if not workout:
        raise HTTPException(status_code=404, detail="Workout not found")

    muscle_colors = build_workout_muscle_colors(workout.exercises)

    past_sessions = await SessionRepository(db).get_for_workout(
        workout_id, current_user.id
    )
    exercise_progress = build_exercise_progress(workout.exercises, past_sessions)

    return render(
        request,
        "workouts/detail.html",
        {
            "program": program,
            "workout": workout,
            "muscle_colors": muscle_colors,
            "exercise_progress": exercise_progress,
        },
        current_user=current_user,
        active_page="programs",
    )


@router.post("", response_class=HTMLResponse)
async def create_workout(
    request: Request,
    program_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    program = await ProgramRepository(db).get_by_id(program_id, current_user.id)
    if not program:
        raise HTTPException(status_code=404, detail="Program not found")

    form = await request.form()
    try:
        workout_data = WorkoutCreate.from_form(form)
    except ValueError as exc:
        return render(
            request,
            "workouts/new.html",
            {
                "program": program,
                "errors": {"name": str(exc)},
                "form": form,
            },
            current_user=current_user,
            active_page="programs",
            status_code=422,
        )

    day_number = len(program.workouts) + 1
    workout = await WorkoutRepository(db).create(
        program_id=program_id,
        name=workout_data.name,
        day_number=day_number,
        notes=workout_data.notes,
    )
    await db.commit()

    return RedirectResponse(
        url=f"/programs/{program_id}/workouts/{workout.id}", status_code=303
    )


@router.post("/{workout_id}/exercises", response_class=HTMLResponse)
async def add_exercise(
    request: Request,
    program_id: str,
    workout_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    program = await ProgramRepository(db).get_by_id(program_id, current_user.id)
    if not program:
        raise HTTPException(status_code=404, detail="Program not found")

    workout_repo = WorkoutRepository(db)
    workout = await workout_repo.get_by_id(workout_id, program_id)
    if not workout:
        raise HTTPException(status_code=404, detail="Workout not found")

    form = await request.form()
    try:
        exercise_data = WorkoutExerciseCreate.from_form(form)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    exercise = await ExerciseRepository(db).get_by_id(exercise_data.exercise_id)
    if not exercise:
        raise HTTPException(status_code=404, detail="Exercise not found")

    position = len(workout.exercises) + 1
    await workout_repo.add_exercise(
        workout_id=workout_id,
        exercise_id=exercise_data.exercise_id,
        position=position,
        sets=exercise_data.sets,
        reps=exercise_data.reps,
        rest_seconds=exercise_data.rest_seconds,
        notes=exercise_data.notes,
    )
    await db.commit()

    return RedirectResponse(
        url=f"/programs/{program_id}/workouts/{workout_id}", status_code=303
    )


@router.post(
    "/{workout_id}/exercises/{workout_exercise_id}/delete", response_class=HTMLResponse
)
async def remove_exercise(
    program_id: str,
    workout_id: str,
    workout_exercise_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    program = await ProgramRepository(db).get_by_id(program_id, current_user.id)
    if not program:
        raise HTTPException(status_code=404, detail="Program not found")

    workout_repo = WorkoutRepository(db)
    workout = await workout_repo.get_by_id(workout_id, program_id)
    if not workout:
        raise HTTPException(status_code=404, detail="Workout not found")

    removed = await workout_repo.remove_exercise(workout_exercise_id, workout_id)
    if not removed:
        raise HTTPException(status_code=404, detail="Exercise not found in workout")

    await workout_repo.reorder_exercises(workout_id)
    await db.commit()

    return RedirectResponse(
        url=f"/programs/{program_id}/workouts/{workout_id}", status_code=303
    )


@router.post("/{workout_id}/delete", response_class=HTMLResponse)
async def delete_workout(
    program_id: str,
    workout_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    program = await ProgramRepository(db).get_by_id(program_id, current_user.id)
    if not program:
        raise HTTPException(status_code=404, detail="Program not found")

    workout_repo = WorkoutRepository(db)
    workout = await workout_repo.get_by_id(workout_id, program_id)
    if not workout:
        raise HTTPException(status_code=404, detail="Workout not found")

    await workout_repo.delete(workout)
    await db.commit()
    return RedirectResponse(url=f"/programs/{program_id}", status_code=303)
