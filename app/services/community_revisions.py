"""Saved publication facts shared by the follower preview and restart review."""

from dataclasses import dataclass
from itertools import zip_longest

from app.db.models import CommunityProgram
from app.db.models.official_program import published_positions
from app.services.cardio_targets import format_duration
from app.services.program_catalog import EXPERIENCE, GOALS


_PUBLICATION_FIELDS = {
    "display_name": "Published by",
    "goals": "Training goals",
    "experience": "Experience",
    "weekly_frequency": "Sessions per week",
}
_LISTING_PLAN_FIELDS = ("name", "description", "duration_weeks")
_PLAN_FIELDS = {
    "name": "Name",
    "description": "Description",
    "progression": "Progression",
    "duration_weeks": "Duration in weeks",
    "rest_days": "Recommended rest days",
}
_UNAVAILABLE = "Earlier revision unavailable"


def capture_revision(listing: CommunityProgram) -> dict:
    return {
        "revision": listing.revision,
        "snapshot": listing.snapshot,
        # Keep the original revision shape for readers of historical listings.
        **{key: getattr(listing, key) for key in _LISTING_PLAN_FIELDS},
        **{key: getattr(listing, key) for key in _PUBLICATION_FIELDS},
    }


def _display(key, value) -> str:
    if key == "goals":
        return ", ".join(GOALS.get(goal, goal) for goal in value) or "None"
    if key == "experience":
        return EXPERIENCE.get(value, value)
    if key == "weekly_frequency":
        return "–".join(dict.fromkeys(map(str, value))) or "None"
    return value


@dataclass(frozen=True)
class PublicationChanges:
    from_revision: int | None
    to_revision: int
    lines: list[str]
    copied_plan: dict | None

    def private_edits(self, personal: dict) -> list[str]:
        if self.copied_plan is None:
            return [_UNAVAILABLE]
        return plan_changes(self.copied_plan, personal)


def publication_changes(
    listing: CommunityProgram, revision: int | None
) -> PublicationChanges:
    prior = next(
        (row for row in listing.revisions if row.get("revision") == revision),
        None,
    )
    if prior is None:
        return PublicationChanges(revision, listing.revision, [_UNAVAILABLE], None)

    lines = []
    for key, label in _PUBLICATION_FIELDS.items():
        if key not in prior:
            lines.append(f"{label}: Earlier value unavailable")
            continue
        before = prior[key]
        after = getattr(listing, key)
        if before != after:
            lines.append(f"{label}: {_display(key, before)} → {_display(key, after)}")
    # Older snapshots can omit details saved on the same revision.
    copied = {key: prior[key] for key in _LISTING_PLAN_FIELDS if key in prior}
    copied.update(prior.get("snapshot") or {})
    lines.extend(plan_changes(copied, listing.snapshot))
    return PublicationChanges(revision, listing.revision, lines, copied)


def plan_changes(before: dict, after: dict) -> list[str]:
    lines = []
    for key, label in _PLAN_FIELDS.items():
        old, new = before.get(key), after.get(key)
        if key not in before:
            lines.append(f"{label}: Earlier value unavailable")
        elif old != new:
            if old not in (None, ""):
                lines.append(f"Removed: {label}: {old}")
            if new not in (None, ""):
                lines.append(f"Added: {label}: {new}")
    if "workouts" not in before:
        lines.append("Earlier Workout sequence unavailable")
        return lines
    for day, (old, new) in enumerate(
        zip_longest(before["workouts"], after["workouts"], fillvalue={}), 1
    ):
        lines.extend(_workout_changes(day, old, new))
    return lines


def _options(workout: dict) -> dict[tuple[int, int], dict]:
    """Compare each option independently, including its saved target units."""
    if not workout:
        return {}
    options = {}
    for position, choices in enumerate(published_positions(workout), 1):
        for index, row in enumerate(choices):
            options[position, index] = {
                "name": row["name"],
                "sets": row.get("sets"),
                "reps": row.get("reps"),
                "rest_seconds": row.get("rest_seconds"),
                "notes": row.get("notes") or "",
                "targets": row.get("targets") or {},
                "measurement_units": row.get("measurement_units") or {},
            }
    return options


def _workout_changes(day: int, before: dict, after: dict) -> list[str]:
    old, new = _options(before), _options(after)
    lines = []
    for action, workout, options, other in (
        ("Removed", before, old, new),
        ("Added", after, new, old),
    ):
        if not workout:
            continue
        title = f"{action}: Workout {day} · {workout['name']}"
        if before.get("name") != after.get("name"):
            lines.append(title)
        if workout.get("notes") and before.get("notes") != after.get("notes"):
            lines.append(f"{title} · Notes: {workout['notes']}")
        for (position, index), row in options.items():
            if row == other.get((position, index)):
                continue
            label = f"{title} · {position}"
            if index:
                label += f" alternative {index}"
            lines.append(f"{label} · {_prescription(row)}")
    return lines


def _prescription(row: dict) -> str:
    details = [row["name"]]
    if row["sets"]:
        details.append(f"{row['sets']} sets × {row['reps']} reps")
    if row["rest_seconds"] is not None:
        details.append(f"{row['rest_seconds']}s rest")
    for key, value in row["targets"].items():
        if key == "duration":
            details.append(f"duration {format_duration(value)}")
        else:
            unit = row["measurement_units"].get(key, "")
            details.append(f"{key} {value} {unit}".strip())
    if row["notes"]:
        details.append(row["notes"])
    return " · ".join(details)
