from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import OfficialProgram, User
from app.dependencies import get_db, require_current_user
from app.frontend import render
from app.repositories.program_repo import ProgramRepository
from app.repositories.saved_program_repo import SavedProgramRepository
from app.schemas.program import parse_program_form
from app.services.cardio_results import cardio_measurement_rows
from app.services.plan_mutations import (
    PlanHasActiveSession,
    PlanMutations,
    PlanNotFound,
    PlanUnavailable,
)
from app.services.program_catalog import (
    EXPERIENCE,
    GOALS,
    CatalogFilters,
    CatalogListing,
)

from app.services.program_following import follow_program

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
    archived: bool = False,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    official = await SavedProgramRepository(db).listings(current_user.id)
    return render(
        request,
        "programs/saved.html",
        {
            "listings": [CatalogListing.from_official(program) for program in official],
            "archived": archived,
            "query_suffix": "?from_saved=true" + ("&archived=true" if archived else ""),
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
    listing = await require_official_listing(db, listing_id)
    programs = ProgramRepository(db)
    followed_copy = await programs.get_followed_copy(current_user.id, listing_id)
    archived_copies = (
        await programs.get_archived_copies(current_user.id, listing_id)
        if followed_copy is None
        else []
    )
    return render(
        request,
        "programs/official_preview.html",
        {
            "listing": listing,
            "followed_copy": followed_copy,
            "archived_copies": archived_copies,
            "archived": archived,
            "from_saved": from_saved,
            "saved": await SavedProgramRepository(db).contains(
                current_user.id, listing_id
            ),
            "cardio_measurement_rows": cardio_measurement_rows,
            "query_suffix": f"?{request.query_params}" if request.query_params else "",
        },
        current_user=current_user,
        active_page="programs",
    )


@router.post("/discover/{listing_id}/save")
async def save_program(
    request: Request,
    listing_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    await require_official_listing(db, listing_id)
    await SavedProgramRepository(db).save(current_user.id, listing_id)
    await db.commit()
    return saved_program_redirect(request, listing_id)


@router.post("/discover/{listing_id}/unsave")
async def unsave_program(
    request: Request,
    listing_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    await require_official_listing(db, listing_id)
    await SavedProgramRepository(db).unsave(current_user.id, listing_id)
    await db.commit()
    return saved_program_redirect(request, listing_id)


async def require_official_listing(
    db: AsyncSession, listing_id: str
) -> OfficialProgram:
    listing = await db.get(OfficialProgram, listing_id)
    if listing is None:
        raise HTTPException(status_code=404, detail="Official Program not found")
    return listing


def saved_program_redirect(request: Request, listing_id: str) -> RedirectResponse:
    preview_path = request.url_for(
        "preview_official_program", listing_id=listing_id
    ).path
    return RedirectResponse(
        preview_path + (f"?{request.url.query}" if request.url.query else ""),
        status_code=303,
    )


@router.post("/discover/{listing_id}/follow")
async def follow_official_program(
    listing_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    try:
        program_id = await follow_program(db, current_user.id, listing_id)
    except PlanNotFound as exc:
        await db.rollback()
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PlanUnavailable as exc:
        await db.rollback()
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return RedirectResponse(url=f"/programs/{program_id}", status_code=303)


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
    except PlanUnavailable as exc:
        await db.rollback()
        raise HTTPException(status_code=409, detail=str(exc)) from exc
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
