"""Store cardio targets without requiring strength sets and reps."""

import sqlalchemy as sa

from alembic import op

revision = "20261214_cardio_targets"
down_revision = "20261214_exercise_types"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("workout_exercises") as batch:
        batch.add_column(sa.Column("targets", sa.JSON(), nullable=True))
        batch.alter_column("sets", existing_type=sa.Integer(), nullable=True)
        batch.alter_column("reps", existing_type=sa.Integer(), nullable=True)


def downgrade() -> None:
    if (
        op.get_bind()
        .execute(
            sa.text(
                "SELECT 1 FROM workout_exercises WHERE sets IS NULL OR reps IS NULL LIMIT 1"
            )
        )
        .first()
    ):
        raise RuntimeError("Cannot downgrade while cardio Workout Exercises exist.")
    with op.batch_alter_table("workout_exercises") as batch:
        batch.drop_column("targets")
        batch.alter_column("sets", existing_type=sa.Integer(), nullable=False)
        batch.alter_column("reps", existing_type=sa.Integer(), nullable=False)
