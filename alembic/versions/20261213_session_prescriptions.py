"""Persist each Workout Session's starting prescription."""

import sqlalchemy as sa
from alembic import op

revision = "20261213_session_prescriptions"
down_revision = "20261209_session_exercise_order"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "workout_sessions",
        sa.Column("prescription", sa.JSON(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("workout_sessions", "prescription")
