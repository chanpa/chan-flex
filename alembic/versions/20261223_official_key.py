"""Bind previously shipped movements before relaxing legacy shared names."""

import json
import re
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

import sqlalchemy as sa
from alembic import context, op
from app.isometric_exercises_v1 import HOLDS

revision = "20261223_official_key"
down_revision = "20261222_workout_names"


def legacy_catalog():
    # The original labels were the keys. Use the same frozen inputs as the
    # published choices, including the subsequent switch to timed Planks.
    path = Path(__file__).parents[1] / "identity_v1.json"
    seeds = json.loads(path.read_text(encoding="utf-8"))["seeds"]
    originals = {}
    for key in ("Plank", "Side Plank"):
        originals[seeds[key]["id"]] = seeds[key]
        seeds[key] = {**seeds[key], "measurements": ["seconds"]}
    for hold in HOLDS:
        seeds[hold.name] = {
            "exercise_type": "strength",
            "equipment": hold.equipment.value,
            "activity_type": None,
            "measurements": ["seconds"],
        }
    return seeds, originals


def compatible(row, seed, replacement=None):
    selected = row.supported_measurements
    return (
        row.exercise_type.lower() == seed["exercise_type"]
        and (row.equipment.lower() if row.equipment else None) == seed["equipment"]
        and (row.activity_type.lower() if row.activity_type else None)
        == seed["activity_type"]
        and (
            row.strength_unit == "reps"
            if row.activity_type
            else [row.strength_unit] == seed["measurements"]
        )
        and (
            selected is None
            or isinstance(selected, list)
            and all(m in seed["measurements"] for m in selected)
        )
        and row.timed_replacement_id == replacement
    )


def reserved_id(key):
    version = "v2" if key in ("Plank", "Side Plank") else "v1"
    return str(uuid5(NAMESPACE_URL, f"chan-flex/exercises/{version}/{key}"))


def bindings(db):
    catalog, originals = legacy_catalog()
    required_holds = {}
    reserved = {reserved_id(key): key for key in catalog}
    labels = {
        label.casefold(): key for key in catalog for label in (key, f"{key} (Official)")
    }
    found = {}
    rows = db.execute(
        sa.text("""
        SELECT id, name, is_archived, created_by, is_shared, source_id, public_author,
               exercise_type, equipment, activity_type, strength_unit, timed_replacement_id, supported_measurements
        FROM exercises
    """).columns(supported_measurements=sa.JSON)
    )
    for row in rows:
        claimed = reserved.get(row.id)
        key = labels.get(row.name.casefold())
        owned = (
            row.is_shared
            and row.created_by is None
            and row.source_id is None
            and row.public_author is None
        )
        if original := originals.get(row.id):
            movement = original["name"]
            replacement = reserved_id(movement)
            # The strength migration numbered legacy labels when already occupied.
            if not (
                owned
                and row.is_archived
                and re.fullmatch(rf"{movement} \(legacy reps\)(?: [0-9]+)?", row.name)
                and compatible(row, original, replacement)
            ):
                raise RuntimeError(
                    f"Reserved rep Exercise {movement!r} conflicts with {row.id} ({row.name}). "
                    f"Verify ownership, archived rep movement and timed replacement {replacement} before retry."
                )
            required_holds[movement] = row.id
            continue
        if not claimed and (not key or not owned):
            continue
        if not owned or (claimed and claimed != key):
            raise RuntimeError(
                f"Reserved Official Exercise {claimed!r} conflicts with {row.id} ({row.name}). Verify ownership and movement before retry."
            )
        if not compatible(row, catalog[key]):
            raise RuntimeError(
                f"Incompatible Official Exercise {key!r} at {row.id}. Verify type, activity, equipment and measurement before retry."
            )
        if key in found:
            raise RuntimeError(
                f"Ambiguous Official Exercise {key!r} at {found[key]} and {row.id}. Verify names and ownership before retry."
            )
        found[key] = row.id
    for movement, original_id in required_holds.items():
        if found.get(movement) != reserved_id(movement):
            raise RuntimeError(
                f"Missing timed replacement {reserved_id(movement)} for {movement!r} at {original_id}. "
                "Restore the original timed replacement before retry."
            )
    return found


def upgrade():
    db = op.get_bind()
    if context.is_offline_mode():
        # A SQL script cannot verify legacy provenance. Only allow empty installs.
        op.execute(
            "CREATE TEMPORARY TABLE require_online_identity_upgrade (n INTEGER CHECK (n=0))"
        )
        op.execute(
            "INSERT INTO require_online_identity_upgrade SELECT 1 FROM exercises LIMIT 1"
        )
        op.execute("DROP TABLE require_online_identity_upgrade")
        matches = {}
    else:
        if "official_key" in {
            c["name"] for c in sa.inspect(db).get_columns("exercises")
        }:
            return
        # Start SQLite's write transaction before reading candidates or changing DDL.
        db.execute(sa.text("UPDATE exercises SET name=name WHERE 1=0"))
        matches = bindings(db)
    op.add_column("exercises", sa.Column("official_key", sa.Text))
    op.create_index("uq_official_key", "exercises", ["official_key"], unique=True)
    op.drop_index("uq_shared_name", table_name="exercises")
    if matches:
        db.execute(
            sa.text("UPDATE exercises SET official_key=:key, name=:name WHERE id=:id"),
            [
                {"key": key, "name": key, "id": identity}
                for key, identity in matches.items()
            ],
        )


def downgrade():
    db = op.get_bind()
    if db.scalar(
        sa.text(
            "SELECT 1 FROM exercises WHERE is_shared AND source_id IS NULL GROUP BY name HAVING count(*) > 1"
        )
    ):
        raise RuntimeError(
            "Cannot downgrade with Community Exercises sharing Official names. Restore a backup."
        )
    db.execute(sa.text("UPDATE exercises SET name=name WHERE 1=0"))
    condition = sa.text("is_shared AND source_id IS NULL")
    op.create_index(
        "uq_shared_name",
        "exercises",
        ["name"],
        unique=True,
        sqlite_where=condition,
        postgresql_where=condition,
    )
    op.drop_index("uq_official_key", table_name="exercises")
    op.drop_column("exercises", "official_key")
