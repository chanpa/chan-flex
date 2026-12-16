"""Add three substantial Local Developer Programs to the catalog."""

import json
from dataclasses import asdict

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql, sqlite

from alembic import op
from app.official_program_templates_v1 import PROGRAMS
from app.published_equipment_v1 import PUBLISHED_EQUIPMENT

revision = "20261216_curated_official_programs"
down_revision = (
    "20261216_chill_official_programs",
    "20261216_community_reports",
)
branch_labels = None
depends_on = None


def upgrade() -> None:
    listings = sa.table(
        "official_programs",
        sa.column("id", sa.String()),
        sa.column("name", sa.String()),
        sa.column("description", sa.String()),
        sa.column("progression", sa.String()),
        sa.column("workouts", sa.JSON()),
    )
    insert = (
        sqlite.insert
        if op.get_context().dialect.name == "sqlite"
        else postgresql.insert
    )
    keys = {
        "beginner-5x5",
        "classic-body-part-split",
        "power-hypertrophy-upper-lower",
    }
    for template in PROGRAMS:
        if template.key not in keys:
            continue
        workouts = [asdict(workout) for workout in template.workouts]
        for workout in workouts:
            workout["exercises"] = [
                {key: value for key, value in exercise.items() if value is not None}
                for exercise in workout["exercises"]
            ]
            for exercise in workout["exercises"]:
                exercise["equipment"] = PUBLISHED_EQUIPMENT[exercise["name"]]
        op.execute(
            insert(listings)
            .values(
                id=op.inline_literal(template.key),
                name=op.inline_literal(template.name),
                description=op.inline_literal(template.description),
                progression=op.inline_literal(template.progression),
                workouts=op.inline_literal(json.dumps(workouts)),
            )
            .on_conflict_do_nothing(index_elements=["id"])
        )


def downgrade() -> None:
    # Keep the listing so any existing followed copies retain their source link.
    pass
