import hashlib
import json
from difflib import ndiff

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import CommunityProgram, Program
from app.db.models.official_program import published_positions
from app.db.models.program import WEEKDAYS
from app.services.cardio_targets import format_duration
from app.services.community_publication import snapshot_program


def _lines(plan: dict) -> list[str]:
    lines = [
        f"{key.replace('_', ' ').capitalize()}: {plan[key]}"
        for key in ("name", "description", "progression", "duration_weeks", "rest_days")
        if plan.get(key)
    ]
    for day, workout in enumerate(plan["workouts"], 1):
        title = f"Workout {day} · {workout['name']}"
        lines.append(title)
        if workout.get("notes"):
            lines.append(f"{title} · Notes: {workout['notes']}")
        for position, options in enumerate(published_positions(workout), 1):
            for index, row in enumerate(options):
                label = f"{title} · {position}"
                if index:
                    label += f" alternative {index}"
                details = [label, row["name"]]
                if row.get("sets"):
                    details.append(f"{row['sets']} sets × {row['reps']} reps")
                if row.get("rest_seconds") is not None:
                    details.append(f"{row['rest_seconds']}s rest")
                for key, value in (row.get("targets") or {}).items():
                    if key == "duration":
                        details.append(f"duration {format_duration(value)}")
                        continue
                    unit = (row.get("measurement_units") or {}).get(key, "")
                    details.append(f"{key} {value} {unit}".strip())
                if row.get("notes"):
                    details.append(row["notes"])
                lines.append(" · ".join(details))
    return lines


def _changes(before: list[str], after: list[str]) -> list[str]:
    return [
        ("Added: " if line.startswith("+") else "Removed: ") + line[2:]
        for line in ndiff(before, after)
        if line.startswith(("+", "-"))
    ]


async def restart_review(db: AsyncSession, program: Program, ended_run: str | None):
    listing = await db.scalar(
        select(CommunityProgram)
        .where(
            CommunityProgram.id == program.source_community_id,
            CommunityProgram.withdrawn.is_(False),
        )
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    if not listing or listing.revision == program.source_revision:
        return None
    prior = next(
        (
            row
            for row in listing.revisions
            if row["revision"] == program.source_revision
        ),
        None,
    )
    personal = snapshot_program(program)
    schedule = program.schedule or {}
    names = {workout.id: workout.name for workout in program.workouts}
    assignments = [
        f"{day} · {names.get(schedule[day], 'Unavailable Workout')}"
        for day in WEEKDAYS
        if day in schedule
    ]
    payload = [
        program.id,
        ended_run,
        program.source_revision,
        personal,
        schedule,
        assignments,
        listing.revision,
        listing.snapshot,
    ]
    copied = _lines(prior["snapshot"]) if prior else []
    published_changes = []
    if prior:
        for key, label in (
            ("goals", "Goals"),
            ("experience", "Experience"),
            ("weekly_frequency", "Sessions per week"),
        ):
            before = prior.get(key)
            after = getattr(listing, key)
            if before and before != after:

                def display(value):
                    return (
                        " – ".join(map(str, value))
                        if isinstance(value, list)
                        else value
                    )

                published_changes.append(
                    f"{label}: {display(before)} → {display(after)}"
                )

    current = _lines(personal)
    latest = _lines(listing.snapshot)
    return {
        "listing": listing,
        "assignments": assignments,
        "review": hashlib.sha256(
            json.dumps(payload, sort_keys=True).encode()
        ).hexdigest(),
        "sections": [
            (
                "Published changes since revision " + str(program.source_revision),
                published_changes + _changes(copied, latest)
                if prior
                else ["Earlier revision unavailable"],
            ),
            (
                "Your private edits",
                _changes(copied, current)
                if prior
                else ["Earlier revision unavailable"],
            ),
            ("What adopting would change in your plan", _changes(current, latest)),
        ],
    }
