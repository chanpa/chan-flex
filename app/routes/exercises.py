from typing import Literal
from urllib.parse import urlencode
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models import User, CommunityReport, Exercise
from app.db.models.exercise import (
    ExerciseCopy,
    ExerciseMuscle,
    SavedExercise,
    ActivityType,
    Equipment,
    ExerciseCategory,
    ExerciseType,
    MuscleGroup,
    MuscleRole,
)
from app.dependencies import get_db, require_current_user
from app.exercise_catalog import DEFAULT_EXERCISES_BY_ID
from app.frontend import render
from app.routes.library import library_search_suffix, matches_search
from app.routes.archives import archive_redirect
from app.isometric_exercises import HOLDS
from app.repositories.exercise_repo import ExerciseFilters, ExerciseRepository
from app.schemas.exercise import parse_exercise_form, selected_values, video_url_error
from app.services.activity_types import (
    Measurement,
    activity_type_label,
    exercise_supported_measurements,
    measurement_display,
)
from app.services.community_reports import has_report, file_report
from app.services.equipment import (
    CATEGORY_CHOICES,
    CATEGORY_ITEMS,
    NONE,
    REQUIREMENT_OPTIONS,
    EquipmentContext,
    describe_requirements,
    parse_requirements,
)
from app.services.exercise_revisions import reviewed_exercise
from app.services.exercise_publication import publication, Release
from app.services.user_writes import lock_user_writes
from app.services.muscles import MUSCLE_ROLE_COLORS
from app.services.workout_views import workout_exercise_selection

router = APIRouter(prefix="/exercises", tags=["exercises"])
catalog_router = APIRouter(prefix="/discover", tags=["discover"])


def _muscle_palette(exercise):
    muscle_colors = {muscle.value: "#ffffff" for muscle in MuscleGroup}
    for exercise_muscle in exercise.muscles:
        muscle_colors[exercise_muscle.muscle.value] = MUSCLE_ROLE_COLORS[
            exercise_muscle.role
        ]
    return muscle_colors


def _equipment_context(selected):
    return {
        "requirement_options": REQUIREMENT_OPTIONS,
        "category_items": CATEGORY_ITEMS,
        "category_choices": CATEGORY_CHOICES,
        "selected_requirements": selected,
    }


