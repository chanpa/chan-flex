"""Persist cardio timers on active sessions."""

import sqlalchemy as sa

from alembic import op

revision = "20261214_cardio_timers"
down_revision = "20261214_cardio_results"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "workout_sessions", sa.Column("cardio_timers", sa.JSON(), nullable=True)
    )


def downgrade() -> None:
    op.drop_column("workout_sessions", "cardio_timers")
