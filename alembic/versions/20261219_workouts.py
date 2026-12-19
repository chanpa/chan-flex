"""Keep placements intact and allow user-owned Library Workouts."""

import sqlalchemy as sa

from alembic import context, op

revision = "20261219_workouts"
down_revision = "20261219_sharing"


def _missing(table, column):
    return context.is_offline_mode() or column not in {
        c["name"] for c in sa.inspect(op.get_bind()).get_columns(table)
    }


def _workouts(*, library):
    # SQLite batch changes need the existing table when reflection is unavailable.
    if not context.is_offline_mode() or op.get_bind().dialect.name != "sqlite":
        return None
    table = sa.Table(
        "workouts",
        sa.MetaData(),
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column(
            "program_id", sa.String(36), sa.ForeignKey("programs.id"), nullable=library
        ),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("day_number", sa.Integer()),
        sa.Column("notes", sa.Text()),
        sa.Column(
            "is_archived", sa.Boolean(), nullable=False, server_default=sa.false()
        ),
    )
    if library:
        table.append_column(
            sa.Column(
                "library_user_id",
                sa.String(36),
                sa.ForeignKey("users.id", name="fk_library_user"),
            )
        )
        table.append_column(sa.Column("source_workout_id", sa.String(36)))
        table.append_column(sa.Column("source_revision", sa.String(64)))
        table.append_constraint(
            sa.CheckConstraint(
                "(program_id IS NULL) <> (library_user_id IS NULL)",
                name="ck_workout_owner",
            )
        )
    return table


def upgrade():
    if _missing("workouts", "library_user_id"):
        with op.batch_alter_table(
            "workouts", copy_from=_workouts(library=False)
        ) as batch:
            batch.alter_column("program_id", existing_type=sa.String(36), nullable=True)
            batch.add_column(sa.Column("library_user_id", sa.String(36)))
            batch.create_foreign_key(
                "fk_library_user", "users", ["library_user_id"], ["id"]
            )
            batch.create_check_constraint(
                "ck_workout_owner", "(program_id IS NULL) <> (library_user_id IS NULL)"
            )
            batch.add_column(sa.Column("source_workout_id", sa.String(36)))
            batch.add_column(sa.Column("source_revision", sa.String(64)))
    if _missing("workout_sessions", "workout_name"):
        op.add_column("workout_sessions", sa.Column("workout_name", sa.String(100)))
    op.execute(
        "UPDATE workout_sessions SET workout_name = (SELECT name FROM workouts WHERE id = workout_sessions.workout_id) WHERE workout_name IS NULL"
    )
    if _missing("workout_exercises", "source_option_id"):
        op.add_column("workout_exercises", sa.Column("source_option_id", sa.String(36)))


def downgrade():
    if not context.is_offline_mode() and op.get_bind().scalar(
        sa.text("SELECT COUNT(*) FROM workouts WHERE program_id IS NULL")
    ):
        raise RuntimeError("Cannot downgrade while Library Workouts exist.")
    # Offline SQL relies on the NOT NULL check before discarding history.
    with op.batch_alter_table("workouts", copy_from=_workouts(library=True)) as batch:
        batch.alter_column("program_id", existing_type=sa.String(36), nullable=False)
        batch.drop_constraint("ck_workout_owner", type_="check")
        batch.drop_constraint("fk_library_user", type_="foreignkey")
        batch.drop_column("library_user_id")
        batch.drop_column("source_workout_id")
        batch.drop_column("source_revision")
    op.drop_column("workout_sessions", "workout_name")
    op.drop_column("workout_exercises", "source_option_id")
