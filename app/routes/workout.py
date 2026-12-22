from collections import Counter
from contextlib import contextmanager
from typing import Annotated, Literal
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.db.models import User
from app.db.models.program import WEEKDAYS
from app.db.models.exercise import MuscleGroup
from app.dependencies import get_db, require_current_user
from app.frontend import render
from app.repositories.exercise_repo import ExerciseRepository
from app.repositories.program_repo import ProgramRepository
from app.repositories.session_repo import SessionRepository
from app.repositories.workout_repo import WorkoutRepository
from app.routes.archives import archive_redirect
from app.routes.library import matches_search
from app.schemas.workout import WorkoutSubmission
from app.services import visits
from app.services.dashboard import DashboardService, rest_advice
from app.services.timezones import local_today
from app.services.program_status import ProgramStatus
from app.services.activity_types import Measurement, measurement_display
from app.services.cardio_targets import TARGET_MEASUREMENTS
from app.services.catalog_covers import template_snapshot
from app.services.equipment import SETUP_LABELS
from app.services.program_equipment import uncovered_count
from app.services.next_targets import TargetReview
from app.services.plan_mutations import (
    InvalidWorkout,
    InvalidWorkoutExercise,
    PlanMutations,
)
from app.services.plan_writes import PlanHasActiveSession, PlanNotFound, PlanUnavailable
from app.services.published_workouts import published_workouts, snapshot_workout
from app.services.reminders import default_scope, update_reminder
from app.services.strength_progress import resistance_reviews
from app.services.user_writes import lock_user_writes
from app.services.workout_copies import WorkoutCopies, revision
from app.services.workout_drafts import build_draft, edit_revision, template_fields
from app.services.workout_editing import check_selection
from app.services.workout_history import WorkoutHistory
from app.services.workout_publication import WorkoutPublications
from app.services.workout_views import (
    build_add_exercise_form,
    build_edit_exercise_form,
    build_prescription_rows,
    personal_choices,
    published_muscles,
)

router = APIRouter(prefix="/workouts", tags=["workouts"])


library_router = APIRouter(tags=["workouts"])


def program_path(program_id: str) -> str:
    """Declare the required path parameter only on the Program mount."""
    return program_id


def _program_id(request: Request) -> str | None:
    return request.path_params.get("program_id")


ProgramId = Annotated[str | None, Depends(_program_id)]


def _collection(program_id: str | None):
    return f"/programs/{program_id}/workouts" if program_id else "/workouts"


async def _library_choices(db, user_id, program):
    if not program:
        return []
    choices = []
    library = await WorkoutRepository(db).library(user_id)
    names = Counter(workout.name for workout in library)
    numbers = Counter()
    for workout in library:
        name = label = workout.name
        if names[name] > 1:
            while label in names:
                numbers[name] += 1
                label = f"{name} ({numbers[name]})"
        choices.append((workout.id, label))
    return choices


async def _owned_program(db, program_id, user_id):
    if not program_id:
        return None
    program = await ProgramRepository(db).get_owned_program(program_id, user_id)
    if not program:
        raise HTTPException(status_code=404, detail="Program not found")
    return program


@contextmanager
def _copy_errors():
    try:
        yield
    except PlanNotFound as exc:
        raise HTTPException(404, str(exc)) from exc
    except (PlanUnavailable, PlanHasActiveSession) as exc:
        raise HTTPException(409, str(exc)) from exc


