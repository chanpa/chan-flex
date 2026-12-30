import re
from datetime import timedelta
from urllib.parse import urlencode
from uuid import uuid4

from fastapi import APIRouter, Depends, Form, HTTPException, Query, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.datastructures import FormData

from app.db.models import User
from app.db.models.program import WEEKDAYS
from app.dependencies import get_db, require_current_user
from app.frontend import render
from app.repositories.program_repo import ProgramRepository
from app.repositories.saved_program_repo import SavedProgramRepository
from app.repositories.session_repo import SessionRepository
from app.repositories.workout_repo import WorkoutRepository
from app.routes.archives import archive_redirect
from app.routes.library import library_search_suffix, matches_search
from app.schemas.program import parse_program_form
from app.services import visits
from app.services.catalog_covers import template_snapshot
from app.services.community_publication import (
    CommunityPublications,
    PrivateExercises,
    PublicationDetails,
    PublicationPreview,
)
from app.services.community_reports import has_report, submit_report
from app.services.community_revisions import publication_changes
from app.services.dashboard import (
    DashboardService,
    completed_workouts,
    followed_program,
)
from app.services.equipment import SETUP_INVENTORIES, SETUP_LABELS
from app.services.personal_programs import retired_choice
from app.services.plan_mutations import InvalidProgramSetting, PlanMutations
from app.services.plan_writes import PlanHasActiveSession, PlanNotFound, PlanUnavailable
from app.services.program_catalog import (
    EXPERIENCE,
    GOALS,
    CatalogFilters,
    CatalogListing,
    ProgramCatalog,
)
from app.services.program_drafts import (
    edit_program,
    edit_revision,
    editor_fields,
    library_template,
)
from app.services.program_drafts import (
    save_program as save_draft,
)
from app.services.program_following import follow_program
from app.services.program_lifecycle import (
    FollowingAction,
    PauseAction,
    ProgramLifecycle,
)
from app.services.program_restart import ProgramRestart
from app.services.progress import ProgressService
from app.services.reminders import suggestions
from app.services.timezones import DEFAULT_TIMEZONE, local_datetime, local_today
from app.services.workout_copies import revision as workout_revision
from app.services.program_equipment import setup_previews
from app.services.workout_publication import WorkoutPublications

router = APIRouter(prefix="/programs", tags=["programs"])
catalog_router = APIRouter(tags=["discover"])


