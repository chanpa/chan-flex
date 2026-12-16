"""Store private bookmarks by person and catalog listing."""

import sqlalchemy as sa

from alembic import op

revision = "20261216_saved_programs"
down_revision = "20261216_catalog_duration"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "saved_programs",
        sa.Column("user_id", sa.String(36), nullable=False),
        sa.Column("listing_id", sa.String(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["listing_id"], ["official_programs.id"]),
        sa.PrimaryKeyConstraint("user_id", "listing_id"),
    )


def downgrade() -> None:
    op.drop_table("saved_programs")