@library_router.get("/workouts/archived", response_class=HTMLResponse)
@library_router.get("/workouts", response_class=HTMLResponse)
async def library_workouts(
    request: Request,
    archived: bool = Query(False, include_in_schema=False),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    if archived:
        return archive_redirect(request, "/workouts/archived")
    archived = request.url.path.endswith("/archived")
    repo = WorkoutRepository(db)
    workouts = await repo.library(current_user.id, archived, with_counts=True)
    workouts = [
        item for item in workouts if matches_search(request, item.name, item.notes)
    ]
    published_ids = set()
    if not archived and workouts:
        published_ids = await repo.published_source_ids(
            current_user.id, [workout.id for workout in workouts]
        )
    return render(
        request,
        "workouts/list.html",
        {
            "workouts": workouts,
            "published_ids": published_ids,
            "archived": archived,
        },
        current_user=current_user,
        active_page="library",
    )


@router.post("/{workout_id}/draft")
@router.post("/{workout_id}/edit")
async def edit_workout(
    request: Request,
    program_id: ProgramId,
    workout_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    try:
        await PlanMutations(db).edit_workout(
            current_user.id,
            program_id,
            workout_id,
            await _read_submission(request),
            draft=request.url.path.endswith("/draft"),
        )
    except PlanNotFound as exc:
        raise HTTPException(404, str(exc)) from exc
    except (PlanUnavailable, InvalidWorkout) as exc:
        status = 409 if isinstance(exc, PlanUnavailable) else 422
        if request.headers.get("accept") == "application/json":
            return JSONResponse({"detail": str(exc)}, status)
        raise HTTPException(status, str(exc)) from exc
    return RedirectResponse(f"{_collection(program_id)}/{workout_id}", 303)


STRENGTH_DEFAULTS = {"sets": "3", "reps": "10", "rest_seconds": "90"}


async def _read_submission(request: Request) -> WorkoutSubmission:
    try:
        return WorkoutSubmission(form=await request.form())
    except (StarletteHTTPException, ValueError) as exc:
        return WorkoutSubmission(read_error=exc)


async def _render_workout_detail(
    request,
    db,
    program,
    workout,
    current_user,
    *,
    status_code: int = 200,
    errors: dict[str, str] | None = None,
    add_form: dict | None = None,
):
    choices = []
    placements = []
    scope = None
    if workout.role == "supplementary" or not program:
        followed = await ProgramRepository(db).get_all_for_user(current_user.id)
        choices = [(p.id, p.name) for p in followed]
        if program:
            scope = (
                default_scope(
                    next((p for p in followed if p.id == program.id), program)
                )
                if workout.is_available_in(program) and not program.following_paused
                else None
            )
        else:
            placements = [
                (p, w)
                for p in followed
                if not p.run_paused
                for w in p.available_workouts
                if w.source_workout_id == workout.id
                and w.role == "supplementary"
                and w.reminder
                and w.reminder["rule"]["mode"] != "manual"
                and w.exercises
            ]
    setup = program.equipment_setup if program else None
    unmatched = uncovered_count(workout, setup) if setup in SETUP_LABELS else 0
    due = []
    suggested_return = None
    if (
        program
        and workout.role == "regular"
        and ProgramStatus(program, current_user.timezone).can_start(workout)
    ):
        sessions = SessionRepository(db)
        if program.rest_days:
            recent = await sessions.get_current_run_last_workouts(current_user.id)
            if program.id in recent:
                suggested_return = rest_advice(
                    program,
                    recent[program.id][1],
                    local_today(current_user.timezone),
                    current_user.timezone,
                )
        if not await sessions.get_active_for_user(
            current_user.id
        ) and not await visits.read(db, current_user.id):
            due = await DashboardService(db).pairing_options(
                current_user.id, current_user.timezone
            )
    performed = []
    if workout.position_count < len(workout.exercises):
        performed = await SessionRepository(db).performed_options(
            current_user.id, [workout.id]
        )
    history = WorkoutHistory(db)
    exercise_progress = await history.workout_progress(workout, current_user.id)
    cardio_progress = await history.workout_cardio_progress(
        workout, current_user.id, current_user.timezone
    )
    return render(
        request,
        "workouts/detail.html",
        {
            "program": program,
            "collection": _collection(workout.program_id),
            "workout": workout,
            "available": workout.is_available_in(program),
            "program_choices": choices,
            "due": due,
            "unmatched": unmatched,
            "setup_label": SETUP_LABELS.get(setup),
            "suggested_return": suggested_return,
            "latest": await history.latest_result(
                workout.id, current_user.id, current_user.timezone
            ),
            "default_scope": scope,
            "weekdays": WEEKDAYS,
            "placements": placements,
            **personal_choices(
                workout, performed, program.equipment_setup if program else None
            ),
            "prescription_rows": build_prescription_rows(workout.exercises),
            "exercise_progress": exercise_progress,
            "cardio_progress": cardio_progress,
            "errors": errors or {},
            "add_form": add_form,
            "strength_defaults": STRENGTH_DEFAULTS,
            "cardio_fields": [
                (
                    m.value,
                    "Distance" if m is Measurement.DISTANCE else measurement_display(m),
                )
                for m in TARGET_MEASUREMENTS
            ],
        },
        current_user=current_user,
        active_page="library",
        status_code=status_code,
    )


@library_router.post("/programs/{program_id}/workouts/{workout_id}/save")
async def save_workout(
    program_id: str,
    workout_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    with _copy_errors():
        copy = await WorkoutCopies(db).copy(
            current_user.id, program_id, workout_id, to_library=True
        )
    return RedirectResponse(f"/workouts/{copy}", 303)


@library_router.post("/programs/{program_id}/workouts/copy")
async def copy_workout(
    request: Request,
    program_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    form = await request.form()
    source_id = str(form.get("source_id", ""))
    with _copy_errors():
        copy = await WorkoutCopies(db).copy(
            current_user.id,
            program_id,
            source_id,
            to_library=False,
            role=form.get("destination_role", form.get("role")),
        )
    return RedirectResponse(f"{_collection(program_id)}/{copy}", 303)


@library_router.get(
    "/programs/{program_id}/workouts/{workout_id}/review", response_class=HTMLResponse
)
async def review_workout(
    request: Request,
    program_id: str,
    workout_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    with _copy_errors():
        review = await WorkoutCopies(db).review(current_user.id, program_id, workout_id)
    return render(
        request,
        "workouts/review.html",
        {
            "path": f"{_collection(program_id)}/{workout_id}",
            "review": review.token,
            "versions": [
                (
                    "Your placement",
                    review.placement,
                    build_prescription_rows(review.placement.exercises),
                ),
                (
                    "Library source",
                    review.source,
                    build_prescription_rows(review.source.exercises),
                ),
            ],
            "updated": revision(review.source) != review.placement.source_revision,
        },
        current_user=current_user,
        active_page="library",
    )


@library_router.post("/programs/{program_id}/workouts/{workout_id}/adopt")
async def adopt_workout(
    request: Request,
    program_id: str,
    workout_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    with _copy_errors():
        token = str((await request.form()).get("review", ""))
        await WorkoutCopies(db).adopt(current_user.id, program_id, workout_id, token)
    return RedirectResponse(f"{_collection(program_id)}/{workout_id}", 303)


@library_router.get("/workouts/templates/{listing_id}")
async def workout_template(
    request: Request,
    listing_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    personal = listing_id.startswith("library-")
    with _copy_errors():
        if personal:
            source = await WorkoutCopies(db).source(
                current_user.id, listing_id.removeprefix("library-")
            )
            copy = WorkoutCopies.independent(source)
            snapshot = {
                "workouts": [snapshot_workout(source, {})],
                "origin": source.catalog_origin,
            }
            token = revision(source)
        else:
            publications = WorkoutPublications(db, current_user.id)
            listing = await publications.public(listing_id)
            token = str(listing.revision)
            copy = await publications.template_copy(listing, token)
            snapshot = template_snapshot(listing)
    [workout] = published_workouts(snapshot)
    return render(
        request,
        "workouts/_template.html",
        {
            "workout": workout,
            "snapshot": snapshot,
            "revision": token,
            "personal": personal,
            "choices": template_fields(copy),
            **published_muscles(workout),
        },
        current_user=current_user,
    )


@library_router.post("/workouts/validate-draft")
async def validate_draft(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    with _copy_errors():
        try:
            await build_draft(db, current_user.id, await request.form())
        except ValueError as exc:
            return JSONResponse({"detail": str(exc)}, 422)
    return {"valid": True}


@router.get("/new", response_class=HTMLResponse)
async def new_workout_form(
    request: Request,
    program_id: ProgramId,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    program = (
        await ProgramRepository(db).get_by_id(program_id, current_user.id)
        if program_id
        else None
    )
    if program_id and not program:
        raise HTTPException(status_code=404, detail="Program not found")
    if program and program.is_archived:
        raise HTTPException(status_code=409, detail="This program is archived.")

    return await _render_new_workout(request, db, current_user, program)


@router.get("/{workout_id}/draft", response_class=HTMLResponse)
async def workout_draft(
    request: Request,
    program_id: ProgramId,
    workout_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    program = await _owned_program(db, program_id, current_user.id)
    workout = await WorkoutRepository(db).get_by_id(
        workout_id, program_id, user_id=current_user.id, fresh=True
    )
    if not workout:
        raise HTTPException(404, "Workout not found")
    if not workout.is_available_in(program):
        raise HTTPException(409, "Restore the plan before editing it.")
    return await _render_new_workout(
        request,
        db,
        current_user,
        program,
        dict(
            name=workout.name,
            notes=workout.notes or "",
            role=workout.role,
            cover=workout.cover or 0,
        ),
        editing=workout,
    )


async def _render_new_workout(
    request, db, current_user, program, form=None, error=None, *, editing=None
):
    form = form or {}
    return render(
        request,
        "workouts/new.html",
        {
            "draft_id": form.get("draft_id") or str(uuid4()),
            "form": form,
            "errors": {"name": error} if error else {},
            "editing": editing,
            "edit_revision": edit_revision(editing) if editing else None,
            "choices": template_fields(editing) if editing else [],
            "nested": not editing
            and request.query_params.get("nested") == "1"
            and not program,
            "personal_templates": await WorkoutRepository(db).library(
                current_user.id, with_counts=True
            ),
            "templates": await WorkoutPublications(db, current_user.id).available(),
            "muscle_colors": {m.value: f"var(--{m.value}, white)" for m in MuscleGroup},
            "measurements": {
                m.value: measurement_display(m) for m in TARGET_MEASUREMENTS
            },
            "program": program,
            "collection": _collection(program.id if program else None),
            "library": await _library_choices(db, current_user.id, program),
        },
        current_user=current_user,
        active_page="library",
        status_code=422 if error else 200,
    )


@router.get("/{workout_id}/targets", response_class=HTMLResponse)
@router.post("/{workout_id}/targets", response_class=HTMLResponse)
async def next_targets(
    request: Request,
    program_id: ProgramId,
    workout_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    path = f"{_collection(program_id)}/{workout_id}"
    form = await request.form() if request.method == "POST" else None
    if form is not None and "confirmation" in form:
        await lock_user_writes(db, current_user.id)
    program = await _owned_program(db, program_id, current_user.id)
    workout = await WorkoutRepository(db).get_by_id(
        workout_id, program_id, user_id=current_user.id, fresh=True
    )
    if not workout:
        raise HTTPException(404, "Workout not found")
    if not workout.is_available_in(program) or not workout.exercises:
        raise HTTPException(409, "Targets are unavailable for this Workout.")
    review = TargetReview(workout)
    with _copy_errors():
        if form is not None and review.review(
            form, request.app.state.settings.secret_key
        ):
            await db.commit()
            return RedirectResponse(path, 303)
    history = WorkoutHistory(db)
    return render(
        request,
        "workouts/next_targets.html",
        {
            "workout": workout,
            "program": program,
            "path": path,
            "review": review,
            "results": await history.target_results(
                workout, current_user.id, current_user.timezone
            ),
            "resistance": await resistance_reviews(
                db,
                current_user.id,
                {row.exercise_id for row in workout.exercises if row.seconds},
            ),
        },
        current_user=current_user,
        active_page="library",
        status_code=422 if review.error else 200,
    )


@router.get("/{workout_id}", response_class=HTMLResponse)
async def get_workout(
    request: Request,
    program_id: ProgramId,
    workout_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    program = await _owned_program(db, program_id, current_user.id)

    workout = await WorkoutRepository(db).get_by_id(
        workout_id, program_id, user_id=current_user.id, fresh=True
    )
    if not workout:
        raise HTTPException(status_code=404, detail="Workout not found")

    edit_id = request.query_params.get("edit_id")
    alternative_to = request.query_params.get("alternative_to")
    add_form = None
    if edit_id or alternative_to:
        anchor = next(
            (row for row in workout.exercises if row.id == (edit_id or alternative_to)),
            None,
        )
        if anchor is None:
            raise HTTPException(status_code=404, detail="Exercise not found in workout")
        add_form = (
            build_edit_exercise_form(anchor)
            if edit_id
            else {"alternative_to": anchor.id, "values": {}}
        )
    if exercise_id := request.query_params.get("new_exercise"):
        selected = await ExerciseRepository(db).get_by_id(exercise_id, current_user.id)
        if not selected or selected.is_archived:
            raise HTTPException(status_code=404, detail="Exercise not found")
        add_form = build_add_exercise_form(
            {
                "edit_id": edit_id,
                "alternative_to": alternative_to,
                **STRENGTH_DEFAULTS,
            },
            selected,
        )
    return await _render_workout_detail(
        request, db, program, workout, current_user, add_form=add_form
    )


@router.post("", response_class=HTMLResponse)
async def create_workout(
    request: Request,
    program_id: ProgramId,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    submission = await _read_submission(request)
    try:
        workout_id = await PlanMutations(db).create_workout(
            current_user.id, program_id, submission
        )
    except PlanNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PlanUnavailable as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except InvalidWorkout as exc:
        if request.headers.get("accept") == "application/json":
            return JSONResponse({"detail": str(exc)}, 422)
        return await _render_new_workout(
            request, db, current_user, exc.program, submission.form, str(exc)
        )

    return RedirectResponse(
        url=f"{_collection(program_id)}/{workout_id}", status_code=303
    )


@router.post("/{workout_id}/exercises", response_class=HTMLResponse)
async def add_exercise(
    request: Request,
    program_id: ProgramId,
    workout_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    submission = await _read_submission(request)
    try:
        await PlanMutations(db).append_exercise(
            current_user.id, program_id, workout_id, submission
        )
    except PlanNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PlanUnavailable as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except InvalidWorkoutExercise as exc:
        program = await _owned_program(db, program_id, current_user.id)
        workout = await WorkoutRepository(db).get_by_id(
            workout_id, program_id, user_id=current_user.id
        )
        if not workout:
            raise HTTPException(status_code=404, detail="Workout not found") from exc
        selected = None
        form = submission.form
        if form and form.get("exercise_id"):
            for row in workout.exercises:
                if (
                    row.id == form.get("edit_id")
                    and row.exercise_id == form["exercise_id"]
                ):
                    selected = row
                    break
            else:
                selected = await ExerciseRepository(db).get_by_id(
                    str(form["exercise_id"]), current_user.id
                )
                # Parsing errors can precede the editor's revision check. Never
                # refresh the selection silently when redisplaying the form.
                if selected:
                    try:
                        check_selection(selected, form.get("exercise_revision"))
                    except PlanUnavailable as conflict:
                        raise HTTPException(
                            status_code=409, detail=str(conflict)
                        ) from conflict
        return await _render_workout_detail(
            request,
            db,
            program,
            workout,
            current_user,
            status_code=422,
            errors={"targets": str(exc)},
            add_form=build_add_exercise_form(form, selected),
        )

    return RedirectResponse(
        url=f"{_collection(program_id)}/{workout_id}", status_code=303
    )


@router.post(
    "/{workout_id}/exercises/{workout_exercise_id}/adopt", response_class=HTMLResponse
)
async def adopt_exercise(
    request: Request,
    program_id: ProgramId,
    workout_id: str,
    workout_exercise_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    try:
        await PlanMutations(db).adopt_exercise(
            current_user.id,
            program_id,
            workout_id,
            workout_exercise_id,
            str((await request.form()).get("revision", "")),
        )
    except PlanNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PlanUnavailable as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc

    return RedirectResponse(
        url=f"{_collection(program_id)}/{workout_id}", status_code=303
    )


@router.post(
    "/{workout_id}/exercises/{workout_exercise_id}/delete", response_class=HTMLResponse
)
async def remove_exercise(
    program_id: ProgramId,
    workout_id: str,
    workout_exercise_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    try:
        await PlanMutations(db).remove_exercise(
            current_user.id, program_id, workout_id, workout_exercise_id
        )
    except PlanNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PlanUnavailable as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc

    return RedirectResponse(
        url=f"{_collection(program_id)}/{workout_id}", status_code=303
    )


@router.post("/{workout_id}/exercises/{workout_exercise_id}/move/{direction}")
async def move_position(
    program_id: ProgramId,
    workout_id: str,
    workout_exercise_id: str,
    direction: Literal["up", "down"],
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    try:
        await PlanMutations(db).move_position(
            current_user.id,
            program_id,
            workout_id,
            workout_exercise_id,
            up=direction == "up",
        )
    except PlanNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PlanUnavailable as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return RedirectResponse(
        url=f"{_collection(program_id)}/{workout_id}", status_code=303
    )


@library_router.post("/programs/{program_id}/workouts/{workout_id}/remove")
async def remove_from_program(
    program_id: str,
    workout_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    with _copy_errors():
        await PlanMutations(db).remove_from_program(
            current_user.id, program_id, workout_id
        )
    return RedirectResponse(f"/programs/{program_id}", 303)


@router.post("/{workout_id}/delete", include_in_schema=False)
@router.post("/{workout_id}/archive", response_class=HTMLResponse)
async def archive_workout(
    program_id: ProgramId,
    workout_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    try:
        await PlanMutations(db).set_workout_archived(
            current_user.id, program_id, workout_id=workout_id, archived=True
        )
    except PlanNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PlanHasActiveSession as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return RedirectResponse(
        url=f"/programs/{program_id}" if program_id else "/workouts", status_code=303
    )


@router.post("/{workout_id}/restore", response_class=HTMLResponse)
async def restore_workout(
    program_id: ProgramId,
    workout_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    try:
        await PlanMutations(db).set_workout_archived(
            current_user.id, program_id, workout_id=workout_id, archived=False
        )
    except PlanNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return RedirectResponse(
        url=f"{_collection(program_id)}/{workout_id}", status_code=303
    )


@library_router.post("/programs/{program_id}/workouts/{workout_id}/reminder")
async def reminder(
    request: Request,
    program_id: str,
    workout_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    form = await request.form()
    try:
        await update_reminder(db, current_user, program_id, workout_id, form)
    except PlanNotFound as exc:
        raise HTTPException(404, str(exc)) from exc
    except PlanUnavailable as exc:
        raise HTTPException(409, str(exc)) from exc
    except (ValueError, TypeError, KeyError) as exc:
        raise HTTPException(422, "Invalid reminder settings.") from exc
    if form.get("action") in ("tomorrow", "snooze", "skip", "disable"):
        return RedirectResponse("/", 303)
    return RedirectResponse(f"/programs/{program_id}/workouts/{workout_id}", 303)
