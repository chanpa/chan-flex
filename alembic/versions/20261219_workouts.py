"""Keep placements intact and allow user-owned Library Workouts."""

import sqlalchemy as sa

from alembic import op

revision = "20261219_workouts"
down_revision = "20261219_sharing"


def upgrade():
    schema = sa.inspect(op.get_bind())
    if not any(c["name"] == "library_user_id" for c in schema.get_columns("workouts")):
        with op.batch_alter_table("workouts") as batch:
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
    if not any(
        c["name"] == "workout_name" for c in schema.get_columns("workout_sessions")
    ):
        op.add_column("workout_sessions", sa.Column("workout_name", sa.String(100)))
    op.execute(
        "UPDATE workout_sessions SET workout_name = (SELECT name FROM workouts WHERE id = workout_sessions.workout_id) WHERE workout_name IS NULL"
    )
    if not any(
        c["name"] == "source_option_id" for c in schema.get_columns("workout_exercises")
    ):
        op.add_column("workout_exercises", sa.Column("source_option_id", sa.String(36)))


def downgrade():
    if op.get_bind().scalar(
        sa.text("SELECT COUNT(*) FROM workouts WHERE program_id IS NULL")
    ):
        raise RuntimeError("Cannot downgrade while Library Workouts exist.")
    op.drop_column("workout_sessions", "workout_name")
    op.drop_column("workout_exercises", "source_option_id")
    with op.batch_alter_table("workouts") as batch:
        batch.drop_constraint("ck_workout_owner", type_="check")
        batch.drop_constraint("fk_library_user", type_="foreignkey")
        batch.drop_column("library_user_id")
        batch.drop_column("source_workout_id")
        batch.drop_column("source_revision")
        batch.alter_column("program_id", existing_type=sa.String(36), nullable=False)
