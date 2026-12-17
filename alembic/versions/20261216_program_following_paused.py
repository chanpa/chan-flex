"""Allow a created Program to remain editable after stopping following."""

import sqlalchemy as sa
from alembic import op

revision = "20261216_following_paused"
down_revision = "20261216_repair_community"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "programs",
        sa.Column(
            "following_paused", sa.Boolean(), nullable=False, server_default=sa.false()
        ),
    )


def downgrade() -> None:
    op.drop_column("programs", "following_paused")
