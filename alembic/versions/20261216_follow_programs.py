"""Track published sources and preserve closed Runs across restoration."""

import sqlalchemy as sa

from alembic import op

revision = "20261216_follow_programs"
down_revision = "20261216_saved_programs"
branch_labels = None
depends_on = None

_UNIQUE_NAME = "program_runs_program_id_key"
_NAMING = {"uq": "%(table_name)s_%(column_0_name)s_key"}


def upgrade() -> None:
    op.add_column(
        "official_programs",
        sa.Column("revision", sa.Integer(), server_default="1", nullable=False),
    )
    with op.batch_alter_table("programs") as batch:
        batch.add_column(sa.Column("progression", sa.Text()))
        batch.add_column(sa.Column("source_listing_id", sa.String()))
        batch.add_column(sa.Column("source_revision", sa.Integer()))
        batch.create_foreign_key(
            "fk_programs_source_listing_id",
            "official_programs",
            ["source_listing_id"],
            ["id"],
        )
    followed = sa.text("source_listing_id IS NOT NULL AND is_archived IS FALSE")
    op.create_index(
        "uq_programs_followed_listing",
        "programs",
        ["user_id", "source_listing_id"],
        unique=True,
        sqlite_where=followed,
        postgresql_where=followed,
    )
    op.add_column("workout_exercises", sa.Column("measurement_units", sa.JSON()))
    with op.batch_alter_table("program_runs", naming_convention=_NAMING) as batch:
        batch.drop_constraint(_UNIQUE_NAME, type_="unique")
        batch.add_column(
            sa.Column(
                "is_closed", sa.Boolean(), server_default=sa.false(), nullable=False
            )
        )
    op.execute(
        """
        UPDATE program_runs SET is_closed = TRUE
        WHERE started_on IS NOT NULL
          AND program_id IN (SELECT id FROM programs WHERE is_archived IS TRUE)
        """
    )
    open_run = sa.text("is_closed IS FALSE")
    op.create_index(
        "uq_program_runs_open",
        "program_runs",
        ["program_id"],
        unique=True,
        sqlite_where=open_run,
        postgresql_where=open_run,
    )


def downgrade() -> None:
    # The preceding schema can represent only one Run per personal Program.
    op.drop_index("uq_program_runs_open", table_name="program_runs")
    op.execute(
        """
        UPDATE workout_sessions SET program_run_id = (
            SELECT MIN(keeper.id) FROM program_runs AS keeper
            WHERE keeper.program_id = (
                SELECT original.program_id FROM program_runs AS original
                WHERE original.id = workout_sessions.program_run_id
            )
        )
        WHERE program_run_id IS NOT NULL
        """
    )
    op.execute(
        "DELETE FROM program_runs WHERE id NOT IN "
        "(SELECT MIN(id) FROM program_runs GROUP BY program_id)"
    )
    with op.batch_alter_table("program_runs", naming_convention=_NAMING) as batch:
        batch.drop_column("is_closed")
        batch.create_unique_constraint(_UNIQUE_NAME, ["program_id"])
    op.drop_column("workout_exercises", "measurement_units")
    op.drop_index("uq_programs_followed_listing", table_name="programs")
    with op.batch_alter_table("programs") as batch:
        batch.drop_constraint("fk_programs_source_listing_id", type_="foreignkey")
        batch.drop_column("source_revision")
        batch.drop_column("source_listing_id")
        batch.drop_column("progression")
    op.drop_column("official_programs", "revision")
