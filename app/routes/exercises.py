from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import User
from app.db.models.exercise import Equipment, ExerciseCategory, MuscleGroup, MuscleRole
from app.dependencies import get_db, require_current_user
from app.frontend import render
from app.repositories.exercise_repo import ExerciseRepository
from app.schemas.exercise import ExerciseCreate, MuscleSchema

router = APIRouter(prefix="/exercises", tags=["exercises"])


@router.get("", response_class=HTMLResponse)
async def list_exercises(
    request: Request,
    muscle: MuscleGroup | None = Query(None),
    equipment: Equipment | None = Query(None),
    category: ExerciseCategory | None = Query(None),
    search: str | None = Query(None),
    offset: int = Query(0, ge=0),
    limit: int = Query(9, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    exercises, total = await ExerciseRepository(db).get_all(
        muscle=muscle,
        equipment=equipment,
        category=category,
        search=search,
        offset=offset,
        limit=limit,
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
            "filters": {
                "muscle": muscle,
                "equipment": equipment,
                "category": category,
                "search": search,
            },
            "muscle_groups": list(MuscleGroup),
            "equipment_list": list(Equipment),
            "categories": list(ExerciseCategory),
            "current_user": current_user,
        },
        active_page="exercises",
    )


@router.get("/search", response_class=JSONResponse)
async def search_exercises(
    q: str = Query(default="", min_length=0),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    repo = ExerciseRepository(db)
    exercises, _ = await repo.get_all(search=q, limit=10)
    return [
        {
            "id": e.id,
            "name": e.name,
            "equipment": e.equipment.value,
            "category": e.category.value,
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
        context={
            "muscle_groups": list(MuscleGroup),
            "equipment_list": list(Equipment),
            "categories": list(ExerciseCategory),
            "muscle_roles": list(MuscleRole),
            "current_user": current_user,
        },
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

    role_colors = {
        MuscleRole.PRIMARY: "#ef4444",
        MuscleRole.SECONDARY: "#facc15",
        MuscleRole.TERTIARY: "#22c55e",
    }
    muscle_colors = {muscle.value: "#ffffff" for muscle in MuscleGroup}
    for exercise_muscle in exercise.muscles:
        muscle_colors[exercise_muscle.muscle.value] = role_colors[
            exercise_muscle.role
        ]

    return render(
        request=request,
        template="exercises/detail.html",
        context={
            "exercise": exercise,
            "muscle_colors": muscle_colors,
            "current_user": current_user,
        },
        active_page="exercises",
    )


@router.post("", response_class=HTMLResponse)
async def create_exercise(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    form = await request.form()

    muscles = []
    i = 0
    while f"muscles[{i}][muscle]" in form:
        muscles.append(
            MuscleSchema(
                muscle=form[f"muscles[{i}][muscle]"],
                role=form[f"muscles[{i}][role]"],
            )
        )
        i += 1

    errors = {}

    if not form.get("name"):
        errors["name"] = "Name is required"

    if not muscles:
        errors["muscles"] = "At least one muscle is required"
    elif not any(m.role.value == "primary" for m in muscles):
        errors["muscles"] = "At least one primary muscle is required"

    # Re-render the form with errors if validation failed
    if errors:
        return render(
            request=request,
            template="exercises/new.html",
            context={
                "errors": errors,
                "form": form,  # repopulate fields
                "muscle_groups": list(MuscleGroup),
                "equipment_list": list(Equipment),
                "categories": list(ExerciseCategory),
                "muscle_roles": list(MuscleRole),
            },
            active_page="exercises",
            status_code=422,
        )

    repo = ExerciseRepository(db)

    existing = await repo.get_by_name(form["name"])
    if existing:
        return render(
            request=request,
            template="exercises/new.html",
            context={
                "errors": {"name": f"'{form['name']}' already exists"},
                "form": form,
                "muscle_groups": list(MuscleGroup),
                "equipment_list": list(Equipment),
                "categories": list(ExerciseCategory),
                "muscle_roles": list(MuscleRole),
            },
            active_page="exercises",
            status_code=409,
        )

    body = ExerciseCreate(
        name=form["name"],
        description=form.get("description"),
        category=form["category"],
        equipment=form["equipment"],
        instructions=form.get("instructions"),
        video_url=form.get("video_url"),
        muscles=muscles,
    )

    await repo.create(body.model_dump(), user_id=current_user.id)
    await db.commit()

    return RedirectResponse(url="/exercises", status_code=303)
