from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import OfficialProgram, User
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


@router.get("/discover", response_class=HTMLResponse)
async def discover_programs(
    request: Request,
    archived: bool = False,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    listings = await db.scalars(select(OfficialProgram).order_by(OfficialProgram.name))
    return render(
        request,
        "programs/discover.html",
        {"listings": listings.all(), "archived": archived},
        current_user=current_user,
        active_page="programs",
    )


@router.get("/discover/{listing_id}", response_class=HTMLResponse)
async def preview_official_program(
    request: Request,
    listing_id: str,
    archived: bool = False,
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
            "cardio_measurement_rows": cardio_measurement_rows,
        },
        current_user=current_user,
        active_page="programs",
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
