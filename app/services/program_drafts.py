"""Install a complete Program and its independent placements in one transaction."""

import json
from uuid import UUID, NAMESPACE_URL, uuid5

from app.db.base import new_uuid
from app.db.models.program import Program, WEEKDAYS
from app.services.equipment import SETUP_LABELS
from app.services.plan_writes import PlanUnavailable, PlanNotFound
from app.services.reminders import fresh, parse_rule
from app.services.user_writes import lock_user_writes
from app.services.workout_drafts import build_draft
from app.services.program_catalog import ProgramCatalog
from app.services.personal_programs import validate_publication
from app.services.published_workouts import build_workouts, published_workouts
from app.services.workout_copies import WorkoutCopies
from app.services.workout_publication import WorkoutPublications


async def template_workouts(db, program, form):
    if not form.get("program_template"):
        return []
    try:
        listing = await ProgramCatalog(db).public_listing(
            form["program_template"], for_update=True
        )
    except PlanNotFound as exc:
        raise ValueError("This template is unavailable.") from exc
    if str(listing.revision) != form.get("program_revision"):
        raise ValueError("The Program changed. Review its template again.")
    program.template_origin = {"source": listing.source, "id": listing.id}
    return published_workouts(listing.snapshot)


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
            program.schedule[day] = workout.id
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
    if token := form.get("draft_id"):
        identity = str(uuid5(NAMESPACE_URL, f"program/{user_id}/{UUID(token)}"))
        if await db.get(Program, identity):
            return identity
    rest = form.get("rest_days", "")
    cover = form.get("cover", "0")
    setup = form.get("setup", "")
    if cover not in tuple("012345") or (setup and setup not in SETUP_LABELS):
        raise ValueError("Choose a valid cover and equipment setup.")
    if rest and (not rest.isdecimal() or len(rest) > 6):
        raise ValueError("Enter 0 to 999999 whole rest days.")
    program = Program(
        id=identity,
        user_id=user_id,
        **data.model_dump(),
        cover=int(cover),
        equipment_setup=setup or None,
        progression=form.get("progression") or None,
        rest_days=int(rest) if rest else None,
        schedule={},
        workouts=[],
    )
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
            workout = await placement(db, program, templates, row)
            workout.id = new_uuid()
            workout.day_number = day
            workout.role = row.get("role", "regular")
            schedule(program, workout, row)
            program.workouts.append(workout)
        except (ValueError, PlanNotFound, PlanUnavailable) as exc:
            raise ValueError(f"Workout {day} · {exc or 'Check the schedule.'}") from exc
    db.add(program)
    await db.commit()
    return identity
