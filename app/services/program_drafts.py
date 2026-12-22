"""Install a complete Program and its independent placements in one transaction."""

import hashlib
import json

from app.db.base import new_uuid
from app.db.models.program import WEEKDAYS, Program, Workout
from app.repositories.program_repo import ProgramRepository
from app.services.catalog_covers import template_snapshot
from app.services.community_publication import snapshot_program
from app.services.equipment import SETUP_LABELS
from app.services.personal_programs import validate_publication
from app.services.plan_writes import PlanNotFound, PlanUnavailable, draft_identity
from app.services.program_catalog import ProgramCatalog
from app.services.program_lifecycle import ProgramLifecycle
from app.services.published_workouts import build_workouts, published_workouts
from app.services.reminders import fresh, parse_rule
from app.services.user_writes import lock_user_writes
from app.services.workout_copies import WorkoutCopies
from app.services.workout_copies import revision as workout_revision
from app.services.workout_drafts import build_draft
from app.services.workout_publication import WorkoutPublications


async def library_template(db, user_id, key):
    source = await ProgramRepository(db).get_for_publication(
        key.removeprefix("library-"), user_id
    )
    if not source or source.is_archived or not source.is_created:
        raise ValueError("This template is unavailable.")
    snapshot = snapshot_program(source)
    snapshot["setup"] = source.equipment_setup
    for row, workout in zip(
        snapshot["workouts"], source.available_workouts, strict=True
    ):
        row["days"] = [
            day
            for day, target in (source.schedule or {}).items()
            if target == workout.id
        ]
        rule = (workout.reminder or {}).get("rule", {})
        if rule.get("mode") == "days":
            row["every"] = str(rule["every"])
    revision = hashlib.sha256(json.dumps(snapshot, sort_keys=True).encode()).hexdigest()
    return source, snapshot, revision


async def template_workouts(db, program, form):
    if not form.get("program_template"):
        return []
    if form["program_template"].startswith("library-"):
        source, _, revision = await library_template(
            db, program.user_id, form["program_template"]
        )
        if revision != form.get("program_revision"):
            raise ValueError("The Program changed. Review its template again.")
        program.template_origin = source.template_origin
        return source.available_workouts
    try:
        listing = await ProgramCatalog(db).public_listing(
            form["program_template"], for_update=True
        )
    except PlanNotFound as exc:
        raise ValueError("This template is unavailable.") from exc
    if str(listing.revision) != form.get("program_revision"):
        raise ValueError("The Program changed. Review its template again.")
    program.template_origin = {"source": listing.source, "id": listing.id}
    return published_workouts(template_snapshot(listing))


async def placement(db, program, templates, row):
    user_id = program.user_id
    if "library_id" in row:
        return await WorkoutCopies(db).from_library(
            user_id, row["library_id"], row.get("revision")
        )
    if "listing_id" in row:
        publications = WorkoutPublications(db, user_id)
        listing = await publications.public(row["listing_id"], lock=True)
        return await publications.template_copy(
            listing, row.get("revision"), program.id
        )
    if "index" in row:
        index = int(row["index"])
        if not 0 <= index < len(templates):
            raise ValueError("Choose a template Workout.")
        source = templates[index]
        if isinstance(source, Workout):
            return WorkoutCopies.independent(source)
        resolved = await validate_publication(
            db, list(source.options().values()), program.template_origin["source"]
        )
        [copy] = build_workouts(program.id, [source], resolved)
        return copy
    return await build_draft(db, user_id, row)


def schedule(program, workout, row):
    days = row.get("days", [])
    every = row.get("every")
    if workout.role == "regular" and not every and isinstance(days, list):
        workout.recommendation = workout.reminder = None
        for day in days:
            if day not in WEEKDAYS or day in program.schedule:
                raise ValueError("Choose only one Regular Workout per weekday.")
            program.schedule = {**program.schedule, day: workout.id}
    elif workout.role == "supplementary" and not days:
        workout.reminder = fresh({"mode": "manual"})
        if every:
            rule = parse_rule({"mode": "days", "every": every})
            workout.reminder = {**fresh(rule), "custom": True}
    else:
        raise ValueError("Check the Program role and schedule.")


