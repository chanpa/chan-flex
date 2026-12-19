"""Private discomfort ratings per session occurrence."""

import sqlalchemy as sa
from alembic import context, op

revision = "20261219_ratings"
down_revision = "20261219_strength"


def upgrade():
    if not context.is_offline_mode() and any(
        column["name"] == "discomfort"
        for column in sa.inspect(op.get_bind()).get_columns("workout_sessions")
    ):
        return
    op.add_column("workout_sessions", sa.Column("discomfort", sa.JSON(), nullable=True))


def downgrade():
    op.drop_column("workout_sessions", "discomfort")
