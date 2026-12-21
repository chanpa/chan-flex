"""Saved publication facts shared by the follower preview and restart review."""

from dataclasses import dataclass
from itertools import zip_longest

from app.db.models import CommunityProgram
from app.services.program_catalog import EXPERIENCE, GOALS, CatalogListing
from app.services.published_workouts import (
    PublishedOption,
    PublishedWorkout,
    published_workouts,
)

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
    listing: CatalogListing, revision: int | None
) -> PublicationChanges:
    prior = next(
        (row for row in listing.revisions if row.get("revision") == revision),
        None,
    )
    if prior is None:
        return PublicationChanges(revision, listing.revision, [_UNAVAILABLE], None)

    lines = []
    fields = _PUBLICATION_FIELDS if listing.community else {}
    for key, label in fields.items():
        if key not in prior:
            lines.append(f"{label}: Earlier value unavailable")
            continue
        before = prior[key]
        after = listing.author if key == "display_name" else getattr(listing, key)
        if key == "weekly_frequency" and after is None:
            after = []
        if isinstance(after, tuple):
            after = list(after)
        if before != after:
            lines.append(f"{label}: {_display(key, before)} → {_display(key, after)}")
    # Older snapshots can omit details saved on the same revision.
    copied = {key: prior[key] for key in _LISTING_PLAN_FIELDS if key in prior}
    copied.update(prior.get("snapshot") or {})
    lines.extend(plan_changes(copied, listing.snapshot))
    return PublicationChanges(revision, listing.revision, lines, copied)


def plan_changes(before: dict, after: dict) -> list[str]:
    lines = []
    if (before.get("cover") or 0) != (after.get("cover") or 0):
        lines.append(
            f"Cover: {(before.get('cover') or 0) + 1} → {(after.get('cover') or 0) + 1}"
        )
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
        zip_longest(published_workouts(before), published_workouts(after)), 1
    ):
        lines.extend(_workout_changes(day, old, new))
    return lines


def _workout_changes(
    day: int, before: PublishedWorkout | None, after: PublishedWorkout | None
) -> list[str]:
    old = before.options() if before else {}
    new = after.options() if after else {}
    renamed = not before or not after or before.name != after.name
    notes_changed = not before or not after or before.notes != after.notes
    lines = []
    for action, workout, options, other in (
        ("Removed", before, old, new),
        ("Added", after, new, old),
    ):
        if not workout:
            continue
        title = f"{action}: Workout {day} · {workout.name}"
        if (before and after and before.role != after.role) or (
            renamed and workout.role == "supplementary"
        ):
            lines.append(f"{title} · {workout.role.title()}")
        elif renamed:
            lines.append(title)
        if workout.role == "supplementary" and (
            not before or not after or before.recommended_rule != after.recommended_rule
        ):
            lines.append(f"{title} · {workout.recommendation_label}")
        if workout.notes and notes_changed:
            lines.append(f"{title} · Notes: {workout.notes}")
        for (position, index), row in options.items():
            previous = other.get((position, index))
            if row.same_prescription(previous):
                continue
            label = f"{title} · {position}"
            if index:
                label += f" alternative {index}"
            prescription = _prescription(row, previous)
            if (
                action == "Added"
                and previous
                and prescription == _prescription(previous, row)
            ):
                prescription += " · Different Exercise revision"
            lines.append(f"{label} · {prescription}")
    return lines


def _prescription(row: PublishedOption, previous: PublishedOption | None) -> str:
    details = [row.name]
    if row.exercise and row.exercise.get("author"):
        details.append(f"By {row.exercise['author']}")
    if row.sets:
        value = f"{row.seconds} seconds" if row.seconds else f"{row.reps} reps"
        details.append(f"{row.sets} sets × {value}")
        details.append(row.side.title())
        if row.load_kg is not None:
            details.append(f"{row.load_kg} kg")
    if row.rest_seconds is not None:
        details.append(f"{row.rest_seconds}s rest")
    details.extend(row.cardio_targets)
    if row.notes:
        details.append(row.notes)
    if previous and row.requirements != previous.requirements:
        details.append(row.requirements_label)
    prior = previous.exercise if previous else None
    instructions = row.exercise and row.exercise["instructions"]
    if instructions and (not prior or instructions != prior["instructions"]):
        details.append(instructions)
    if row.exercise and prior:
        for field, label in (
            ("description", "Description"),
            ("video_url", "Video"),
            ("exercise_type", "Type"),
            ("category", "Category"),
            ("activity_type", "Activity"),
            ("equipment", "Equipment"),
            ("measurements", "Measurements"),
            ("units", "Units"),
            ("muscles", "Muscles"),
        ):
            value = row.exercise[field]
            if value == prior[field]:
                continue
            if isinstance(value, dict):
                value = ", ".join(f"{key} ({item})" for key, item in value.items())
            elif isinstance(value, list):
                value = ", ".join(value)
            details.append(f"{label}: {value or 'None'}")
    return " · ".join(details)
