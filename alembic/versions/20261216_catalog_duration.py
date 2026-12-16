"""Store the planned duration of an Official Program."""

import sqlalchemy as sa

from alembic import op

revision = "20261216_catalog_duration"
down_revision = "20261216_official_programs"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "official_programs", sa.Column("duration_weeks", sa.Integer(), nullable=True)
    )


def downgrade() -> None:
    op.drop_column("official_programs", "duration_weeks")
