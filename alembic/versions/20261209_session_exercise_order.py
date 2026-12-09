"""Persist Active Session exercise order."""

import sqlalchemy as sa
from alembic import op

revision = "20261209_session_exercise_order"
down_revision = "20261208_archive_plans"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "workout_sessions",
        sa.Column("exercise_order", sa.JSON(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("workout_sessions", "exercise_order")
