"""Provision the four account-independent Official Programs."""

import json
from dataclasses import asdict

import sqlalchemy as sa

from alembic import op
from app.official_program_templates_v1 import PROGRAMS, PROGRESSION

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
    )
    for template in PROGRAMS:
        # Render the built-in JSON as a quoted literal so offline upgrades work
        # on both SQLite and PostgreSQL.
        op.execute(
            listings.insert().values(
                id=op.inline_literal(template.key),
                name=op.inline_literal(template.name),
                description=op.inline_literal(template.description),
                progression=op.inline_literal(PROGRESSION[template.key]),
                workouts=op.inline_literal(
                    json.dumps([asdict(workout) for workout in template.workouts])
                ),
            )
        )


def downgrade() -> None:
    op.drop_table("official_programs")
