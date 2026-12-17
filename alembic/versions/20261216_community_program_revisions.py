"""Retain community publication revisions and withdrawal state."""

import sqlalchemy as sa
from alembic import op

revision = "20261216_community_program_revisions"
down_revision = "20261216_community_programs"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "saved_programs_new",
        sa.Column("user_id", sa.String(36), nullable=False),
        sa.Column("listing_id", sa.String(36), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("user_id", "listing_id"),
    )
    op.execute(
        "INSERT INTO saved_programs_new (user_id, listing_id) SELECT user_id, listing_id FROM saved_programs"
    )
    op.drop_table("saved_programs")
    op.rename_table("saved_programs_new", "saved_programs")
    op.add_column(
        "community_programs",
        sa.Column("revisions", sa.JSON(), nullable=False, server_default="[]"),
    )
    op.add_column(
        "community_programs",
        sa.Column("withdrawn", sa.Boolean(), nullable=False, server_default=sa.false()),
    )


def downgrade() -> None:
    op.create_table(
        "saved_programs_old",
        sa.Column("user_id", sa.String(36), nullable=False),
        sa.Column("listing_id", sa.String(36), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["listing_id"], ["official_programs.id"]),
        sa.PrimaryKeyConstraint("user_id", "listing_id"),
    )
    op.execute(
        "INSERT INTO saved_programs_old (user_id, listing_id) SELECT user_id, listing_id FROM saved_programs"
    )
    op.drop_table("saved_programs")
    op.rename_table("saved_programs_old", "saved_programs")
    op.drop_column("community_programs", "withdrawn")
    op.drop_column("community_programs", "revisions")
