import logging

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import User
from app.dependencies import get_db, require_current_user
from app.frontend import render
from app.repositories.program_repo import ProgramRepository

router = APIRouter(prefix="/programs", tags=["programs"])
logger = logging.getLogger("uvicorn.error")


@router.get("", response_class=HTMLResponse)
async def list_programs(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    programs = await ProgramRepository(db).get_all_for_user(current_user.id)
    return render(
        request,
        "programs/list.html",
        {
            "programs": programs,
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


@router.get("/{program_id}", response_class=HTMLResponse)
async def get_program(
    request: Request,
    program_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    repo = ProgramRepository(db)
    program = await repo.get_by_id(program_id, current_user.id)
    if not program:
        raise HTTPException(status_code=404, detail="Program not found")

    return render(
        request,
        "programs/detail.html",
        {
            "program": program,
        },
        current_user=current_user,
        active_page="programs",
    )


@router.post("/{program_id}/delete", response_class=HTMLResponse)
async def delete_program(
    request: Request,
    program_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    repo = ProgramRepository(db)
    program = await repo.get_by_id(program_id, current_user.id)
    if not program:
        raise HTTPException(status_code=404, detail="Program not found")

    await repo.delete(program)
    await db.commit()
    return RedirectResponse(url="/programs", status_code=303)


@router.post("", response_class=HTMLResponse)
async def create_program(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    form = await request.form()
    errors = {}

    name = form.get("name", "").strip()
    if not name:
        errors["name"] = "Name is required"

    duration_raw = form.get("duration_weeks", "").strip()
    duration_weeks = None
    if duration_raw:
        try:
            duration_weeks = int(duration_raw)
            if duration_weeks < 1:
                errors["duration_weeks"] = "Must be at least 1 week"
        except ValueError:
            errors["duration_weeks"] = "Must be a whole number"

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
        name=name,
        description=form.get("description") or None,
        duration_weeks=duration_weeks,
    )
    await db.commit()

    return RedirectResponse(url=f"/programs/{program.id}", status_code=303)
