from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import User, Workout
from app.dependencies import get_db, require_current_user
from app.frontend import render
from app.repositories.exercise_repo import ExerciseRepository
from app.repositories.program_repo import ProgramRepository
from app.repositories.session_repo import SessionRepository
from app.repositories.workout_repo import WorkoutRepository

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

    past_sessions = await SessionRepository(db).get_for_workout(
        workout_id, current_user.id
    )

    return render(
        request,
        "workouts/detail.html",
        {
            "program": program,
            "workout": workout,
            "past_sessions": past_sessions,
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
    errors = {}

    name = form.get("name", "").strip()
    if not name:
        errors["name"] = "Name is required"

    if errors:
        return render(
            request,
            "workouts/new.html",
            {
                "program": program,
                "errors": errors,
                "form": form,
            },
            current_user=current_user,
            active_page="programs",
            status_code=422,
        )

    day_number = len(program.workouts) + 1
    workout = Workout(
        program_id=program_id,
        name=name,
        day_number=day_number,
        notes=form.get("notes") or None,
    )
    db.add(workout)
    await db.commit()
    await db.refresh(workout)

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
    exercise_id = form.get("exercise_id", "").strip()
    if not exercise_id:
        raise HTTPException(status_code=422, detail="exercise_id is required")

    exercise = await ExerciseRepository(db).get_by_id(exercise_id)
    if not exercise:
        raise HTTPException(status_code=404, detail="Exercise not found")

    position = len(workout.exercises) + 1
    await workout_repo.add_exercise(
        workout_id=workout_id,
        exercise_id=exercise_id,
        position=position,
        sets=int(form.get("sets") or 3),
        reps=int(form.get("reps") or 10),
        rest_seconds=int(form["rest_seconds"]) if form.get("rest_seconds") else None,
        notes=form.get("notes") or None,
    )
    await db.commit()

    return RedirectResponse(
        url=f"/programs/{program_id}/workouts/{workout_id}", status_code=303
    )


@router.post(
    "/{workout_id}/exercises/{workout_exercise_id}/delete", response_class=HTMLResponse
)
async def remove_exercise(
    request: Request,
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
    removed = await workout_repo.remove_exercise(workout_exercise_id, workout_id)
    if not removed:
        raise HTTPException(status_code=404, detail="Exercise not found in workout")

    await workout_repo.reorder_exercises(workout_id)
    await db.commit()

    return RedirectResponse(
        url=f"/programs/{program_id}/workouts/{workout_id}", status_code=303
    )
