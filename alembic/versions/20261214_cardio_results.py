"""Store cardio results independently of session sets."""

import sqlalchemy as sa

from alembic import op

revision = "20261214_cardio_results"
down_revision = "20261214_cardio_targets"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "cardio_results",
        sa.Column("session_id", sa.String(36), sa.ForeignKey("workout_sessions.id")),
        sa.Column(
            "workout_exercise_id", sa.String(36), sa.ForeignKey("workout_exercises.id")
        ),
        sa.Column("duration_seconds", sa.Integer(), nullable=False),
        sa.Column("measurements", sa.JSON(), nullable=False),
        sa.Column("notes", sa.Text()),
        sa.Column("completed_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("session_id", "workout_exercise_id"),
        sa.CheckConstraint("duration_seconds > 0", name="positive_cardio_duration"),
    )
    op.create_index(
        "ix_cardio_results_workout_exercise_id",
        "cardio_results",
        ["workout_exercise_id"],
    )


def downgrade() -> None:
    op.drop_table("cardio_results")