async def save_program(db, user_id, data, form):
    await lock_user_writes(db, user_id)
    identity = new_uuid()
    if form.get("draft_id"):
        identity = draft_identity(f"program/{user_id}", form)
        if await db.get(Program, identity):
            return identity
    program = Program(id=identity, user_id=user_id, workouts=[])
    await apply_draft(db, program, data, form)
    db.add(program)
    await db.commit()
    return identity


def editor_fields(program):
    return {
        "name": program.name,
        "duration_weeks": program.duration_weeks or "",
        "description": program.description or "",
        "cover": program.cover or 0,
        "setup": program.equipment_setup or "",
        "progression": program.progression or "",
        "rest_days": program.rest_days if program.rest_days is not None else "",
        "rows": [
            {
                "existing": w.id,
                "name": w.name,
                "role": w.role,
                "cover": str(w.cover or 0),
                "position_count": w.position_count,
                "days": [
                    day
                    for day, target in (program.schedule or {}).items()
                    if target == w.id
                ],
            }
            for w in program.available_workouts
        ],
    }


def edit_revision(program):
    content = [
        program.id,
        editor_fields(program),
        program.schedule,
        [
            (workout_revision(w), w.reminder, w.recommendation)
            for w in program.available_workouts
        ],
    ]
    return hashlib.sha256(json.dumps(content, sort_keys=True).encode()).hexdigest()


async def edit_program(db, user_id, program_id, data, form):
    await lock_user_writes(db, user_id)
    program = await ProgramRepository(db).get_for_publication(program_id, user_id)
    if not program:
        raise PlanNotFound("Program not found")
    if program.is_archived or edit_revision(program) != form.get("edit_revision"):
        raise PlanUnavailable("The Program changed. Reopen it before editing.")
    if await ProgramLifecycle(db).has_active_session(program.id):
        raise PlanUnavailable("Finish or abandon the Active Session before saving.")
    if form.get("program_template") or "placements" not in form:
        raise ValueError("Check the Workout list.")
    async with db.begin_nested():
        await apply_draft(db, program, data, form)
    await db.commit()


async def apply_draft(db, program, data, form):
    cover = form.get("cover", "0")
    setup = form.get("setup", "")
    if cover not in tuple("012345") or (setup and setup not in SETUP_LABELS):
        raise ValueError("Choose a valid cover and equipment setup.")
    for key, value in data.model_dump().items():
        setattr(program, key, value)
    program.cover = int(cover)
    program.equipment_setup = setup or None
    program.progression = form.get("progression") or None
    program.schedule = {}
    available = {w.id: w for w in program.available_workouts}
    templates = await template_workouts(db, program, form)
    rows = json.loads(form.get("placements", "[]"))
    if not isinstance(rows, list):
        raise ValueError("Check the Workout list.")
    for day, row in enumerate(rows, 1):
        try:
            if not isinstance(row, dict) or any(
                not isinstance(value, str)
                for key, value in row.items()
                if key != "days"
            ):
                raise ValueError("Invalid Workout.")
            existing = "existing" in row
            if existing:
                workout = available.pop(row["existing"], None)
                if workout is None:
                    raise ValueError("Choose each existing Workout only once.")
            else:
                workout = await placement(db, program, templates, row)
                workout.id = new_uuid()
                program.workouts.append(workout)
            workout.day_number = day
            workout.role = row.get("role", "regular")
            if existing and workout.role == "supplementary":
                # Detailed reminder rules and private cadence belong to this placement.
                if row.get("days") or row.get("every"):
                    raise ValueError("Edit reminders from the Workout.")
            else:
                schedule(program, workout, row)
        except (ValueError, PlanNotFound, PlanUnavailable) as exc:
            raise ValueError(f"Workout {day} · {exc or 'Check the schedule.'}") from exc
    for workout in available.values():
        workout.is_archived = True
    for index, workout in enumerate(
        (w for w in program.workouts if w.is_archived), len(rows) + 1
    ):
        workout.day_number = index
