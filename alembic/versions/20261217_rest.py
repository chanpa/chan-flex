"""Personal rest recommendations."""

from alembic import op
import sqlalchemy as sa

revision = "20261217_rest"
down_revision = "20261217_schedule"


def upgrade():
    op.add_column("programs", sa.Column("rest_days", sa.Integer(), nullable=True))


def downgrade():
    op.drop_column("programs", "rest_days")
