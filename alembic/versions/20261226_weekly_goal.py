"""Store the account's weekly session goal."""

import sqlalchemy as sa
from alembic import context, op

revision = "20261226_weekly_goal"
down_revision = "20261225_weight_step"
branch_labels = None
depends_on = None


def upgrade():
    # SQLite may have added the column before an interrupted upgrade.
    if not context.is_offline_mode() and any(
        c["name"] == "weekly_goal"
        for c in sa.inspect(op.get_bind()).get_columns("users")
    ):
        return
    op.add_column(
        "users",
        sa.Column("weekly_goal", sa.Integer, nullable=False, server_default="4"),
    )


def downgrade():
    op.drop_column("users", "weekly_goal")