def _new_exercise_context(form=None) -> dict:
    return {
        **_equipment_context(form.getlist("requirements") if form else []),
        "muscle_groups": list(MuscleGroup),
        "equipment_list": list(Equipment),
        "categories": list(ExerciseCategory),
        "muscle_roles": list(MuscleRole),
        "muscle_colors": {m.value: f"var(--{m.value}, white)" for m in MuscleGroup},
        "role_colors": {
            role.value: color for role, color in MUSCLE_ROLE_COLORS.items()
        },
        "muscle_rows": [
            {
                "muscle": form[key],
                "role": form.get(key.removesuffix("[muscle]") + "[role]"),
            }
            for key in form or ()
            if key.startswith("muscles[") and key.endswith("][muscle]")
        ]
        or [None],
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


@catalog_router.get("/exercises", response_class=HTMLResponse)
@router.get("/archived", response_class=HTMLResponse)
@router.get("/mine", response_class=HTMLResponse, include_in_schema=False)
@router.get("", response_class=HTMLResponse)
async def list_exercises(
    request: Request,
    filters: ExerciseFilters = Depends(),
    archived: bool = Query(False, include_in_schema=False),
    offset: int = Query(0, ge=0),
    limit: int = Query(9, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    personal = not request.url.path.endswith("/discover/exercises")
    if archived and personal:
        return archive_redirect(request, "/exercises/archived")
    archived = request.url.path.endswith("/archived")
    if personal:
        filters.search = filters.search.strip() if filters.search else None
        filters.source = None
        filters.isometric = False
        filters.body_area = filters.tendon = None
    exercises, total = await ExerciseRepository(db).get_all(
        filters,
        owner_id=current_user.id if personal else None,
        archived=personal and archived,
        offset=offset,
        limit=limit,
    )
    return render(
        request=request,
        template="exercises/list.html" if personal else "exercises/discover.html",
        context={
            "saved_ids": set()
            if personal
            else set(
                await db.scalars(
                    select(SavedExercise.exercise_id).where(
                        SavedExercise.user_id == current_user.id
                    )
                )
            ),
            "muscle_palette": _muscle_palette,
            "personal": personal,
            "archived": personal and archived,
            "exercises": exercises,
            "total": total,
            "offset": offset,
            "limit": limit,
            "has_next": offset + limit < total,
            "has_prev": offset > 0,
            "filters": filters,
            "body_areas": sorted({hold.focus.area for hold in HOLDS}),
            "tendons": sorted({hold.focus.tendon for hold in HOLDS}),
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
    collection: Literal["Library", "Discover"] | None = None,
    holds: bool = False,
    offset: int = Query(0, ge=0),
    q: str = Query(default="", min_length=0),
    exercise_type: ExerciseType | None = Query(None, alias="type"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    filters = ExerciseFilters(search=q, type=exercise_type)
    repo = ExerciseRepository(db)
    if collection:
        filters.timed = holds
        matches, total = await repo.get_all(
            filters,
            owner_id=current_user.id if collection == "Library" else None,
            offset=offset,
        )
        return {
            "total": total,
            "items": [
                {
                    **_picker_option(ex),
                    "colors": {
                        m.muscle.value: MUSCLE_ROLE_COLORS[m.role] for m in ex.muscles
                    },
                }
                for ex in matches
            ],
        }
    exercises = await repo.quick_matches(filters, current_user.id)
    return [_picker_option(e) for e in exercises]


def _picker_option(exercise: Exercise) -> dict:
    return {
        **workout_exercise_selection(exercise),
        "equipment": exercise.equipment.value if exercise.equipment else None,
        "category": exercise.category.value if exercise.category else None,
        "activity_type": exercise.activity_type.value
        if exercise.activity_type
        else None,
    }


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


@router.get("/saved", response_class=HTMLResponse)
@router.get("/published", response_class=HTMLResponse)
async def exercise_collection(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    saved = request.url.path.endswith("/saved")
    query = (
        select(Exercise)
        .options(selectinload(Exercise.muscles))
        .where(Exercise.is_shared)
        .order_by(Exercise.name, Exercise.id)
    )
    if saved:
        query = query.join(SavedExercise).where(
            SavedExercise.user_id == current_user.id
        )
    else:
        query = query.where(
            Exercise.created_by == current_user.id, Exercise.source_id.is_not(None)
        )
    return render(
        request,
        "exercises/collection.html",
        {
            "destination": "Saved" if saved else "Published",
            "content_type": "Exercises",
            "muscle_palette": _muscle_palette,
            "movements": [
                item
                for item in await db.scalars(query)
                if matches_search(request, item.name, item.public_author)
            ],
        },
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
    if not exercise or (exercise.is_shared and exercise.is_archived):
        raise HTTPException(status_code=404, detail="Exercise not found")

    if exercise.is_shared:
        return _exercise_redirect(request, f"/discover/exercises/{exercise_id}")
    return _detail(
        request, current_user, exercise, listing=await publication(db, exercise.id)
    )


async def _existing_copy(db, user_id, listing_id):
    return await db.scalar(
        select(Exercise)
        .join(ExerciseCopy, ExerciseCopy.exercise_id == Exercise.id)
        .where(
            ExerciseCopy.user_id == user_id,
            ExerciseCopy.listing_id == listing_id,
            Exercise.created_by == user_id,
            ~Exercise.is_shared,
        )
    )


@catalog_router.post("/exercises/{exercise_id}/copy")
async def copy_exercise(
    request: Request,
    exercise_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    form = await request.form()
    await lock_user_writes(db, current_user.id)
    source = await db.scalar(
        select(Exercise)
        .options(selectinload(Exercise.muscles))
        .where(Exercise.id == exercise_id, Exercise.is_shared, ~Exercise.is_archived)
        .with_for_update()
    )
    if not source:
        raise HTTPException(404, "Exercise not found")
    if source.created_by == current_user.id and source.source_id:
        return RedirectResponse(f"/exercises/{source.source_id}", 303)
    if existing := await _existing_copy(db, current_user.id, exercise_id):
        return RedirectResponse(f"/exercises/{existing.id}", 303)
    revision = reviewed_exercise(source)["revision"]
    if form.get("revision") != revision:
        raise HTTPException(
            409, "Exercise changed. Review the current Exercise before copying."
        )
    # A simultaneous manual creation may reserve the same name. The repository
    # claims it atomically, including names still held by archived Exercises.
    repo = ExerciseRepository(db)
    name = source.name
    number = 1
    while True:
        private_id = await repo.create(
            {
                "name": name,
                "description": source.description,
                "instructions": source.instructions,
                "video_url": source.video_url,
                "exercise_type": source.exercise_type,
                "strength_unit": source.strength_unit,
                "category": source.category,
                "activity_type": source.activity_type,
                "supported_measurements": source.supported_measurements,
                "equipment": source.equipment,
                "requirements": source.requirements,
                "muscles": [
                    {"muscle": m.muscle, "role": m.role} for m in source.muscles
                ],
            },
            user_id=current_user.id,
        )
        if private_id:
            break
        suffix = " (copy)" if number == 1 else f" (copy {number})"
        name = source.name[: 100 - len(suffix)] + suffix
        number += 1
    db.add(
        ExerciseCopy(
            user_id=current_user.id,
            listing_id=source.id,
            exercise_id=private_id,
            revision=revision,
        )
    )
    await db.commit()
    return RedirectResponse(f"/exercises/{private_id}", 303)


@catalog_router.get("/exercises/{exercise_id}", response_class=HTMLResponse)
async def preview_exercise(
    request: Request,
    exercise_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    # A published Official option carries its reserved ID, even on installations
    # with a different local binding or where it has not yet been installed.
    definition = DEFAULT_EXERCISES_BY_ID.get(exercise_id)
    if definition and request.query_params.get("from_workout") == "true":
        binding = await db.scalar(
            select(Exercise.id).where(
                Exercise.official_key == definition["official_key"]
            )
        )
        if binding is None:
            data = definition.copy()
            data.setdefault("exercise_type", ExerciseType.STRENGTH)
            data.setdefault("strength_unit", "reps")
            muscles = [ExerciseMuscle(**row) for row in data.pop("muscles")]
            preview = Exercise(**data, muscles=muscles, is_shared=True)
            return _detail(request, current_user, preview, uninstalled=True)
        exercise_id = binding
    exercise = await _active_catalog_exercise(db, exercise_id)
    key = (current_user.id, exercise_id)
    return _detail(
        request,
        current_user,
        exercise,
        private_copy=await _existing_copy(db, *key),
        saved=await db.get(SavedExercise, key),
        reported=exercise.revisions
        and await has_report(db, *key, exercise.revision_number),
    )


def _detail(
    request,
    current_user,
    exercise,
    error=None,
    selected=None,
    attempted_equipment=None,
    *,
    saved=None,
    reported=None,
    listing=None,
    draft=None,
    edit_error=None,
    uninstalled=False,
    private_copy=None,
):
    from_published = (
        request.query_params.get("from_published") == "true"
        and exercise.created_by == current_user.id
        and bool(listing or exercise.source_id)
    )
    equipment = exercise.equipment.value if exercise.equipment else ""
    if selected is None:
        selected = (
            [NONE] if exercise.requirements == [] else exercise.requirements or []
        )
    muscle_colors = _muscle_palette(exercise)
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
            "uninstalled": uninstalled,
            "private_copy": private_copy,
            "copy_revision": reviewed_exercise(exercise)["revision"]
            if exercise.is_shared and not uninstalled
            else None,
            "listing": listing,
            "from_published": from_published,
            "saved": saved,
            "reported": reported,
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
        active_page="discover"
        if exercise.is_shared
        and not from_published
        and request.query_params.get("from_saved") != "true"
        else "library",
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
            },
            current_user=current_user,
            active_page="library",
            status_code=409,
        )

    await db.commit()

    if request.query_params.get("picker") == "1":
        exercise = await repo.get_by_id(exercise_id, current_user.id)
        return render(
            request=request,
            template="exercises/_selected.html",
            context={"selection": _picker_option(exercise)},
            current_user=current_user,
        )
    if workout_id:
        prefix = f"/programs/{program_id}" if program_id else ""
        params = {
            key: request.query_params[key]
            for key in ("edit_id", "alternative_to")
            if key in request.query_params
        }
        params["new_exercise"] = exercise_id
        return RedirectResponse(
            f"{prefix}/workouts/{workout_id}?{urlencode(params)}#exercise-editor",
            status_code=303,
        )
    library = request.url.replace(path="/exercises").remove_query_params(
        ["offset", "isometric", "body_area", "tendon"]
    )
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
    await lock_user_writes(db, current_user.id)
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
        return _detail(
            request,
            current_user,
            exercise,
            str(exc),
            selected,
            category,
            listing=await publication(db, exercise.id),
        )
    exercise.equipment = Equipment(category) if category else None
    exercise.requirements = requirements
    await db.commit()
    return _exercise_redirect(request, f"/exercises/{exercise_id}")


@router.post("/{exercise_id}/publish/preview")
@router.post("/{exercise_id}/publish")
async def publish_exercise(
    request: Request,
    exercise_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    form = await request.form()
    await lock_user_writes(db, current_user.id)
    exercise = await _personal_exercise(db, exercise_id, current_user)
    name = str(form.get("display_name", "")).strip()
    if not 1 <= len(name) <= 100:
        raise HTTPException(422, "Choose a public name up to 100 characters.")
    release = Release(exercise, await publication(db, exercise_id), name)
    from_published = (
        bool(release.listing) and request.query_params.get("from_published") == "true"
    )
    if request.url.path.endswith("/preview"):
        return render(
            request,
            "exercises/publish.html",
            {
                "release": release,
                "exercise": exercise if from_published else None,
                "from_published": from_published,
            },
            current_user=current_user,
            active_page="library",
        )
    if form.get("preview_digest") != release.digest:
        raise HTTPException(409, "Exercise or listing changed. Review a new preview.")
    listing = release.apply(db)
    url = f"/discover/exercises/{listing.id}" + (
        "?from_published=true" if from_published else ""
    )
    await db.commit()
    return RedirectResponse(url, 303)


@router.post("/{exercise_id}/withdraw")
async def withdraw_exercise(
    request: Request,
    exercise_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    form = await request.form()
    await lock_user_writes(db, current_user.id)
    await _personal_exercise(db, exercise_id, current_user)
    listing = await publication(db, exercise_id)
    if (
        not listing
        or listing.is_archived
        or form.get("revision") != str(listing.revision_number)
    ):
        raise HTTPException(409, "Review the current publication before withdrawing.")
    listing.is_archived = True
    await db.commit()
    return RedirectResponse("/exercises/published", 303)


async def _active_catalog_exercise(db: AsyncSession, exercise_id: str) -> Exercise:
    exercise = await ExerciseRepository(db).get_by_id(exercise_id)
    if not exercise or exercise.is_archived:
        raise HTTPException(404, "Exercise not found")
    return exercise


@catalog_router.post("/exercises/{exercise_id}/save")
@router.post("/{exercise_id}/save", include_in_schema=False)
@catalog_router.post("/exercises/{exercise_id}/unsave")
@router.post("/{exercise_id}/unsave", include_in_schema=False)
@catalog_router.post("/exercises/{exercise_id}/report")
@router.post("/{exercise_id}/report", include_in_schema=False)
async def catalog_action(
    request: Request,
    exercise_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    form = await request.form()
    key = (current_user.id, exercise_id)
    if request.url.path.endswith("/report"):
        exercise = await _active_catalog_exercise(db, exercise_id)
        if exercise.created_by == current_user.id:
            raise HTTPException(403, "Authors cannot report their own listing")
        revision = exercise.revision_number
        if not revision or str(revision) != form.get("revision"):
            raise HTTPException(409, "Review the current revision before reporting.")
        reason = str(form.get("reason", "")).strip()
        if not reason:
            raise HTTPException(422, "Enter a reason.")
        report = CommunityReport(
            reporter_id=current_user.id,
            listing_id=exercise_id,
            revision=revision,
            reason=reason,
            snapshot={"kind": "exercise", **exercise.revisions[-1]},
        )
        if not await file_report(db, report):
            raise HTTPException(503, "We couldn't save your report. Please try again.")
        return _exercise_redirect(request, f"/discover/exercises/{exercise_id}")
    await lock_user_writes(db, current_user.id)
    if request.url.path.endswith("/unsave"):
        if bookmark := await db.get(SavedExercise, key):
            await db.delete(bookmark)
        await db.commit()
        if request.query_params.get("from_saved") == "true":
            return RedirectResponse(
                "/exercises/saved" + library_search_suffix(request), 303
            )
        return _exercise_redirect(request, f"/discover/exercises/{exercise_id}")
    exercise = await _active_catalog_exercise(db, exercise_id)
    if exercise.created_by == current_user.id:
        raise HTTPException(409, "You cannot bookmark your own Exercise.")
    if not await db.get(SavedExercise, key):
        db.add(SavedExercise(user_id=current_user.id, exercise_id=exercise_id))
    await db.commit()
    return _exercise_redirect(request, f"/discover/exercises/{exercise_id}")


@router.post("/{exercise_id}/{action}")
async def manage_personal_exercise(
    request: Request,
    exercise_id: str,
    action: Literal["edit", "archive", "restore"],
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    await lock_user_writes(db, current_user.id)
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
                request,
                current_user,
                exercise,
                draft=form,
                edit_error=message,
                listing=await publication(db, exercise.id),
            )
        exercise.description = form.get("description") or None
        exercise.instructions = form.get("instructions") or None
        exercise.video_url = form.get("video_url") or None
    else:
        exercise.is_archived = action == "archive"
    await db.commit()
    return _exercise_redirect(request, f"/exercises/{exercise_id}")
