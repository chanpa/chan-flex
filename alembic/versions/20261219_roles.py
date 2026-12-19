"""Classify Program placements and capture each session's starting role."""

import sqlalchemy as sa
from alembic import context, op

revision = "20261219_roles"
down_revision = "20261219_ratings"


def upgrade():
    for table, field, owner in (
        ("workouts", "role", "program_id"),
        ("workout_sessions", "workout_role", "program_run_id"),
    ):
        if context.is_offline_mode() or not any(
            column["name"] == field
            for column in sa.inspect(op.get_bind()).get_columns(table)
        ):
            op.add_column(table, sa.Column(field, sa.String(16), nullable=True))
        op.execute(
            f"UPDATE {table} SET {field} = 'regular' "
            f"WHERE {owner} IS NOT NULL AND {field} IS NULL"
        )


def downgrade():
    op.drop_column("workout_sessions", "workout_role")
    op.drop_column("workouts", "role")
