"""Preserve explicit Run outcomes without guessing legacy archives."""

import sqlalchemy as sa
from alembic import op

revision = "20261217_run_outcomes"
down_revision = "20261217_run_pauses"


def upgrade():
    op.add_column("program_runs", sa.Column("ended_at", sa.DateTime()))
    op.add_column(
        "program_runs",
        sa.Column("completed", sa.Boolean(), nullable=False, server_default=sa.false()),
    )


def downgrade():
    op.drop_column("program_runs", "completed")
    op.drop_column("program_runs", "ended_at")
