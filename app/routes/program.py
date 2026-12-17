import hashlib
import json
import re
from typing import Literal
from urllib.parse import urlencode

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.program import WEEKDAYS
from app.db.models import (
    CommunityProgram,
    CommunityReport,
    OfficialProgram,
    Program,
    User,
)
from app.db.models.saved_program import SavedProgram
from app.dependencies import get_db, require_current_user
from app.frontend import render
from app.repositories.program_repo import ProgramRepository
from app.repositories.saved_program_repo import SavedProgramRepository
from app.schemas.program import parse_program_form
from app.services.cardio_results import cardio_measurement_rows
from app.services.community_publication import community_listing, snapshot_program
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
from app.services.program_following import apply_prescription, follow_program
from app.services.restart_review import restart_review
from app.services.user_writes import lock_user_writes
from app.services.timezones import local_today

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
    programs.sort(key=lambda program: program.run_paused)
    return render(
        request,
        "programs/list.html",
        {
            "programs": programs,
            "archived": archived,
            "outcomes": await ProgramRepository(db).latest_outcomes(current_user.id)
            if archived
            else {},
        },
        current_user=current_user,
        active_page="programs",
    )


@router.get("/mine", response_class=HTMLResponse)
async def created_programs(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    programs = await ProgramRepository(db).get_created_programs(current_user.id)
    programs.sort(key=lambda program: program.run_paused)
    publications = await db.execute(
        select(CommunityProgram.source_program_id, CommunityProgram.withdrawn).where(
            CommunityProgram.author_id == current_user.id,
            CommunityProgram.source_program_id.in_(
                [program.id for program in programs]
            ),
        )
    )
    return render(
        request,
        "programs/list.html",
        {
            "programs": programs,
            "created": True,
            "publications": dict(publications.all()),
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
    raw_listings = await SavedProgramRepository(db).listings(current_user.id)
    saved_listings = [
        CatalogListing.from_official(program)
        for program in raw_listings
        if isinstance(program, OfficialProgram)
    ]
    community = [
        community_listing(program)
        for program in raw_listings
        if isinstance(program, CommunityProgram) and not program.withdrawn
    ]
    unavailable = [
        program
        for program in raw_listings
        if isinstance(program, CommunityProgram) and program.withdrawn
    ]
    saved_listings.extend(community)
    return render(
        request,
        "programs/saved.html",
        {
            "listings": saved_listings,
            "unavailable": unavailable,
            "query_suffix": "?from_saved=true",
            "sources": {"official": "Official", "community": "Community"},
        },
        current_user=current_user,
        active_page="programs",
    )


@router.get("/discover", response_class=HTMLResponse)
async def discover_programs(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    official = await db.scalars(select(OfficialProgram).order_by(OfficialProgram.name))
    community = await db.scalars(
        select(CommunityProgram)
        .where(CommunityProgram.withdrawn.is_(False))
        .order_by(CommunityProgram.name)
    )
    catalog = [CatalogListing.from_official(program) for program in official]
    catalog.extend(community_listing(program) for program in community)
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
            "query_suffix": catalog_query_suffix(request),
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
    from_saved: bool = False,
    from_published: bool = False,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    listing = await require_catalog_listing(db, listing_id)
    if isinstance(listing, CommunityProgram):
        if listing.withdrawn:
            raise HTTPException(status_code=404, detail="Program not found")
        repo = ProgramRepository(db)
        followed = await repo.get_followed_community_copy(current_user.id, listing_id)
        comparison = None
        followed_program = await db.get(Program, followed) if followed else None
        if followed_program and followed_program.source_revision != listing.revision:
            old = next(
                (
                    row
                    for row in listing.revisions
                    if row.get("revision") == followed_program.source_revision
                ),
                None,
            )
            old = old or {
                "revision": followed_program.source_revision,
                "snapshot": {},
                "name": "",
                "description": "",
                "goals": [],
                "experience": "",
                "weekly_frequency": [],
                "duration_weeks": None,
            }
            comparison = {
                "from_revision": followed_program.source_revision,
                "to_revision": listing.revision,
                "fields": [
                    (label, old.get(key), getattr(listing, key))
                    for key, label in (
                        ("name", "Name"),
                        ("description", "Description"),
                        ("goals", "Goals"),
                        ("experience", "Experience"),
                        ("weekly_frequency", "Sessions per week"),
                        ("duration_weeks", "Duration"),
                    )
                    if old.get(key) != getattr(listing, key)
                ],
                "old_workouts": old.get("snapshot", {}).get("workouts", []),
                "new_workouts": listing.snapshot.get("workouts", []),
            }
        return render(
            request,
            "programs/community_preview.html",
            {
                "listing": listing,
                "snapshot": listing.snapshot,
                "followed_copy": followed,
                "comparison": comparison,
                "from_saved": from_saved,
                "from_published": from_published
                and listing.author_id == current_user.id,
                "query_suffix": catalog_query_suffix(request),
                "saved": await SavedProgramRepository(db).contains(
                    current_user.id, listing_id
                ),
                "reported": request.query_params.get("reported") == "true",
            },
            current_user=current_user,
            active_page="programs",
        )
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
            "from_saved": from_saved,
            "saved": await SavedProgramRepository(db).contains(
                current_user.id, listing_id
            ),
            "cardio_measurement_rows": cardio_measurement_rows,
            "query_suffix": catalog_query_suffix(request),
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
    await require_catalog_listing(db, listing_id)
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
    if not await db.get(OfficialProgram, listing_id) and not await db.get(
        CommunityProgram, listing_id
    ):
        raise HTTPException(status_code=404, detail="Program not found")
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


def catalog_query_suffix(request: Request) -> str:
    query = urlencode(
        [
            (key, value)
            for key, value in request.query_params.multi_items()
            if key != "archived"
        ]
    )
    return f"?{query}" if query else ""


def saved_program_redirect(request: Request, listing_id: str) -> RedirectResponse:
    preview_path = request.url_for(
        "preview_official_program", listing_id=listing_id
    ).path
    return RedirectResponse(
        preview_path + catalog_query_suffix(request),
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


@router.post("/discover/{listing_id}/report", response_class=HTMLResponse)
async def report_community_program(
    request: Request,
    listing_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    form = await request.form()
    try:
        revision = int(str(form.get("revision", "")))
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid publication revision")
    reason = str(form.get("reason", "")).strip()
    if not reason:
        raise HTTPException(status_code=400, detail="A reason is required")
    listing = await db.get(CommunityProgram, listing_id)
    if not listing or listing.withdrawn or listing.revision != revision:
        href = (
            f"/programs/discover/{listing_id}"
            if listing and not listing.withdrawn
            else "/programs/discover"
        )
        return HTMLResponse(
            f'<main><h1>Publication unavailable</h1><p>This publication changed or was withdrawn. Return to Discover to choose an available Program.</p><a href="{href}">Return to Discover</a></main>',
            status_code=409,
        )
    if listing.author_id == current_user.id:
        raise HTTPException(
            status_code=403, detail="Authors cannot report their own listing"
        )
    existing = await db.scalar(
        select(CommunityReport).where(
            CommunityReport.reporter_id == current_user.id,
            CommunityReport.listing_id == listing_id,
            CommunityReport.revision == revision,
        )
    )
    if not existing:
        db.add(
            CommunityReport(
                reporter_id=current_user.id,
                listing_id=listing_id,
                revision=revision,
                reason=reason,
                snapshot={
                    "name": listing.name,
                    "description": listing.description,
                    "display_name": listing.display_name,
                    "goals": listing.goals,
                    "experience": listing.experience,
                    "weekly_frequency": listing.weekly_frequency,
                    "duration_weeks": listing.duration_weeks,
                    "source_author": listing.source_author
                    or ("Chan Flex" if listing.source_catalog_listing_id else None),
                    "source_name": (listing.snapshot or {}).get("source_name"),
                    "source_catalog_listing_id": listing.source_catalog_listing_id,
                    "snapshot": listing.snapshot,
                },
            )
        )
        try:
            await db.commit()
        except IntegrityError:
            await db.rollback()  # A concurrent retry already created this report.
    return RedirectResponse(
        f"/programs/discover/{listing_id}?reported=true", status_code=303
    )


@router.get("/published", response_class=HTMLResponse)
async def published_programs(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    listings = list(
        await db.scalars(
            select(CommunityProgram)
            .where(CommunityProgram.author_id == current_user.id)
            .order_by(CommunityProgram.name)
        )
    )
    # Derive current totals from canonical bookmarks and followed copies so that
    # retries and lifecycle changes cannot drift a stored counter.
    for listing in listings:
        listing.saves_count = (
            await db.scalar(
                select(func.count(func.distinct(SavedProgram.user_id))).where(
                    SavedProgram.listing_id == listing.id
                )
            )
            or 0
        )
        listing.followers_count = (
            await db.scalar(
                select(func.count(func.distinct(Program.user_id))).where(
                    Program.source_community_id == listing.id,
                    Program.is_archived.is_(False),
                )
            )
            or 0
        )
    return render(
        request,
        "programs/published.html",
        {"listings": listings},
        current_user=current_user,
        active_page="programs",
    )


@router.post("/published/{listing_id}/withdraw")
async def withdraw_publication(
    listing_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    listing = await db.get(CommunityProgram, listing_id)
    if listing is None or listing.author_id != current_user.id:
        raise HTTPException(status_code=404, detail="Program not found")
    listing.withdrawn = True
    await db.commit()
    return RedirectResponse("/programs/published", status_code=303)


@router.get("/{program_id}/publish", response_class=HTMLResponse)
async def publish_preview(
    request: Request,
    program_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    program = await ProgramRepository(db).get_for_publication(
        program_id, current_user.id
    )
    if not program or program.is_archived:
        raise HTTPException(status_code=404, detail="Program not found")
    snapshot = snapshot_program(program)
    publication = await db.scalar(
        select(CommunityProgram).where(
            CommunityProgram.author_id == current_user.id,
            CommunityProgram.source_program_id == program_id,
        )
    )
    preview_digest = hashlib.sha256(
        json.dumps(snapshot, sort_keys=True).encode()
    ).hexdigest()
    return render(
        request,
        "programs/publish.html",
        {
            "program": program,
            "snapshot": snapshot,
            "publication": publication,
            "preview_digest": preview_digest,
            "goals": GOALS,
            "experience": EXPERIENCE,
            "errors": {},
            "form": {},
        },
        current_user=current_user,
        active_page="programs",
    )


@router.post("/{program_id}/publish", response_class=HTMLResponse)
async def publish_program(
    request: Request,
    program_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    form = await request.form()
    program = await ProgramRepository(db).get_for_publication(
        program_id, current_user.id
    )
    if not program or program.is_archived:
        raise HTTPException(status_code=404, detail="Program not found")
    snapshot = snapshot_program(program)
    source_id = program.source_listing_id or program.source_community_id
    source_author = None
    if program.source_listing_id:
        source_author = "Chan Flex"
    elif program.source_community_id:
        source_publication = await db.get(CommunityProgram, program.source_community_id)
        source_author = source_publication.display_name if source_publication else None
        if source_publication:
            snapshot["source_name"] = source_publication.name
    if program.source_listing_id:
        source_official = await db.get(OfficialProgram, program.source_listing_id)
        if source_official:
            snapshot["source_name"] = source_official.name
    digest = hashlib.sha256(json.dumps(snapshot, sort_keys=True).encode()).hexdigest()
    if form.get("preview_digest") != digest:
        raise HTTPException(
            status_code=409,
            detail="Program changed. Review a fresh preview before publishing.",
        )
    goals = [goal for goal in form.getlist("goal") if goal in GOALS]
    experience = str(form.get("experience", ""))
    display_name = str(form.get("display_name", "")).strip()
    frequency_raw = str(form.get("weekly_frequency", ""))
    errors = {}
    if not display_name:
        errors["display_name"] = "Choose a public author name"
    if not goals:
        errors["goal"] = "Choose at least one training goal"
    if experience not in EXPERIENCE:
        errors["experience"] = "Choose an experience level"
    try:
        frequency = int(frequency_raw)
        if not 1 <= frequency <= 7:
            raise ValueError
    except ValueError:
        frequency = 0
        errors["weekly_frequency"] = "Choose 1 to 7 sessions per week"
    publication = await db.scalar(
        select(CommunityProgram).where(
            CommunityProgram.author_id == current_user.id,
            CommunityProgram.source_program_id == program_id,
        )
    )
    if errors:
        return render(
            request,
            "programs/publish.html",
            {
                "program": program,
                "snapshot": snapshot,
                "preview_digest": digest,
                "publication": publication,
                "goals": GOALS,
                "experience": EXPERIENCE,
                "errors": errors,
                "form": form,
            },
            current_user=current_user,
            active_page="programs",
            status_code=422,
        )
    if publication:
        publication.revisions = [
            *(publication.revisions or []),
            {
                "revision": publication.revision,
                "snapshot": publication.snapshot,
                "name": publication.name,
                "description": publication.description,
                "goals": publication.goals,
                "experience": publication.experience,
                "weekly_frequency": publication.weekly_frequency,
                "duration_weeks": publication.duration_weeks,
            },
        ]
        publication.revision += 1
        publication.snapshot = snapshot
        publication.name = program.name
        publication.description = program.description or ""
        publication.goals = goals
        publication.experience = experience
        publication.weekly_frequency = [frequency, frequency]
        publication.duration_weeks = program.duration_weeks
        publication.display_name = display_name
        publication.source_catalog_listing_id = source_id
        publication.source_author = source_author
        publication.withdrawn = False
    else:
        publication = CommunityProgram(
            author_id=current_user.id,
            display_name=display_name,
            source_program_id=program_id,
            name=program.name,
            description=program.description or "",
            goals=goals,
            experience=experience,
            weekly_frequency=[frequency, frequency],
            duration_weeks=program.duration_weeks,
            snapshot=snapshot,
            revisions=[],
            source_catalog_listing_id=source_id,
            source_author=source_author,
        )
        db.add(publication)
    await db.commit()
    return RedirectResponse("/programs/published", status_code=303)


async def require_catalog_listing(db: AsyncSession, listing_id: str):
    official = await db.get(OfficialProgram, listing_id)
    if official:
        return official
    community = await db.get(CommunityProgram, listing_id)
    if community and not community.withdrawn:
        return community
    raise (HTTPException(status_code=404, detail="Program not found"))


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
            "outcome": await repo.last_ended_run(program.id)
            if program.is_archived
            else None,
            "run": program.current_run,
            "weekdays": WEEKDAYS,
        },
        current_user=current_user,
        active_page="programs",
    )


@router.post("/{program_id}/run/{action}")
async def change_run_pause(
    program_id: str,
    action: Literal["pause", "resume"],
    return_to: str = "/programs",
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    try:
        await PlanMutations(db).set_run_paused(
            current_user.id,
            program_id,
            paused=action == "pause",
            today=local_today(current_user.timezone),
        )
    except PlanNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except (PlanUnavailable, PlanHasActiveSession) as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    if return_to not in {"/", "/programs", "/programs/mine"} and not re.fullmatch(
        rf"/programs/{re.escape(program_id)}(/workouts/[A-Za-z0-9_-]+)?", return_to
    ):
        return_to = "/programs"
    return RedirectResponse(url=return_to, status_code=303)


@router.post("/{program_id}/following/{action}")
async def change_program_following(
    program_id: str,
    action: Literal["start", "stop"],
    expected_run: str | None = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    try:
        await PlanMutations(db).set_following(
            current_user.id,
            program_id,
            following=action == "start",
            expected_run=expected_run,
        )
    except PlanNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except (PlanUnavailable, PlanHasActiveSession) as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return RedirectResponse(url=f"/programs/{program_id}", status_code=303)


@router.post("/{program_id}/complete/{run_id}")
async def complete_program(
    program_id: str,
    run_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    try:
        await PlanMutations(db).complete_run(current_user.id, program_id, run_id)
    except PlanNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except (PlanUnavailable, PlanHasActiveSession) as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return RedirectResponse(url=f"/programs/{program_id}", status_code=303)


@router.post("/{program_id}/delete", include_in_schema=False)
@router.post("/{program_id}/archive", response_class=HTMLResponse)
async def archive_program(
    program_id: str,
    expected_run: str | None = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    try:
        await PlanMutations(db).set_archived(
            current_user.id, program_id, archived=True, expected_run=expected_run
        )
    except PlanNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except (PlanUnavailable, PlanHasActiveSession) as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return RedirectResponse(url="/programs", status_code=303)


@router.post("/{program_id}/restore", response_class=HTMLResponse)
async def restore_program(
    request: Request,
    program_id: str,
    ended_run: str | None = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    try:
        await lock_user_writes(db, current_user.id)
        repo = ProgramRepository(db)
        program = await repo.get_for_publication(program_id, current_user.id)
        if program and program.is_archived and program.source_community_id:
            last = await repo.last_ended_run(program_id)
            if ended_run and (not last or last.id != ended_run):
                raise PlanUnavailable("The archived Run has changed.")
            ended_run = last.id if last else None
            form = await request.form()
            choice = form.get("choice")
            review = await restart_review(db, program, ended_run)
            if choice == "adopt" and review and review["review"] == form.get("review"):
                listing = review["listing"]
                program.schedule = {}
                for workout in program.workouts:
                    workout.is_archived = True
                await apply_prescription(db, program, listing.snapshot, community=True)
                program.source_revision = listing.revision
            elif choice != "keep" and (review or choice == "adopt"):
                return render(
                    request,
                    "programs/restart.html",
                    {
                        "program": program,
                        "ended_run": ended_run,
                        "update": review,
                        "stale": choice == "adopt",
                    },
                    current_user=current_user,
                    active_page="programs",
                    status_code=409 if choice == "adopt" else 200,
                )
        await PlanMutations(db).set_archived(
            current_user.id, program_id, archived=False, ended_run=ended_run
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


@router.post("/{program_id}/schedule")
async def save_schedule(
    request: Request,
    program_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    await lock_user_writes(db, current_user.id)
    program = await ProgramRepository(db).get_by_id(program_id, current_user.id)
    if not program or program.is_archived:
        raise HTTPException(status_code=404, detail="Program not found")

    form = await request.form()
    available = {workout.id for workout in program.available_workouts}
    schedule = {}
    for day, workout_id in form.multi_items():
        if day not in WEEKDAYS or (workout_id and workout_id not in available):
            raise HTTPException(status_code=422, detail="Invalid weekday or Workout")
        if workout_id:
            schedule[day] = workout_id
    program.schedule = schedule
    await db.commit()
    return RedirectResponse(f"/programs/{program_id}", status_code=303)


@router.post("/{program_id}/rest")
async def save_rest_days(
    request: Request,
    program_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    program = await ProgramRepository(db).get_by_id(program_id, current_user.id)
    if not program or program.is_archived:
        raise HTTPException(status_code=404, detail="Program not found")

    value = (await request.form()).get("rest_days")
    if value != "" and not (
        isinstance(value, str) and value.isdecimal() and len(value) <= 6
    ):
        raise HTTPException(status_code=422, detail="Enter 0 to 999999 whole rest days")
    program.rest_days = int(value) if value else None
    await db.commit()
    return RedirectResponse(f"/programs/{program_id}", status_code=303)
