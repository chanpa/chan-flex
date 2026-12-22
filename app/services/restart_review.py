import hashlib
import json

from app.db.models import Program, Workout
from app.db.models.program import WEEKDAYS
from app.services.catalog_covers import uses_default_cover
from app.services.community_publication import snapshot_program
from app.services.community_revisions import plan_changes, publication_changes
from app.services.program_catalog import CatalogListing
from app.services.published_workouts import published_workouts, schedule_label


def restart_review(
    program: Program,
    ended_run: str | None,
    listing: CatalogListing | None,
    previous: dict[str, Workout],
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
    overrides = {}
    for number, workout in enumerate(published_workouts(listing.snapshot), 1):
        key = workout.publication_key
        old = previous.get(key)
        if (
            workout.role == "supplementary"
            and old
            and (old.reminder or {}).get("custom")
        ):
            overrides[key] = {
                "title": f"Workout {number} · {workout.name}",
                "private": schedule_label(old.reminder["rule"]),
                "published": workout.recommendation_label,
            }
    payload = [
        overrides,
        reminders,
        program.id,
        ended_run,
        program.source_revision,
        personal,
        schedule,
        assignments,
        listing.revision,
        listing.snapshot,
        listing.author,
        changes.lines,
        changes.copied_plan,
    ]
    if uses_default_cover(listing):
        # Adopt keeps the personal cover. Only the review token needs its value.
        personal = {**personal, "cover": None}
    return {
        "revision": listing.revision,
        "display_name": listing.author,
        "assignments": assignments,
        "overrides": overrides,
        "review": hashlib.sha256(
            json.dumps(payload, sort_keys=True).encode()
        ).hexdigest(),
        "sections": [
            (
                f"Published changes since revision {program.source_revision}"
                if program.source_revision
                else "Published changes",
                changes.lines,
            ),
            ("Your private edits", changes.private_edits(personal)),
            (
                "What adopting would change in your plan",
                plan_changes(personal, listing.snapshot),
            ),
        ],
    }
