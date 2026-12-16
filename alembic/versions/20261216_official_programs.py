"""Provision the four account-independent Official Programs."""

import json
from dataclasses import asdict

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql, sqlite

from alembic import op
from app.official_program_templates_v1 import PROGRAMS

revision = "20261216_official_programs"
down_revision = "20261214_cardio_timers"
branch_labels = None
depends_on = None


def upgrade() -> None:
    listings = op.create_table(
        "official_programs",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("description", sa.String(), nullable=False),
        sa.Column("progression", sa.String(), nullable=False),
        sa.Column("workouts", sa.JSON(), nullable=False),
        if_not_exists=True,
    )
    # SQLite can leave the table behind if an upgrade stops before stamping.
    insert = (
        sqlite.insert
        if op.get_context().dialect.name == "sqlite"
        else postgresql.insert
    )
    for template in PROGRAMS:
        # Render the built-in JSON as a quoted literal so offline upgrades work
        # on both SQLite and PostgreSQL.
        op.execute(
            insert(listings)
            .values(
                id=op.inline_literal(template.key),
                name=op.inline_literal(template.name),
                description=op.inline_literal(template.description),
                progression=op.inline_literal(template.progression),
                workouts=op.inline_literal(
                    json.dumps([asdict(workout) for workout in template.workouts])
                ),
            )
            .on_conflict_do_nothing(index_elements=["id"])
        )


def downgrade() -> None:
    op.drop_table("official_programs")
