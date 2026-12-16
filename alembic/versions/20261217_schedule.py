"""Private recurring weekday assignments."""

from alembic import op
import sqlalchemy as sa

revision = "20261217_schedule"
down_revision = "20261217_run_outcomes"


def upgrade():
    op.add_column("programs", sa.Column("schedule", sa.JSON(), nullable=True))


def downgrade():
    op.drop_column("programs", "schedule")
