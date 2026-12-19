from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.db.models import User
from app.dependencies import get_db, require_current_user
from app.frontend import render
from app.repositories.exercise_repo import ExerciseRepository
from app.repositories.program_repo import ProgramRepository
from app.repositories.workout_repo import WorkoutRepository
from app.schemas.workout import WorkoutSubmission
from app.services.activity_types import Measurement, measurement_display
from app.services.cardio_targets import TARGET_MEASUREMENTS
from app.services.plan_mutations import (
    InvalidWorkout,
    InvalidWorkoutExercise,
    PlanMutations,
)
from app.services.plan_writes import PlanHasActiveSession, PlanNotFound, PlanUnavailable
from app.services.workout_editing import check_selection
from app.services.workout_history import WorkoutHistory
from app.services.workout_views import (
    build_add_exercise_form,
    build_edit_exercise_form,
    build_prescription_rows,
    build_workout_muscle_colors,
)

router = APIRouter(prefix="/programs/{program_id}/workouts", tags=["workouts"])


STRENGTH_DEFAULTS = {"sets": "3", "reps": "10", "rest_seconds": "90"}


async def _read_submission(request: Request) -> WorkoutSubmission:
    try:
        return WorkoutSubmission(form=await request.form())
    except (StarletteHTTPException, ValueError) as exc:
        return WorkoutSubmission(read_error=exc)


async def _render_workout_detail(
    request,
    db,
    program,
    workout,
    current_user,
    *,
    status_code: int = 200,
    errors: dict[str, str] | None = None,
    add_form: dict | None = None,
):
    muscle_colors = build_workout_muscle_colors(workout.exercises)
    history = WorkoutHistory(db)
    exercise_progress = await history.workout_progress(workout, current_user.id)
    cardio_progress = await history.workout_cardio_progress(
        workout, current_user.id, current_user.timezone
    )
    return render(
        request,
        "workouts/detail.html",
        {
            "program": program,
            "workout": workout,
            "available": workout.is_available_in(program),
            "muscle_colors": muscle_colors,
            "has_muscles": any(we.exercise.muscles for we in workout.exercises),
            "prescription_rows": build_prescription_rows(workout.exercises),
            "exercise_progress": exercise_progress,
            "cardio_progress": cardio_progress,
            "errors": errors or {},
            "add_form": add_form,
            "strength_defaults": STRENGTH_DEFAULTS,
            "cardio_fields": [
                (
                    m.value,
                    "Distance" if m is Measurement.DISTANCE else measurement_display(m),
                )
                for m in TARGET_MEASUREMENTS
            ],
        },
        current_user=current_user,
        active_page="library",
        status_code=status_code,
    )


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
        active_page="library",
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

    workout = await WorkoutRepository(db).get_by_id(workout_id, program_id, fresh=True)
    if not workout:
        raise HTTPException(status_code=404, detail="Workout not found")

    edit_id = request.query_params.get("edit_id")
    alternative_to = request.query_params.get("alternative_to")
    add_form = None
    if edit_id or alternative_to:
        anchor = next(
            (row for row in workout.exercises if row.id == (edit_id or alternative_to)),
            None,
        )
        if anchor is None:
            raise HTTPException(status_code=404, detail="Exercise not found in workout")
        add_form = (
            build_edit_exercise_form(anchor)
            if edit_id
            else {"alternative_to": anchor.id, "values": {}}
        )
    if exercise_id := request.query_params.get("new_exercise"):
        selected = await ExerciseRepository(db).get_by_id(exercise_id, current_user.id)
        if not selected or selected.is_archived:
            raise HTTPException(status_code=404, detail="Exercise not found")
        add_form = build_add_exercise_form(
            {
                "edit_id": edit_id,
                "alternative_to": alternative_to,
                **STRENGTH_DEFAULTS,
            },
            selected,
        )
    return await _render_workout_detail(
        request, db, program, workout, current_user, add_form=add_form
    )


@router.post("", response_class=HTMLResponse)
async def create_workout(
    request: Request,
    program_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    submission = await _read_submission(request)
    try:
        workout_id = await PlanMutations(db).create_workout(
            current_user.id, program_id, submission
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
                "form": submission.form,
            },
            current_user=current_user,
            active_page="library",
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
    submission = await _read_submission(request)
    try:
        await PlanMutations(db).append_exercise(
            current_user.id, program_id, workout_id, submission
        )
    except PlanNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PlanUnavailable as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except InvalidWorkoutExercise as exc:
        program = await ProgramRepository(db).get_owned_program(
            program_id, current_user.id
        )
        workout = await WorkoutRepository(db).get_by_id(workout_id, program_id)
        if not program or not workout:
            raise HTTPException(status_code=404, detail="Workout not found") from exc
        selected = None
        form = submission.form
        if form and form.get("exercise_id"):
            for row in workout.exercises:
                if (
                    row.id == form.get("edit_id")
                    and row.exercise_id == form["exercise_id"]
                ):
                    selected = row
                    break
            else:
                selected = await ExerciseRepository(db).get_by_id(
                    str(form["exercise_id"]), current_user.id
                )
                # Parsing errors can precede the editor's revision check. Never
                # refresh the selection silently when redisplaying the form.
                if selected:
                    try:
                        check_selection(selected, form.get("exercise_revision"))
                    except PlanUnavailable as conflict:
                        raise HTTPException(
                            status_code=409, detail=str(conflict)
                        ) from conflict
        return await _render_workout_detail(
            request,
            db,
            program,
            workout,
            current_user,
            status_code=422,
            errors={"targets": str(exc)},
            add_form=build_add_exercise_form(form, selected),
        )

    return RedirectResponse(
        url=f"/programs/{program_id}/workouts/{workout_id}", status_code=303
    )


@router.post(
    "/{workout_id}/exercises/{workout_exercise_id}/adopt", response_class=HTMLResponse
)
async def adopt_exercise(
    request: Request,
    program_id: str,
    workout_id: str,
    workout_exercise_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    try:
        await PlanMutations(db).adopt_exercise(
            current_user.id,
            program_id,
            workout_id,
            workout_exercise_id,
            str((await request.form()).get("revision", "")),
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


@router.post("/{workout_id}/exercises/{workout_exercise_id}/move/{direction}")
async def move_position(
    program_id: str,
    workout_id: str,
    workout_exercise_id: str,
    direction: Literal["up", "down"],
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    try:
        await PlanMutations(db).move_position(
            current_user.id,
            program_id,
            workout_id,
            workout_exercise_id,
            up=direction == "up",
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
        await PlanMutations(db).set_workout_archived(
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
        await PlanMutations(db).set_workout_archived(
            current_user.id, program_id, workout_id=workout_id, archived=False
        )
    except PlanNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return RedirectResponse(
        url=f"/programs/{program_id}/workouts/{workout_id}", status_code=303
    )
