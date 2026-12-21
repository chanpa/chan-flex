"""Store the optional Workout cover."""

import sqlalchemy as sa
from alembic import context, op

revision = "20261227_workout_cover"
down_revision = "20261226_weekly_goal"
branch_labels = None
depends_on = None


def upgrade():
    # SQLite may have added the column before an interrupted upgrade.
    if not context.is_offline_mode() and any(
        c["name"] == "cover" for c in sa.inspect(op.get_bind()).get_columns("workouts")
    ):
        return
    op.add_column(
        "workouts",
        sa.Column("cover", sa.Integer, nullable=True),
    )


def downgrade():
    op.drop_column("workouts", "cover")
