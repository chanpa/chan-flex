"""Add three approachable Official Programs to the catalog."""

import json
from dataclasses import asdict

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql, sqlite

from alembic import op
from app.official_program_templates_v1 import PROGRAMS
from app.published_equipment_v1 import PUBLISHED_EQUIPMENT

revision = "20261216_chill_official_programs"
down_revision = "20261216_follow_programs"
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
    added_ids = {"everyday-strength", "walk-and-build", "core-and-balance"}
    for template in PROGRAMS:
        if template.key not in added_ids:
            continue
        workouts = [asdict(workout) for workout in template.workouts]
        for workout in workouts:
            workout["exercises"] = [
                {key: value for key, value in occurrence.items() if value is not None}
                for occurrence in workout["exercises"]
            ]
            for occurrence in workout["exercises"]:
                occurrence["equipment"] = PUBLISHED_EQUIPMENT[occurrence["name"]]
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
    # Keep catalog entries so existing followed copies retain their source link.
    pass
