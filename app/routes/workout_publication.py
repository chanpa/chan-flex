from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import CommunityReport, User
from app.dependencies import get_db, require_current_user
from app.frontend import render
from app.routes.workout import _copy_errors
from app.services.community_publication import PrivateExercises
from app.services.community_reports import file_report, has_report
from app.services.workout_publication import WorkoutDetails, WorkoutPublications

router = APIRouter(prefix="/workouts", tags=["workouts"])
Account = Annotated[User, Depends(require_current_user)]
Database = Annotated[AsyncSession, Depends(get_db)]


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
        {"workout": workout, "details": listing.snapshot if listing else {}},
        current_user=current_user,
        active_page="library",
    )


@router.post("/{workout_id}/publish/preview")
@router.post("/{workout_id}/publish")
async def publish(
    request: Request, workout_id: str, current_user: Account, db: Database
):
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
                return RedirectResponse(f"/workouts/discover/{listing_id}", 303)
            preview = await publications.preview(workout_id, details)
        except PrivateExercises as error:
            return render(
                request,
                "programs/private_exercises.html",
                {"library_id": workout_id, "error": error, "details": details},
                current_user=current_user,
                active_page="library",
                status_code=409,
            )
    return render(
        request,
        "workouts/publication.html",
        {
            "preview": preview,
            "snapshot": preview.snapshot,
            "workout_id": workout_id,
            "listing": preview.listing,
        },
        current_user=current_user,
        active_page="library",
    )


@router.get("/discover/{listing_id}")
async def show(request: Request, listing_id: str, current_user: Account, db: Database):
    with _copy_errors():
        listing = await WorkoutPublications(db, current_user.id).public(listing_id)
    return render(
        request,
        "workouts/publication.html",
        {
            "snapshot": listing.snapshot,
            "listing": listing,
            "can_report": listing.author_id and listing.author_id != current_user.id,
            "reported": await has_report(
                db, current_user.id, listing.id, listing.revision
            ),
        },
        current_user=current_user,
        active_page="discover",
    )


@router.post("/discover/{listing_id}/withdraw")
async def withdraw(
    request: Request, listing_id: str, current_user: Account, db: Database
):
    with _copy_errors():
        await WorkoutPublications(db, current_user.id).withdraw(
            listing_id, (await request.form()).get("revision")
        )
    return RedirectResponse("/workouts/published", 303)


@router.post("/discover/{listing_id}/copy")
async def copy(request: Request, listing_id: str, current_user: Account, db: Database):
    with _copy_errors():
        identity = await WorkoutPublications(db, current_user.id).copy(
            listing_id, (await request.form()).get("revision")
        )
    return RedirectResponse(f"/workouts/{identity}", 303)


@router.get("/published")
async def published(request: Request, current_user: Account, db: Database):
    workouts = await WorkoutPublications(db, current_user.id).published()
    return render(
        request,
        "workouts/published.html",
        {"workouts": workouts},
        current_user=current_user,
        active_page="library",
    )


@router.get("/discover")
async def discover(request: Request, current_user: Account, db: Database):
    workouts = await WorkoutPublications(db, current_user.id).available()
    return render(
        request,
        "workouts/discover.html",
        {"workouts": workouts},
        current_user=current_user,
        active_page="discover",
    )


@router.post("/discover/{listing_id}/report")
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
    return RedirectResponse(f"/workouts/discover/{listing_id}", 303)