@router.get("/archived", response_class=HTMLResponse)
@router.get("", response_class=HTMLResponse)
async def list_programs(
    request: Request,
    archived: bool = Query(False, include_in_schema=False),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    if archived:
        return archive_redirect(request, "/programs/archived")
    archived = request.url.path.endswith("/archived")
    if not archived:
        choices = await DashboardService(db).training_page(
            current_user.id, current_user.timezone
        )
        choices["visit"] = await visits.read(db, current_user.id)
        return render(
            request,
            "programs/current.html",
            choices,
            current_user=current_user,
            active_page="library",
        )
    programs = await ProgramRepository(db).get_all_for_user(
        current_user.id, archived=archived
    )
    programs.sort(key=lambda program: program.run_paused)
    return render(
        request,
        "programs/list.html",
        {
            "programs": [
                item
                for item in programs
                if matches_search(request, item.name, item.description)
            ],
            "archived": archived,
            "outcomes": await ProgramRepository(db).latest_outcomes(current_user.id),
        },
        current_user=current_user,
        active_page="library",
    )


@router.get("/mine", response_class=HTMLResponse)
async def library_programs(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    programs = await ProgramRepository(db).library(current_user.id)
    programs.sort(key=lambda program: program.run_paused)
    publications = await ProgramCatalog(db).publication_statuses(
        current_user.id, [program.id for program in programs]
    )
    return render(
        request,
        "programs/list.html",
        {
            "programs": [
                item
                for item in programs
                if matches_search(request, item.name, item.description)
            ],
            "publications": publications,
        },
        current_user=current_user,
        active_page="library",
    )


async def draft_context(db, user_id):
    return {
        "draft_id": str(uuid4()),
        "personal_templates": await ProgramRepository(db).library(
            user_id, created_only=True
        ),
        "templates": await ProgramCatalog(db).discover(),
        "library": await WorkoutRepository(db).library(
            user_id, with_prescriptions=True
        ),
        "revision": workout_revision,
        "discover": await WorkoutPublications(db, user_id).available(),
        "weekdays": WEEKDAYS,
        "setup_labels": SETUP_LABELS,
    }


@router.get("/new", response_class=HTMLResponse)
async def new_program_form(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    return render(
        request,
        "programs/new.html",
        await draft_context(db, current_user.id),
        current_user=current_user,
        active_page="library",
    )


@router.get("/templates/{listing_id}", response_class=HTMLResponse)
async def preview_program_template(
    request: Request,
    listing_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    if listing_id.startswith("library-"):
        try:
            _, snapshot, revision = await library_template(
                db, current_user.id, listing_id
            )
        except ValueError as exc:
            raise HTTPException(404, str(exc)) from exc
        listing = None
    else:
        listing = await require_catalog_listing(db, listing_id)
        snapshot, revision = template_snapshot(listing), listing.revision
    return render(
        request,
        "programs/_template.html",
        {
            "listing": listing,
            "snapshot": snapshot,
            "revision": revision,
            "personal": listing is None,
            "goals": GOALS,
            "experience": EXPERIENCE,
        },
        current_user=current_user,
    )


@router.get("/saved", response_class=HTMLResponse)
async def saved_programs(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    saved_listings, unavailable = await ProgramCatalog(db).saved(current_user.id)
    return render(
        request,
        "programs/saved.html",
        {
            "listings": [
                item
                for item in saved_listings
                if matches_search(request, item.name, item.author, item.description)
            ],
            "unavailable": [
                item
                for item in unavailable
                if matches_search(request, item.name, item.display_name)
            ],
            "query_suffix": "?from_saved=true",
            "sources": {"official": "Official", "community": "Community"},
        },
        current_user=current_user,
        active_page="library",
    )


@catalog_router.get("", response_class=HTMLResponse)
async def discover_programs(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    catalog = await ProgramCatalog(db).discover()
    filters = CatalogFilters.from_query(request.query_params)
    listings = [item for item in catalog if filters.matches(item)]
    if request.query_params.get("count_only") == "true":
        return JSONResponse({"count": len(listings)})
    sources = {"official": "Official", "community": "Community"}
    durations = sorted(
        {item.duration_weeks for item in catalog if item.duration_weeks is not None}
    )
    filter_choices = (
        ("source", "Source", sources.items()),
        ("setup", "Equipment setup", SETUP_LABELS.items()),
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
            "saved_ids": set(
                await SavedProgramRepository(db).listing_ids(current_user.id)
            ),
            "listings": listings,
            "query_suffix": catalog_query_suffix(request),
            "filters": filters,
            "filter_choices": filter_choices,
            "setup_inventories": SETUP_INVENTORIES,
            "goals": GOALS,
            "equipment_options": sorted(
                {equipment for item in catalog for equipment in item.equipment}
            ),
            "sources": sources,
        },
        current_user=current_user,
        active_page="discover",
    )


@catalog_router.get("/{listing_id}", response_class=HTMLResponse)
async def preview_catalog_program(
    request: Request,
    listing_id: str,
    from_saved: bool = False,
    from_published: bool = False,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    listing = await require_catalog_listing(db, listing_id)
    actions = await ProgramCatalog(db).preview_actions(current_user.id, listing)
    preview = {
        "setup": request.query_params.get("setup"),
        "setup_labels": SETUP_LABELS,
        "setup_inventories": SETUP_INVENTORIES,
        "listing": listing,
        "snapshot": listing.snapshot,
        "goals": GOALS,
        "experience": EXPERIENCE,
        "actions": actions,
        "from_saved": from_saved,
        "saved": await SavedProgramRepository(db).contains(current_user.id, listing_id),
        "query_suffix": catalog_query_suffix(request),
    }
    followed_program = actions.followed_copy
    if followed_program and followed_program.source_revision != listing.revision:
        preview["comparison"] = publication_changes(
            listing, followed_program.source_revision
        )
    if listing.community:
        preview.update(
            retired=await retired_choice(db, listing.snapshot),
            from_published=from_published and actions.is_author,
            reported=request.query_params.get("reported") == "true"
            and await has_report(db, current_user.id, listing_id, listing.revision),
        )
    return render(
        request,
        "programs/preview.html",
        preview,
        current_user=current_user,
        active_page="library"
        if from_saved or (from_published and actions.is_author)
        else "discover",
    )


@catalog_router.post("/{listing_id}/save")
async def save_program(
    request: Request,
    listing_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    await require_catalog_listing(db, listing_id)
    await SavedProgramRepository(db).save(current_user.id, listing_id)
    await db.commit()
    return catalog_preview_redirect(request, listing_id)


@catalog_router.post("/{listing_id}/unsave")
async def unsave_program(
    request: Request,
    listing_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    public = await ProgramCatalog(db).bookmark_target_is_public(listing_id)
    if public is None:
        raise HTTPException(status_code=404, detail="Program not found")
    await SavedProgramRepository(db).unsave(current_user.id, listing_id)
    await db.commit()
    if not public or request.query_params.get("return_to") == "saved":
        return RedirectResponse("/programs/saved" + library_search_suffix(request), 303)
    return catalog_preview_redirect(request, listing_id)


async def require_catalog_listing(db: AsyncSession, listing_id: str) -> CatalogListing:
    try:
        return await ProgramCatalog(db).public_listing(listing_id)
    except PlanNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


def catalog_query_suffix(request: Request) -> str:
    query = urlencode(
        [
            (key, value)
            for key, value in request.query_params.multi_items()
            if key not in {"archived", "reported"}
        ]
    )
    return f"?{query}" if query else ""


def catalog_preview_redirect(
    request: Request, listing_id: str, *, reported: bool = False
) -> RedirectResponse:
    preview_path = request.url_for(
        "preview_catalog_program", listing_id=listing_id
    ).path
    suffix = catalog_query_suffix(request)
    if reported:
        suffix += "&reported=true" if suffix else "?reported=true"
    return RedirectResponse(preview_path + suffix, status_code=303)


def private_setup(setup: str = Form("")) -> str | None:
    if setup and setup not in SETUP_LABELS:
        raise HTTPException(status_code=422, detail="Invalid equipment setup")
    return setup or None


@router.post("/{program_id}/setup")
async def change_setup(
    program_id: str,
    setup: str | None = Depends(private_setup),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    try:
        await PlanMutations(db).set_setup(current_user.id, program_id, setup)
    except PlanNotFound as exc:
        await db.rollback()
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return RedirectResponse(url=f"/programs/{program_id}", status_code=303)


@catalog_router.post("/{listing_id}/follow")
async def follow_official_program(
    request: Request,
    listing_id: str,
    setup: str | None = Depends(private_setup),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    try:
        program_id = await follow_program(
            db, current_user.id, listing_id, setup, await request.form()
        )
    except ValueError as exc:
        await db.rollback()
        raise HTTPException(status_code=422, detail="Invalid routine schedule") from exc
    except PlanNotFound as exc:
        await db.rollback()
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PlanUnavailable as exc:
        await db.rollback()
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return RedirectResponse(url=f"/programs/{program_id}", status_code=303)


@catalog_router.post("/{listing_id}/report", response_class=HTMLResponse)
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
    listing = await ProgramCatalog(db).public_community(listing_id)
    if not listing or listing.revision != revision:
        href = f"/discover/programs/{listing_id}" if listing else "/discover/programs"
        return render(
            request,
            "error.html",
            {
                "title": "Publication unavailable",
                "message": "This publication changed or was withdrawn. Return to Discover to choose an available Program.",
                "status_code": 409,
                "recovery_href": href,
                "recovery_label": "Return to Discover",
            },
            current_user=current_user,
            active_page="discover",
            status_code=409,
        )
    if listing.is_author(current_user.id):
        raise HTTPException(
            status_code=403, detail="Authors cannot report their own listing"
        )
    if not await submit_report(db, current_user.id, listing, reason):
        raise HTTPException(
            status_code=503, detail="We couldn't save your report. Please try again."
        )
    return catalog_preview_redirect(request, listing_id, reported=True)


@router.get("/published", response_class=HTMLResponse)
async def published_programs(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    listings = await ProgramCatalog(db).by_author(current_user.id)
    return render(
        request,
        "programs/published.html",
        {
            "listings": [
                item
                for item in listings
                if matches_search(
                    request, item.name, item.display_name, item.description
                )
            ]
        },
        current_user=current_user,
        active_page="library",
    )


def publication_conflict(
    request: Request,
    current_user: User,
    error: PlanUnavailable,
    recovery_href: str,
    recovery_label: str,
):
    return render(
        request,
        "error.html",
        {
            "status_code": 409,
            "title": "Review required",
            "message": str(error),
            "recovery_href": recovery_href,
            "recovery_label": recovery_label,
        },
        current_user=current_user,
        active_page="library",
        status_code=409,
    )


@router.post("/published/{listing_id}/withdraw")
async def withdraw_publication(
    request: Request,
    listing_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    form = await request.form()
    try:
        await CommunityPublications(db, current_user.id).withdraw(
            listing_id, str(form.get("revision", ""))
        )
    except PlanNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PlanUnavailable as exc:
        return publication_conflict(
            request,
            current_user,
            exc,
            "/programs/published",
            "Review Published programs",
        )
    return RedirectResponse("/programs/published", status_code=303)


@router.post("/{program_id}/publish/preview", response_class=HTMLResponse)
@router.get("/{program_id}/publish", response_class=HTMLResponse)
async def publish_preview(
    request: Request,
    program_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    try:
        form = await request.form()
        preview = await CommunityPublications(db, current_user.id).preview(
            program_id,
            tuple(form.getlist("publish_exercise")),
            str(form.get("display_name", "")).strip(),
        )
    except PlanNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PlanUnavailable as exc:
        return preview_conflict(request, current_user, program_id, exc)
    return render_publication_preview(request, current_user, preview)


def preview_conflict(request, current_user, program_id, error):
    if isinstance(error, PrivateExercises):
        return render(
            request,
            "programs/private_exercises.html",
            {"program_id": program_id, "error": error},
            current_user=current_user,
            active_page="library",
            status_code=409,
        )
    return publication_conflict(
        request,
        current_user,
        error,
        f"/programs/{program_id}/publish",
        "Review a fresh preview",
    )


def render_publication_preview(
    request: Request,
    current_user: User,
    preview: PublicationPreview,
    *,
    form: FormData | None = None,
    errors: dict[str, str] | None = None,
):
    return render(
        request,
        "programs/publish.html",
        {
            "preview": preview,
            "publication": preview.listing,
            "review_title": (
                "Review before republishing"
                if preview.listing and preview.listing.withdrawn
                else "Preview Program update"
                if preview.listing
                else "Preview publication"
            ),
            "goals": GOALS,
            "experience": EXPERIENCE,
            "errors": errors or {},
            "form": form,
        },
        current_user=current_user,
        active_page="library",
        status_code=422 if errors else 200,
    )


@router.post("/{program_id}/publish", response_class=HTMLResponse)
async def publish_program(
    request: Request,
    program_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    form = await request.form()
    details = PublicationDetails(
        display_name=str(form.get("display_name", "")),
        goals=[str(goal) for goal in form.getlist("goal")],
        experience=str(form.get("experience", "")),
        frequency=str(form.get("weekly_frequency", "")),
        approved=tuple(form.getlist("publish_exercise")),
    )
    try:
        correction = await CommunityPublications(db, current_user.id).confirm(
            program_id, str(form.get("preview_digest", "")), details
        )
    except PlanNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PlanUnavailable as exc:
        return preview_conflict(request, current_user, program_id, exc)
    if correction is None:
        return RedirectResponse("/programs/published", status_code=303)
    return render_publication_preview(
        request, current_user, correction.preview, form=form, errors=correction.errors
    )


@router.get("/{program_id}/workouts/archived", response_class=HTMLResponse)
@router.get("/{program_id}", response_class=HTMLResponse)
async def get_program(
    request: Request,
    program_id: str,
    archived_workouts: bool = Query(False, include_in_schema=False),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    repo = ProgramRepository(db)
    program = await repo.get_for_publication(program_id, current_user.id)
    if not program:
        raise HTTPException(status_code=404, detail="Program not found")

    if archived_workouts:
        return archive_redirect(
            request, f"/programs/{program.id}/workouts/archived", "archived_workouts"
        )
    archived_workouts = request.url.path.endswith("/workouts/archived")
    if archived_workouts:
        workouts = [workout for workout in program.workouts if workout.is_archived]
    elif program.is_archived:
        workouts = program.workouts
    else:
        workouts = program.available_workouts

    runs = await repo.run_history(program)
    latest = next((run for run, _ in reversed(runs) if run.ended_at), None)
    today = local_today(current_user.timezone)
    monday = today - timedelta(days=today.weekday())
    last = (
        await SessionRepository(db).get_current_run_last_workouts(current_user.id)
    ).get(program.id)
    finished = local_datetime(last[1], current_user.timezone) if last else None
    rotation = followed_program(program, last, today, current_user.timezone)
    due, upcoming = await suggestions(
        db, current_user.id, current_user.timezone, [rotation], today
    )
    completed = {}
    if (
        not archived_workouts
        and rotation.status.training_open
        and program.schedule
        and program.current_run
    ):
        week = await ProgressService(db).training_week(
            current_user.id, today, current_user.timezone or DEFAULT_TIMEZONE
        )
        completed = completed_workouts(week)
    regular = {w.id: w.name for w in workouts if w.role == "regular"}
    available = program.available_workouts
    history = await SessionRepository(db).performed_options(
        current_user.id,
        [w.id for w in available if w.position_count < len(w.exercises)],
    )
    return render(
        request,
        "programs/detail.html",
        {
            "program": program,
            "workouts": workouts,
            "archived_workouts": archived_workouts,
            "today": today,
            "setup_previews": setup_previews(available, history),
            "last_regular": finished.date() if finished else None,
            "status": rotation.status,
            "next_workout_id": rotation.next_workout_id,
            "reminders": {workout.id: day for day, _, workout in due + upcoming},
            "completed": completed,
            "training_days": [
                (
                    day,
                    monday + timedelta(days=index),
                    regular.get((program.schedule or {}).get(day)),
                )
                for index, day in enumerate(WEEKDAYS)
            ],
            "setup_labels": SETUP_LABELS,
            "setup": program.equipment_setup,
            "runs": runs,
            "outcome": latest if program.is_archived else None,
            "run": program.current_run,
            "weekdays": WEEKDAYS,
        },
        current_user=current_user,
        active_page="library",
    )


@router.post("/{program_id}/run/{action}")
async def change_run_pause(
    program_id: str,
    action: PauseAction,
    return_to: str = "/programs",
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    try:
        await ProgramLifecycle(db).change_run_pause(
            current_user.id,
            program_id,
            action=action,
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
    action: FollowingAction,
    expected_run: str | None = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    try:
        await ProgramLifecycle(db).change_following(
            current_user.id,
            program_id,
            action=action,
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
        await ProgramLifecycle(db).complete_run(current_user.id, program_id, run_id)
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
        await ProgramLifecycle(db).archive_program(
            current_user.id, program_id, expected_run=expected_run
        )
    except PlanNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except (PlanUnavailable, PlanHasActiveSession) as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return RedirectResponse(url="/programs", status_code=303)


@router.post("/{program_id}/progression")
async def save_progression(
    program_id: str,
    progression: str = Form(""),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    try:
        await PlanMutations(db).set_progression(
            current_user.id, program_id, progression
        )
    except PlanNotFound as exc:
        raise HTTPException(404, str(exc)) from exc
    except PlanHasActiveSession as exc:
        raise HTTPException(409, str(exc)) from exc
    return RedirectResponse(f"/programs/{program_id}", 303)


@router.post("/{program_id}/restore", response_class=HTMLResponse)
async def restore_program(
    request: Request,
    program_id: str,
    ended_run: str | None = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    form = await request.form()
    restart = ProgramRestart(
        program_id=program_id,
        ended_run=ended_run,
        listing_id=str(form["listing_id"]) if "listing_id" in form else None,
        choice=str(form.get("choice", "")),
        defaults=frozenset(map(str, form.getlist("defaults"))),
        token=str(form.get("review", "")),
    )
    try:
        review = await restart.apply(db, current_user.id)
    except PlanNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PlanUnavailable as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    if review:
        return render(
            request,
            "programs/restart.html",
            {
                "program_id": program_id,
                "program_name": review.program_name,
                "ended_run": review.ended_run,
                "listing_id": restart.listing_id,
                "update": review.update,
                "stale": review.stale,
            },
            current_user=current_user,
            active_page="library",
            status_code=409 if review.stale else 200,
        )
    return RedirectResponse(url=f"/programs/{program_id}", status_code=303)


@router.post("", response_class=HTMLResponse)
async def create_program(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    form = await request.form()
    program_data, errors = parse_program_form(form)
    if not errors:
        try:
            identity = await save_draft(db, current_user.id, program_data, form)
            return RedirectResponse(url=f"/programs/{identity}", status_code=303)
        except ValueError as exc:
            errors["placements"] = str(exc)
    if "application/json" in request.headers.get("accept", ""):
        return JSONResponse({"detail": errors}, status_code=422)
    return render(
        request,
        "programs/new.html",
        {"errors": errors, "form": form, **await draft_context(db, current_user.id)},
        current_user=current_user,
        active_page="library",
        status_code=422,
    )


@router.get("/{program_id}/edit", response_class=HTMLResponse)
async def program_editor(
    request: Request,
    program_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    program = await ProgramRepository(db).get_for_publication(
        program_id, current_user.id
    )
    if not program or program.is_archived:
        raise HTTPException(404, "Program not found")
    return render(
        request,
        "programs/new.html",
        {
            **await draft_context(db, current_user.id),
            "editing": program.id,
            "form": editor_fields(program),
            "edit_revision": edit_revision(program),
        },
        current_user=current_user,
        active_page="library",
    )


@router.post("/{program_id}/edit")
async def update_program(
    request: Request,
    program_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    form = await request.form()
    if any(not isinstance(value, str) for value in form.values()):
        raise HTTPException(422, "Invalid draft")
    data, errors = parse_program_form(form)
    if not errors:
        try:
            await edit_program(db, current_user.id, program_id, data, form)
            return RedirectResponse(f"/programs/{program_id}", 303)
        except PlanNotFound as exc:
            raise HTTPException(404, str(exc)) from exc
        except PlanUnavailable as exc:
            return JSONResponse({"detail": {"placements": str(exc)}}, 409)
        except ValueError as exc:
            errors["placements"] = str(exc)
    return JSONResponse({"detail": errors}, 422)


@router.post("/{program_id}/schedule")
async def save_schedule(
    request: Request,
    program_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    form = await request.form()
    try:
        await PlanMutations(db).set_schedule(
            current_user.id, program_id, form.multi_items()
        )
    except PlanNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except InvalidProgramSetting as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return_to = request.query_params.get("return_to")
    if return_to in {"/", "/programs"}:
        return RedirectResponse(return_to, status_code=303)
    return RedirectResponse(f"/programs/{program_id}", status_code=303)


@router.post("/{program_id}/rest")
async def save_rest_days(
    request: Request,
    program_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    value = (await request.form()).get("rest_days")
    try:
        await PlanMutations(db).set_rest_days(current_user.id, program_id, value)
    except PlanNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except InvalidProgramSetting as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return RedirectResponse(f"/programs/{program_id}", status_code=303)
