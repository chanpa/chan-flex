from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import User
from app.db.models.exercise import (
    ActivityType,
    Equipment,
    ExerciseCategory,
    ExerciseType,
    MuscleGroup,
    MuscleRole,
)
from app.dependencies import get_db, require_current_user
from app.frontend import render
from app.repositories.exercise_repo import ExerciseFilters, ExerciseRepository
from app.schemas.exercise import parse_exercise_form, selected_measurement_values
from app.services.activity_types import (
    Measurement,
    activity_type_label,
    exercise_supported_measurements,
    measurement_display,
)
from app.services.equipment import (
    NONE,
    REQUIREMENT_OPTIONS,
    EquipmentContext,
    describe_requirements,
    parse_requirements,
)
from app.services.muscles import MUSCLE_ROLE_COLORS
from app.services.workout_views import workout_exercise_selection

router = APIRouter(prefix="/exercises", tags=["exercises"])


def _equipment_context(selected):
    return {
        "requirement_options": REQUIREMENT_OPTIONS,
        "selected_requirements": selected,
    }


def _new_exercise_context(form=None) -> dict:
    return {
        **_equipment_context(form.getlist("requirements") if form else []),
        "muscle_groups": list(MuscleGroup),
        "equipment_list": list(Equipment),
        "categories": list(ExerciseCategory),
        "muscle_roles": list(MuscleRole),
        "exercise_types": list(ExerciseType),
        "activity_types": list(ActivityType),
        "activity_labels": {
            activity.value: activity_type_label(activity) for activity in ActivityType
        },
        "measurement_options": [
            {
                "value": measurement.value,
                "label": measurement_display(measurement, ActivityType.OTHER),
            }
            for measurement in Measurement
            if measurement is not Measurement.DURATION
        ],
        "selected_measurements": (
            selected_measurement_values(form) if form is not None else []
        ),
    }


@router.get("", response_class=HTMLResponse)
async def list_exercises(
    request: Request,
    filters: ExerciseFilters = Depends(),
    offset: int = Query(0, ge=0),
    limit: int = Query(9, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    exercises, total = await ExerciseRepository(db).get_all(
        filters, offset=offset, limit=limit
    )
    return render(
        request=request,
        template="exercises/list.html",
        context={
            "exercises": exercises,
            "total": total,
            "offset": offset,
            "limit": limit,
            "has_next": offset + limit < total,
            "has_prev": offset > 0,
            "filters": filters,
            "muscle_groups": list(MuscleGroup),
            "equipment_list": list(Equipment),
            "categories": list(ExerciseCategory),
            "exercise_types": list(ExerciseType),
            "activity_types": list(ActivityType),
            "activity_labels": {
                activity.value: activity_type_label(activity)
                for activity in ActivityType
            },
        },
        current_user=current_user,
        active_page="exercises",
    )


@router.get("/search", response_class=JSONResponse)
async def search_exercises(
    q: str = Query(default="", min_length=0),
    exercise_type: ExerciseType | None = Query(None, alias="type"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    filters = ExerciseFilters(search=q, type=exercise_type)
    exercises = await ExerciseRepository(db).quick_matches(filters)
    return [
        {
            **workout_exercise_selection(e),
            "equipment": e.equipment.value if e.equipment else None,
            "category": e.category.value if e.category else None,
            "activity_type": e.activity_type.value if e.activity_type else None,
        }
        for e in exercises
    ]


@router.get("/new", response_class=HTMLResponse)
async def new_exercise_form(
    request: Request,
    current_user: User = Depends(require_current_user),
):
    return render(
        request=request,
        template="exercises/new.html",
        context=_new_exercise_context(),
        current_user=current_user,
        active_page="exercises",
    )


@router.get("/{exercise_id}", response_class=HTMLResponse)
async def get_exercise(
    request: Request,
    exercise_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    repo = ExerciseRepository(db)
    exercise = await repo.get_by_id(exercise_id)
    if not exercise:
        raise HTTPException(status_code=404, detail="Exercise not found")

    return _detail(request, current_user, exercise)


def _detail(request, current_user, exercise, error=None, selected=None):
    if selected is None:
        selected = (
            [NONE] if exercise.requirements == [] else exercise.requirements or []
        )
    muscle_colors = {muscle.value: "#ffffff" for muscle in MuscleGroup}
    for exercise_muscle in exercise.muscles:
        muscle_colors[exercise_muscle.muscle.value] = MUSCLE_ROLE_COLORS[
            exercise_muscle.role
        ]
    supported_measurements = [
        measurement_display(measurement, exercise.activity_type)
        for measurement in exercise_supported_measurements(
            exercise.activity_type, exercise.supported_measurements
        )
    ]

    return render(
        request=request,
        template="exercises/detail.html",
        status_code=422 if error else 200,
        context={
            "exercise": exercise,
            "requirements_label": describe_requirements(exercise.requirements),
            "equipment_error": error,
            **_equipment_context(selected),
            "muscle_colors": muscle_colors,
            "supported_measurements": supported_measurements,
            "activity_label": (
                activity_type_label(exercise.activity_type)
                if exercise.activity_type
                else None
            ),
        },
        current_user=current_user,
        active_page="exercises",
    )


@router.post("", response_class=HTMLResponse)
async def create_exercise(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    form = await request.form()
    body, errors = parse_exercise_form(form)

    # Re-render the form with errors if validation failed
    if errors:
        return render(
            request=request,
            template="exercises/new.html",
            context={
                **_new_exercise_context(form),
                "errors": errors,
                "form": form,
                "muscle_rows": body.muscles if body else [None],
            },
            current_user=current_user,
            active_page="exercises",
            status_code=422,
        )

    repo = ExerciseRepository(db)

    exercise_id = await repo.create(body.model_dump(), user_id=current_user.id)
    if exercise_id is None:
        return render(
            request=request,
            template="exercises/new.html",
            context={
                **_new_exercise_context(form),
                "errors": {"name": f"'{body.name}' already exists"},
                "form": form,
                "muscle_rows": body.muscles,
            },
            current_user=current_user,
            active_page="exercises",
            status_code=409,
        )

    await db.commit()

    return RedirectResponse(url="/exercises", status_code=303)


@router.post("/{exercise_id}/equipment")
async def edit_equipment(
    request: Request,
    exercise_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    exercise = await ExerciseRepository(db).get_by_id(exercise_id)
    if not exercise or exercise.created_by != current_user.id:
        raise HTTPException(status_code=404, detail="Exercise not found")
    form = await request.form()
    selected = form.getlist("requirements")
    try:
        exercise.requirements = parse_requirements(
            selected,
            EquipmentContext(
                exercise.name,
                exercise.equipment.value if exercise.equipment else None,
                exercise.activity_type.value if exercise.activity_type else None,
            ),
        )
    except ValueError as exc:
        return _detail(request, current_user, exercise, str(exc), selected)
    await db.commit()
    return RedirectResponse(url=f"/exercises/{exercise_id}", status_code=303)
