from typing import Annotated
from urllib.parse import urlencode

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import JSONResponse, RedirectResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.program import SavedWorkout
from app.db.models import CommunityReport, User, Workout
from app.dependencies import get_db, require_current_user
from app.frontend import render
from app.routes.library import library_search_suffix, matches_search
from app.repositories.program_repo import ProgramRepository
from app.routes.sessions import _start
from app.routes.workout import _copy_errors
from app.services.community_publication import PrivateExercises
from app.services.community_reports import file_report, has_report
from app.services.equipment import SETUP_LABELS
from app.services.personal_programs import retired_choice
from app.services.published_workouts import published_workouts
from app.services.workout_publication import (
    WorkoutDetails,
    WorkoutPublications,
    fits_workout,
    matches_listing,
)
from app.services.workout_views import published_muscles

router = APIRouter(prefix="/workouts", tags=["workouts"])
catalog_router = APIRouter(tags=["discover"])
Account = Annotated[User, Depends(require_current_user)]
Database = Annotated[AsyncSession, Depends(get_db)]


def publication_suffix(request: Request) -> str:
    return (
        "?from_published=true" + library_search_suffix(request, "&")
        if request.query_params.get("from_published") == "true"
        else ""
    )


@router.get("/{workout_id}/publish")
async def details(
    request: Request, workout_id: str, current_user: Account, db: Database
):
    with _copy_errors():
        workout, listing = await WorkoutPublications(db, current_user.id).draft(
            workout_id
        )
    return render(
        request,
        "workouts/publish.html",
        {
            "workout": workout,
            "details": listing.snapshot if listing else {},
            "publication_suffix": publication_suffix(request),
        },
        current_user=current_user,
        active_page="library",
    )


@router.post("/{workout_id}/publish/preview")
@router.post("/{workout_id}/publish")
async def publish(
    request: Request, workout_id: str, current_user: Account, db: Database
):
    suffix = publication_suffix(request)
    form = await request.form()
    details = WorkoutDetails(
        display_name=str(form.get("display_name", "")),
        usage=str(form.get("usage", "")),
        frequency=str(form.get("frequency", "")),
        approved=tuple(map(str, form.getlist("publish_exercise"))),
    )
    publications = WorkoutPublications(db, current_user.id)
    with _copy_errors():
        try:
            if request.url.path.endswith("/publish"):
                listing_id = await publications.publish(
                    workout_id, details, str(form.get("preview_digest", ""))
                )
                return RedirectResponse(f"/discover/workouts/{listing_id}{suffix}", 303)
            preview = await publications.preview(workout_id, details)
        except PrivateExercises as error:
            return render(
                request,
                "programs/private_exercises.html",
                {
                    "library_id": workout_id,
                    "publication_suffix": suffix,
                    "error": error,
                    "details": details,
                },
                current_user=current_user,
                active_page="library",
                status_code=409,
            )
    workout = published_workouts(preview.snapshot)[0]
    return render(
        request,
        "workouts/publish_preview.html",
        {
            "preview": preview,
            "publication_suffix": suffix,
            "snapshot": preview.snapshot,
            "workout": workout,
            **published_muscles(workout),
            "workout_id": workout_id,
            "listing": preview.listing,
        },
        current_user=current_user,
        active_page="library",
    )


def filters(request):
    query = {
        key: request.query_params[key]
        for key in ("q", "source", "setup", "from_saved", "program_id", "search")
        if request.query_params.get(key)
    }
    return {
        "filters": query,
        "suffix": "?" + urlencode(query) if query else "",
        "setups": SETUP_LABELS,
    }


@catalog_router.get("/{listing_id}")
async def show(request: Request, listing_id: str, current_user: Account, db: Database):
    with _copy_errors():
        publications = WorkoutPublications(db, current_user.id)
        listing = await publications.public(listing_id)
    from_published = listing.author_id == current_user.id and bool(
        publication_suffix(request)
    )
    workout = published_workouts(listing.snapshot)[0]
    programs = await ProgramRepository(db).get_all_for_user(current_user.id)
    copies = await db.execute(
        select(Workout.id, Workout.name)
        .where(
            Workout.library_user_id == current_user.id,
            Workout.session_listing.is_(None),
            Workout.is_archived.is_(False),
            Workout.catalog_origin["id"].as_string() == listing_id,
        )
        .order_by(Workout.name, Workout.id)
    )
    return render(
        request,
        "workouts/publication.html",
        {
            **filters(request),
            "from_published": from_published,
            "programs": programs,
            "copies": copies.all(),
            "independent_id": await db.scalar(
                select(Workout.id).where(
                    Workout.library_user_id == current_user.id,
                    Workout.session_listing == f"{listing.id}:{listing.revision}",
                )
            ),
            "matches": await publications.scheduled(
                listing_id, programs, current_user.timezone
            ),
            "saved": await publications.bookmark(listing_id),
            "workout": workout,
            **published_muscles(workout),
            "fits": fits_workout(workout, request.query_params.get("setup")),
            "snapshot": listing.snapshot,
            "retired": await retired_choice(db, listing.snapshot)
            if listing.author_id
            else None,
            "listing": listing,
            "can_report": listing.author_id and listing.author_id != current_user.id,
            "reported": await has_report(
                db, current_user.id, listing.id, listing.revision
            ),
        },
        current_user=current_user,
        active_page="library"
        if from_published or request.query_params.get("from_saved")
        else "discover",
    )


