from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import User
from app.dependencies import get_db, require_current_user
from app.frontend import render
from app.repositories.program_repo import ProgramRepository
from app.repositories.workout_repo import WorkoutRepository
from app.schemas.workout import WorkoutCreate, WorkoutExerciseCreate
from app.services.plan_mutations import (
    InvalidWorkout,
    PlanHasActiveSession,
    PlanMutations,
    PlanNotFound,
    PlanUnavailable,
)
from app.services.workout_history import WorkoutHistory
from app.services.workout_views import build_workout_muscle_colors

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
    if program.is_archived:
        raise HTTPException(status_code=409, detail="This program is archived.")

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
    program = await ProgramRepository(db).get_owned_program(program_id, current_user.id)
    if not program:
        raise HTTPException(status_code=404, detail="Program not found")

    workout = await WorkoutRepository(db).get_by_id(workout_id, program_id)
    if not workout:
        raise HTTPException(status_code=404, detail="Workout not found")

    muscle_colors = build_workout_muscle_colors(workout.exercises)

    exercise_progress = await WorkoutHistory(db).workout_progress(
        workout, current_user.id
    )

    return render(
        request,
        "workouts/detail.html",
        {
            "program": program,
            "workout": workout,
            "available": workout.is_available_in(program),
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
    form = None

    async def read_workout() -> WorkoutCreate:
        nonlocal form
        form = await request.form()
        return WorkoutCreate.from_form(form)

    try:
        workout_id = await PlanMutations(db).create_workout(
            current_user.id, program_id, read_workout
        )
    except PlanNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PlanUnavailable as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except InvalidWorkout as exc:
        return render(
            request,
            "workouts/new.html",
            {
                "program": exc.program,
                "errors": {"name": str(exc)},
                "form": form,
            },
            current_user=current_user,
            active_page="programs",
            status_code=422,
        )

    return RedirectResponse(
        url=f"/programs/{program_id}/workouts/{workout_id}", status_code=303
    )


@router.post("/{workout_id}/exercises", response_class=HTMLResponse)
async def add_exercise(
    request: Request,
    program_id: str,
    workout_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    async def read_exercise() -> WorkoutExerciseCreate:
        form = await request.form()
        try:
            return WorkoutExerciseCreate.from_form(form)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    try:
        await PlanMutations(db).append_exercise(
            current_user.id, program_id, workout_id, read_exercise
        )
    except PlanNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PlanUnavailable as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc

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
    try:
        await PlanMutations(db).remove_exercise(
            current_user.id, program_id, workout_id, workout_exercise_id
        )
    except PlanNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PlanUnavailable as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc

    return RedirectResponse(
        url=f"/programs/{program_id}/workouts/{workout_id}", status_code=303
    )


@router.post("/{workout_id}/delete", include_in_schema=False)
@router.post("/{workout_id}/archive", response_class=HTMLResponse)
async def archive_workout(
    program_id: str,
    workout_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    try:
        await PlanMutations(db).set_archived(
            current_user.id, program_id, workout_id=workout_id, archived=True
        )
    except PlanNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PlanHasActiveSession as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return RedirectResponse(url=f"/programs/{program_id}", status_code=303)


@router.post("/{workout_id}/restore", response_class=HTMLResponse)
async def restore_workout(
    program_id: str,
    workout_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    try:
        await PlanMutations(db).set_archived(
            current_user.id, program_id, workout_id=workout_id, archived=False
        )
    except PlanNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return RedirectResponse(
        url=f"/programs/{program_id}/workouts/{workout_id}", status_code=303
    )
