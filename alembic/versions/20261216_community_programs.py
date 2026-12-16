"""Store public community publication snapshots."""

import sqlalchemy as sa
from alembic import op

revision = "20261216_community_programs"
down_revision = "20261216_follow_programs"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "community_programs",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column(
            "author_id", sa.String(36), sa.ForeignKey("users.id"), nullable=False
        ),
        sa.Column("display_name", sa.String(100), nullable=False),
        sa.Column("source_program_id", sa.String(36), sa.ForeignKey("programs.id")),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("goals", sa.JSON(), nullable=False),
        sa.Column("experience", sa.String(30), nullable=False),
        sa.Column("weekly_frequency", sa.JSON(), nullable=False),
        sa.Column("duration_weeks", sa.Integer()),
        sa.Column("revision", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("snapshot", sa.JSON(), nullable=False),
        sa.Column("saves_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("followers_count", sa.Integer(), nullable=False, server_default="0"),
    )


def downgrade() -> None:
    op.drop_table("community_programs")
