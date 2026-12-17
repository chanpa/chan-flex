"""Preserve local pause dates and elapsed days on Program Runs."""

import sqlalchemy as sa
from alembic import op

revision = "20261217_run_pauses"
down_revision = "20261217_pending_choices"


def upgrade():
    op.add_column("program_runs", sa.Column("paused_on", sa.Date()))
    op.add_column(
        "program_runs",
        sa.Column("paused_days", sa.Integer(), nullable=False, server_default="0"),
    )


def downgrade():
    op.drop_column("program_runs", "paused_days")
    op.drop_column("program_runs", "paused_on")
