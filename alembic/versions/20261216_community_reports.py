"""Persist private reports against immutable publication context."""

import sqlalchemy as sa
from alembic import op

revision = "20261216_community_reports"
down_revision = "20261216_community_program_revisions"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "community_reports",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column(
            "reporter_id", sa.String(36), sa.ForeignKey("users.id"), nullable=False
        ),
        sa.Column("listing_id", sa.String(36), nullable=False),
        sa.Column("revision", sa.Integer(), nullable=False),
        sa.Column("reason", sa.Text(), nullable=False),
        sa.Column("snapshot", sa.JSON(), nullable=False),
        sa.Column(
            "submitted_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.UniqueConstraint(
            "reporter_id",
            "listing_id",
            "revision",
            name="uq_community_report_reporter_revision",
        ),
    )


def downgrade() -> None:
    op.drop_table("community_reports")
