"""Persist each person's display timezone."""

import sqlalchemy as sa
from alembic import op

revision = "20261213_personal_timezone"
down_revision = "20261213_session_prescriptions"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column(
            "timezone",
            sa.String(length=64),
            nullable=False,
            server_default="Europe/Helsinki",
        ),
    )


def downgrade() -> None:
    op.drop_column("users", "timezone")