@catalog_router.post("/{listing_id}/withdraw")
async def withdraw(
    request: Request, listing_id: str, current_user: Account, db: Database
):
    with _copy_errors():
        await WorkoutPublications(db, current_user.id).withdraw(
            listing_id, (await request.form()).get("revision")
        )
    return RedirectResponse("/workouts/published", 303)


@catalog_router.post("/{listing_id}/copy")
async def copy(request: Request, listing_id: str, current_user: Account, db: Database):
    with _copy_errors():
        identity = await WorkoutPublications(db, current_user.id).copy(
            listing_id, (await request.form()).get("revision")
        )
    return RedirectResponse(f"/workouts/{identity}", 303)


@catalog_router.post("/{listing_id}/start")
async def start(request: Request, listing_id: str, current_user: Account, db: Database):
    revision = str((await request.form()).get("revision", ""))
    with _copy_errors():
        return await _start(
            request, db, current_user, publication=(listing_id, revision)
        )


@catalog_router.post("/{listing_id}/add")
async def add(request: Request, listing_id: str, current_user: Account, db: Database):
    form = await request.form()
    program_id = str(form.get("program_id", ""))
    with _copy_errors():
        identity = await WorkoutPublications(db, current_user.id).copy(
            listing_id, form.get("revision"), program_id, role=form.get("role")
        )
    return RedirectResponse(f"/programs/{program_id}/workouts/{identity}", 303)


@router.get("/published")
async def published(request: Request, current_user: Account, db: Database):
    workouts = await WorkoutPublications(db, current_user.id).published()
    return render(
        request,
        "workouts/published.html",
        {
            "workouts": [
                (item, archived)
                for item, archived in workouts
                if matches_search(
                    request,
                    item.snapshot["workouts"][0]["name"],
                    item.snapshot["display_name"],
                )
            ]
        },
        current_user=current_user,
        active_page="library",
    )


@catalog_router.get("")
async def discover(request: Request, current_user: Account, db: Database):
    workouts = await WorkoutPublications(db, current_user.id).available()
    matches = [w for w in workouts if matches_listing(w, request.query_params)]
    if request.query_params.get("count_only") == "true":
        return JSONResponse({"count": len(matches)})
    return render(
        request,
        "workouts/discover.html",
        {
            **filters(request),
            "saved_ids": set(
                await db.scalars(
                    select(SavedWorkout.listing_id).where(
                        SavedWorkout.user_id == current_user.id
                    )
                )
            ),
            "workouts": matches,
        },
        current_user=current_user,
        active_page="discover",
    )


@catalog_router.post("/{listing_id}/report")
async def report(
    request: Request, listing_id: str, current_user: Account, db: Database
):
    form = await request.form()
    with _copy_errors():
        listing = await WorkoutPublications(db, current_user.id).public(listing_id)
    if not listing.author_id or listing.author_id == current_user.id:
        raise HTTPException(
            403, "Only another author's Community Workout can be reported."
        )
    if form.get("revision") != str(listing.revision):
        raise HTTPException(409, "Review the current revision before reporting.")
    reason = str(form.get("reason", "")).strip()
    if not 1 <= len(reason) <= 2000:
        raise HTTPException(400, "Enter a reason up to 2000 characters.")
    report = CommunityReport(
        reporter_id=current_user.id,
        listing_id=listing.id,
        revision=listing.revision,
        reason=reason,
        snapshot={"kind": "workout", "snapshot": listing.snapshot},
    )
    if not await file_report(db, report):
        raise HTTPException(503, "We couldn't save your report. Please try again.")
    return RedirectResponse(
        f"/discover/workouts/{listing_id}{filters(request)['suffix']}", 303
    )


@catalog_router.post("/{listing_id}/save")
@catalog_router.post("/{listing_id}/unsave")
async def bookmark(
    request: Request, listing_id: str, current_user: Account, db: Database
):
    save = request.url.path.endswith("/save")
    with _copy_errors():
        await WorkoutPublications(db, current_user.id).set_saved(listing_id, save)
    if not save and request.query_params.get("from_saved"):
        return RedirectResponse("/workouts/saved" + library_search_suffix(request), 303)
    return RedirectResponse(
        f"/discover/workouts/{listing_id}{filters(request)['suffix']}", 303
    )


@router.get("/saved")
async def saved(request: Request, current_user: Account, db: Database):
    return render(
        request,
        "workouts/saved.html",
        {
            "workouts": [
                item
                for item in await WorkoutPublications(db, current_user.id).saved()
                if matches_search(
                    request,
                    item.snapshot["workouts"][0]["name"],
                    item.snapshot["display_name"],
                )
            ]
        },
        current_user=current_user,
        active_page="library",
    )
