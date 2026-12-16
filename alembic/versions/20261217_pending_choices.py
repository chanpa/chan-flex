"""Capture unresolved choices for active sessions."""

import sqlalchemy as sa
from alembic import op

revision = "20261217_pending_choices"
down_revision = "20261217_alternatives"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("workout_sessions", sa.Column("pending_choices", sa.JSON()))


def downgrade():
    op.drop_column("workout_sessions", "pending_choices")
