from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy import delete, select
from sqlalchemy.dialects.postgresql import insert as postgres_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import OfficialProgram, SavedProgram, User
from app.dependencies import get_db, require_current_user
from app.frontend import render
from app.repositories.program_repo import ProgramRepository
from app.schemas.program import parse_program_form
from app.services.cardio_results import cardio_measurement_rows
from app.services.plan_mutations import (
    PlanHasActiveSession,
    PlanMutations,
    PlanNotFound,
)
from app.services.program_catalog import (
    EXPERIENCE,
    GOALS,
    CatalogFilters,
    CatalogListing,
)

router = APIRouter(prefix="/programs", tags=["programs"])


@router.get("", response_class=HTMLResponse)
async def list_programs(
    request: Request,
    archived: bool = False,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    programs = await ProgramRepository(db).get_all_for_user(
        current_user.id, archived=archived
    )
    return render(
        request,
        "programs/list.html",
        {
            "programs": programs,
            "archived": archived,
        },
        current_user=current_user,
        active_page="programs",
    )


@router.get("/new", response_class=HTMLResponse)
async def new_program_form(
    request: Request,
    current_user: User = Depends(require_current_user),
):
    return render(
        request,
        "programs/new.html",
        {},
        current_user=current_user,
        active_page="programs",
    )


@router.get("/saved", response_class=HTMLResponse)
async def saved_programs(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    official = await db.scalars(
        select(OfficialProgram)
        .join(SavedProgram)
        .where(SavedProgram.user_id == current_user.id)
        .order_by(OfficialProgram.name)
    )
    return render(
        request,
        "programs/saved.html",
        {
            "listings": [CatalogListing.from_official(program) for program in official],
            "query_suffix": "?from_saved=true",
            "sources": {"official": "Official"},
        },
        current_user=current_user,
        active_page="programs",
    )


@router.get("/discover", response_class=HTMLResponse)
async def discover_programs(
    request: Request,
    archived: bool = False,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    official = await db.scalars(select(OfficialProgram).order_by(OfficialProgram.name))
    catalog = [CatalogListing.from_official(program) for program in official]
    filters = CatalogFilters.from_query(request.query_params)
    sources = {"official": "Official", "community": "Community"}
    durations = sorted(
        {item.duration_weeks for item in catalog if item.duration_weeks is not None}
    )
    filter_choices = (
        (
            "source",
            "Source",
            [
                (key, label)
                for key, label in sources.items()
                if any(item.source == key for item in catalog)
            ],
        ),
        ("experience", "Experience", EXPERIENCE.items()),
        ("frequency", "Sessions per week", [(str(n), n) for n in range(1, 8)]),
        (
            "duration",
            "Planned duration",
            [
                ("open-ended", "Open-ended"),
                *((str(weeks), f"{weeks} weeks") for weeks in durations),
            ],
        ),
    )
    return render(
        request,
        "programs/discover.html",
        {
            "listings": [item for item in catalog if filters.matches(item)],
            "archived": archived,
            "query_suffix": f"?{request.query_params}" if request.query_params else "",
            "filters": filters,
            "filter_choices": filter_choices,
            "goals": GOALS,
            "equipment_options": sorted(
                {equipment for item in catalog for equipment in item.equipment}
            ),
            "sources": sources,
        },
        current_user=current_user,
        active_page="programs",
    )


@router.get("/discover/{listing_id}", response_class=HTMLResponse)
async def preview_official_program(
    request: Request,
    listing_id: str,
    archived: bool = False,
    from_saved: bool = False,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    listing = await db.get(OfficialProgram, listing_id)
    if listing is None:
        raise HTTPException(status_code=404, detail="Official Program not found")
    return render(
        request,
        "programs/official_preview.html",
        {
            "listing": listing,
            "archived": archived,
            "from_saved": from_saved,
            "saved": await db.get(SavedProgram, (current_user.id, listing_id))
            is not None,
            "cardio_measurement_rows": cardio_measurement_rows,
            "query_suffix": f"?{request.query_params}" if request.query_params else "",
        },
        current_user=current_user,
        active_page="programs",
    )


@router.post("/discover/{listing_id}/save")
@router.post("/discover/{listing_id}/unsave")
async def update_saved_program(
    request: Request,
    listing_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    if await db.get(OfficialProgram, listing_id) is None:
        raise HTTPException(status_code=404, detail="Official Program not found")
    if request.url.path.endswith("/save"):
        insert = (
            sqlite_insert if db.get_bind().dialect.name == "sqlite" else postgres_insert
        )
        await db.execute(
            insert(SavedProgram)
            .values(user_id=current_user.id, listing_id=listing_id)
            .on_conflict_do_nothing(index_elements=["user_id", "listing_id"])
        )
    else:
        await db.execute(
            delete(SavedProgram).where(
                SavedProgram.user_id == current_user.id,
                SavedProgram.listing_id == listing_id,
            )
        )
    await db.commit()
    preview_path = request.url_for(
        "preview_official_program", listing_id=listing_id
    ).path
    return RedirectResponse(
        preview_path + (f"?{request.url.query}" if request.url.query else ""),
        status_code=303,
    )


@router.get("/{program_id}", response_class=HTMLResponse)
async def get_program(
    request: Request,
    program_id: str,
    archived_workouts: bool = False,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    repo = ProgramRepository(db)
    program = await repo.get_by_id(program_id, current_user.id)
    if not program:
        raise HTTPException(status_code=404, detail="Program not found")

    if archived_workouts:
        workouts = [workout for workout in program.workouts if workout.is_archived]
    elif program.is_archived:
        workouts = program.workouts
    else:
        workouts = program.available_workouts

    return render(
        request,
        "programs/detail.html",
        {
            "program": program,
            "workouts": workouts,
            "archived_workouts": archived_workouts,
        },
        current_user=current_user,
        active_page="programs",
    )


@router.post("/{program_id}/delete", include_in_schema=False)
@router.post("/{program_id}/archive", response_class=HTMLResponse)
async def archive_program(
    program_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    try:
        await PlanMutations(db).set_archived(current_user.id, program_id, archived=True)
    except PlanNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PlanHasActiveSession as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return RedirectResponse(url="/programs", status_code=303)


@router.post("/{program_id}/restore", response_class=HTMLResponse)
async def restore_program(
    program_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    try:
        await PlanMutations(db).set_archived(
            current_user.id, program_id, archived=False
        )
    except PlanNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return RedirectResponse(url=f"/programs/{program_id}", status_code=303)


@router.post("", response_class=HTMLResponse)
async def create_program(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    form = await request.form()
    program_data, errors = parse_program_form(form)
    if errors:
        return render(
            request,
            "programs/new.html",
            {
                "errors": errors,
                "form": form,
            },
            current_user=current_user,
            active_page="programs",
            status_code=422,
        )

    repo = ProgramRepository(db)
    program = await repo.create(
        user_id=current_user.id,
        name=program_data.name,
        description=program_data.description,
        duration_weeks=program_data.duration_weeks,
    )
    await db.commit()

    return RedirectResponse(url=f"/programs/{program.id}", status_code=303)
