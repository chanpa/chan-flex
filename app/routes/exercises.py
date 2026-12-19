from typing import Literal
from urllib.parse import urlencode
from uuid import UUID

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
from app.schemas.exercise import parse_exercise_form, selected_values, video_url_error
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
            selected_values(form, "measurements") if form is not None else []
        ),
    }


@router.get("/mine", response_class=HTMLResponse)
@router.get("", response_class=HTMLResponse)
async def list_exercises(
    request: Request,
    filters: ExerciseFilters = Depends(),
    offset: int = Query(0, ge=0),
    limit: int = Query(9, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    personal = request.url.path.endswith("/mine")
    exercises, total = await ExerciseRepository(db).get_all(
        filters,
        owner_id=current_user.id if personal else None,
        offset=offset,
        limit=limit,
    )
    return render(
        request=request,
        template="exercises/list.html",
        context={
            "personal": personal,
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
        active_page="library" if personal else "discover",
    )


@router.get("/search", response_class=JSONResponse)
async def search_exercises(
    q: str = Query(default="", min_length=0),
    exercise_type: ExerciseType | None = Query(None, alias="type"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    filters = ExerciseFilters(search=q, type=exercise_type)
    exercises = await ExerciseRepository(db).quick_matches(filters, current_user.id)
    return [
        {
            **workout_exercise_selection(e),
            "private": not e.is_shared,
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
        active_page="library",
    )


@router.get("/{exercise_id}", response_class=HTMLResponse)
async def get_exercise(
    request: Request,
    exercise_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    repo = ExerciseRepository(db)
    exercise = await repo.get_by_id(exercise_id, current_user.id)
    if not exercise:
        raise HTTPException(status_code=404, detail="Exercise not found")

    return _detail(request, current_user, exercise)


def _detail(
    request,
    current_user,
    exercise,
    error=None,
    selected=None,
    attempted_equipment=None,
    *,
    draft=None,
    edit_error=None,
):
    equipment = exercise.equipment.value if exercise.equipment else ""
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
        status_code=422 if error or edit_error else 200,
        context={
            "exercise": exercise,
            "requirements_label": describe_requirements(exercise.requirements),
            "equipment_error": error,
            "edit_error": edit_error,
            "details": draft if draft is not None else exercise,
            "equipment_list": list(Equipment),
            "selected_equipment": attempted_equipment if error else equipment,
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
        active_page="discover" if exercise.is_shared else "library",
    )


@router.post("", response_class=HTMLResponse)
async def create_exercise(
    request: Request,
    program_id: UUID | None = None,
    workout_id: UUID | None = None,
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
            active_page="library",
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
            active_page="library",
            status_code=409,
        )

    await db.commit()

    if program_id and workout_id:
        params = {
            key: request.query_params[key]
            for key in ("edit_id", "alternative_to")
            if key in request.query_params
        }
        params["new_exercise"] = exercise_id
        return RedirectResponse(
            f"/programs/{program_id}/workouts/{workout_id}?{urlencode(params)}#exercise-editor",
            status_code=303,
        )
    library = request.url.replace(path="/exercises/mine").remove_query_params("offset")
    return RedirectResponse(
        library.path + (f"?{library.query}" if library.query else ""), status_code=303
    )


def _exercise_redirect(request: Request, path: str) -> RedirectResponse:
    suffix = f"?{request.url.query}" if request.url.query else ""
    return RedirectResponse(url=path + suffix, status_code=303)


async def _personal_exercise(db, exercise_id, current_user):
    exercise = await ExerciseRepository(db).get_by_id(exercise_id, current_user.id)
    if not exercise or exercise.is_shared:
        raise HTTPException(status_code=404, detail="Exercise not found")
    return exercise


@router.post("/{exercise_id}/equipment")
async def edit_equipment(
    request: Request,
    exercise_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    exercise = await _personal_exercise(db, exercise_id, current_user)
    form = await request.form()
    selected = form.getlist("requirements")
    context = EquipmentContext.from_exercise(exercise)
    category = form.get("equipment", context.category)
    try:
        if not category and exercise.exercise_type == ExerciseType.STRENGTH:
            raise ValueError("Select equipment for a strength Exercise.")
        if category and category not in Equipment:
            raise ValueError("Select valid equipment.")
        if exercise.exercise_type == ExerciseType.STRENGTH and (
            (category == Equipment.BODYWEIGHT.value)
            != (exercise.equipment == Equipment.BODYWEIGHT)
        ):
            raise ValueError(
                "Create a new Exercise to switch between bodyweight and loaded strength."
            )
        requirements = parse_requirements(
            selected,
            EquipmentContext(context.name, category or None, context.activity_type),
        )
    except ValueError as exc:
        return _detail(request, current_user, exercise, str(exc), selected, category)
    exercise.equipment = Equipment(category) if category else None
    exercise.requirements = requirements
    await db.commit()
    return _exercise_redirect(request, f"/exercises/{exercise_id}")


@router.post("/{exercise_id}/{action}")
async def manage_personal_exercise(
    request: Request,
    exercise_id: str,
    action: Literal["edit", "archive", "restore"],
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    exercise = await _personal_exercise(db, exercise_id, current_user)
    if action == "edit":
        form = await request.form()
        if set(form) - {"description", "instructions", "video_url"}:
            raise HTTPException(
                status_code=422,
                detail="Create a new Exercise for a different movement or measurement.",
            )
        if message := video_url_error(form.get("video_url")):
            return _detail(
                request, current_user, exercise, draft=form, edit_error=message
            )
        exercise.description = form.get("description") or None
        exercise.instructions = form.get("instructions") or None
        exercise.video_url = form.get("video_url") or None
    else:
        exercise.is_archived = action == "archive"
    await db.commit()
    return _exercise_redirect(request, f"/exercises/{exercise_id}")
