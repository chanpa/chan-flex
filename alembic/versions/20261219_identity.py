"""Bind legacy published choices once. Never retry an uncertain name."""

import hashlib
import json
from collections import defaultdict
from pathlib import Path

import sqlalchemy as sa
from sqlalchemy import column, select, table

from alembic import context, op

revision = "20261219_identity"
down_revision = "20261219_shared"

# Frozen input includes the seed IDs and reviewed fields before later catalog edits.
CATALOG = Path(__file__).parents[1] / "identity_v1.json"
EQUIPMENT = {
    "barbell",
    "dumbbell",
    "machine",
    "cable",
    "kettlebell",
    "bodyweight",
    "resistance_band",
    "other",
}
RECORDING_UNITS = {
    "hh:mm:ss",
    "m",
    "km",
    "bpm",
    "kcal",
    "%",
    "level",
    "W",
    "floors",
    "jumps",
}
EXERCISES = table(
    "exercises",
    *(
        column(key)
        for key in (
            "id",
            "name",
            "instructions",
            "description",
            "video_url",
            "exercise_type",
            "category",
            "equipment",
            "activity_type",
            "created_by",
            "is_shared",
        )
    ),
    column("requirements", sa.JSON),
    column("supported_measurements", sa.JSON),
)
MUSCLES = table(
    "exercise_muscles", column("exercise_id"), column("muscle"), column("role")
)
PROGRAMS = table(
    "programs", column("id"), column("source_listing_id"), column("source_community_id")
)
WORKOUTS = table("workouts", column("id"), column("program_id"))
COPIES = table(
    "workout_exercises",
    column("id"),
    column("exercise_id"),
    column("workout_id"),
    column("published_equipment", sa.JSON),
)


def _details(row, muscles, rules):
    details = {
        key: row[key]
        for key in (
            "id",
            "name",
            "instructions",
            "description",
            "video_url",
            "requirements",
        )
    }
    for key in ("exercise_type", "activity_type", "equipment", "category"):
        details[key] = row[key].lower() if row[key] else None
    activity = details["activity_type"]
    units = rules.get(activity, {})
    if activity == "other":
        selected = {"duration", *(row["supported_measurements"] or [])}
        units = {key: value for key, value in units.items() if key in selected}
    if not activity and details["exercise_type"] == "cardio":
        units = {"duration": "hh:mm:ss"}
    details.update(units=units, measurements=list(units) or ["reps"], muscles=muscles)
    return _stamp(details)


def _stamp(details):
    details["revision"] = hashlib.sha256(
        json.dumps(details, sort_keys=True).encode()
    ).hexdigest()
    return details


def upgrade():
    if context.is_offline_mode():
        return
    db = op.get_bind()
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    muscles = defaultdict(dict)
    for row in db.execute(select(MUSCLES)):
        muscle = row.muscle.lower()
        muscles[row.exercise_id][
            "hipflexors" if muscle == "hip_flexors" else muscle
        ] = row.role.lower()

    shared = defaultdict(list)
    by_id = {}
    for row in db.execute(select(EXERCISES).where(EXERCISES.c.is_shared)).mappings():
        details = _details(row, muscles[row["id"]], catalog["rules"])
        by_id[row["id"]] = details
        shared[row["name"].casefold()].append((row["created_by"], details))

    for name, field in (
        ("official_programs", "workouts"),
        ("community_programs", "snapshot"),
    ):
        listings = table(
            name, column("id"), column(field, sa.JSON), column("revisions", sa.JSON)
        )
        seeds = catalog["seeds"] if field == "workouts" else None
        for row in db.execute(select(listings)).mappings():
            data = row[field]
            bind_options(data if seeds else data["workouts"], shared, seeds)
            for prior in row["revisions"]:
                bind_options(
                    prior.get("snapshot", {}).get("workouts", []), shared, seeds
                )
            db.execute(
                listings.update()
                .where(listings.c.id == row["id"])
                .values({field: data, "revisions": row["revisions"]})
            )

    followed = (
        select(WORKOUTS.c.id)
        .join(PROGRAMS, PROGRAMS.c.id == WORKOUTS.c.program_id)
        .where(
            PROGRAMS.c.source_listing_id.is_not(None)
            | PROGRAMS.c.source_community_id.is_not(None)
        )
    )
    copies = select(COPIES).where(
        COPIES.c.published_equipment.is_not(None) | COPIES.c.workout_id.in_(followed)
    )
    for item in db.execute(copies):
        # Copies predating equipment setup have no verified requirements.
        equipment = item.published_equipment or {"requirements": None}
        if item.exercise_id in by_id and not equipment.get("exercise"):
            db.execute(
                COPIES.update()
                .where(COPIES.c.id == item.id)
                .values(
                    published_equipment={
                        **equipment,
                        "exercise": by_id[item.exercise_id],
                    }
                )
            )


def _resolve(name, shared, seeds):
    matches = shared[name.casefold()]
    if seeds is None:
        return matches[0][1] if len(matches) == 1 else None
    seed = seeds.get(name)
    if not seed:
        return None
    candidates = [
        details
        for creator, details in matches + shared[f"{name} (Official)".casefold()]
        if creator is None
        and all(
            details[key] == seed[key]
            for key in ("exercise_type", "activity_type", "measurements", "equipment")
        )
    ]
    if not candidates:
        return seed
    return candidates[0] if len(candidates) == 1 else None


def bind_options(workouts, shared, seeds):
    for workout in workouts:
        for first in workout["exercises"]:
            for option in [first, *first.get("alternatives", [])]:
                if "exercise" in option or option.get("unresolved"):
                    continue
                details = _resolve(option["name"], shared, seeds)
                if (
                    not details
                    or option.get("equipment") is not None
                    and option["equipment"] not in EQUIPMENT
                    or (
                        option.get("equipment")
                        and details["equipment"]
                        and option["equipment"] != details["equipment"]
                    )
                    or (
                        option.get("activity_type")
                        and option["activity_type"] != details["activity_type"]
                    )
                    or not set(option.get("targets") or {}).issubset(
                        details["measurements"]
                    )
                    or any(
                        unit in RECORDING_UNITS and unit != details["units"].get(key)
                        for key, unit in (option.get("measurement_units") or {}).items()
                    )
                ):
                    option["unresolved"] = True
                    continue
                reviewed = details.copy()
                reviewed.pop("revision")
                reviewed["name"] = option["name"]
                if option.get("equipment"):
                    reviewed["equipment"] = option["equipment"]
                option["exercise"] = _stamp(reviewed)


def downgrade():
    # Earlier readers ignore the additive snapshot fields.
    pass
