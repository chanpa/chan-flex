import hashlib
import json

from app.db.models import Program
from app.db.models.program import WEEKDAYS
from app.services.community_publication import snapshot_program
from app.services.community_revisions import plan_changes, publication_changes
from app.services.program_catalog import CatalogListing


def restart_review(
    program: Program, ended_run: str | None, listing: CatalogListing | None
) -> dict | None:
    if not listing or listing.revision == program.source_revision:
        return None
    changes = publication_changes(listing, program.source_revision)
    personal = snapshot_program(program)
    schedule = program.schedule or {}
    names = {workout.id: workout.name for workout in program.workouts}
    assignments = [
        f"{day} · {names.get(schedule[day], 'Unavailable Workout')}"
        for day in WEEKDAYS
        if day in schedule
    ]
    reminders = {
        w.id: w.reminder
        for w in program.workouts
        if not w.is_archived and w.role == "supplementary" and w.reminder
    }
    payload = [
        reminders,
        program.id,
        ended_run,
        program.source_revision,
        personal,
        schedule,
        assignments,
        listing.revision,
        listing.snapshot,
    ]
    return {
        "revision": listing.revision,
        "display_name": listing.author,
        "assignments": assignments,
        "reminders": bool(reminders),
        "review": hashlib.sha256(
            json.dumps(payload, sort_keys=True).encode()
        ).hexdigest(),
        "sections": [
            (
                "Published changes since revision " + str(program.source_revision),
                changes.lines,
            ),
            ("Your private edits", changes.private_edits(personal)),
            (
                "What adopting would change in your plan",
                plan_changes(personal, listing.snapshot),
            ),
        ],
    }
