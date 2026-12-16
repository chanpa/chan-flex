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
        sa.Column("source_catalog_listing_id", sa.String(36)),
        sa.Column("source_author", sa.String(100)),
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
    with op.batch_alter_table("programs") as batch:
        batch.add_column(sa.Column("source_community_id", sa.String(36), nullable=True))
        batch.create_foreign_key(
            "fk_program_source_community",
            "community_programs",
            ["source_community_id"],
            ["id"],
        )
    op.create_index(
        "uq_programs_followed_community",
        "programs",
        ["user_id", "source_community_id"],
        unique=True,
        sqlite_where=sa.text("source_community_id IS NOT NULL AND is_archived = 0"),
        postgresql_where=sa.text(
            "source_community_id IS NOT NULL AND is_archived = false"
        ),
    )


def downgrade() -> None:
    op.drop_index("uq_programs_followed_community", table_name="programs")
    with op.batch_alter_table("programs") as batch:
        batch.drop_constraint("fk_program_source_community", type_="foreignkey")
        batch.drop_column("source_community_id")
    op.drop_table("community_programs")
