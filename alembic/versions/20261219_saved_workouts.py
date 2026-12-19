"""Keep Workout bookmarks separate from personal copies."""

import sqlalchemy as sa
from alembic import context, op

revision = "20261219_saved_workouts"
down_revision = "20261219_workout_listings"


def upgrade():
    if context.is_offline_mode() or "session_listing" not in {
        column["name"] for column in sa.inspect(op.get_bind()).get_columns("workouts")
    }:
        op.add_column("workouts", sa.Column("session_listing", sa.String(64)))
    if context.is_offline_mode() or not sa.inspect(op.get_bind()).has_table(
        "saved_workouts"
    ):
        op.create_table(
            "saved_workouts",
            sa.Column(
                "user_id",
                sa.String(36),
                sa.ForeignKey("users.id", ondelete="CASCADE"),
                primary_key=True,
            ),
            sa.Column(
                "listing_id",
                sa.String(36),
                sa.ForeignKey("workout_listings.id", ondelete="CASCADE"),
                primary_key=True,
            ),
        )


def downgrade():
    if not context.is_offline_mode() and op.get_bind().scalar(
        sa.text(
            "SELECT EXISTS(SELECT 1 FROM saved_workouts) OR EXISTS(SELECT 1 FROM workouts WHERE session_listing IS NOT NULL)"
        )
    ):
        raise RuntimeError("Cannot discard saved Workouts.")
    op.drop_column("workouts", "session_listing")
    op.drop_table("saved_workouts")
