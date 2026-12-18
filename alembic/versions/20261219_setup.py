"""Private equipment setup for each personal Program."""

import sqlalchemy as sa

from alembic import context, op

revision = "20261219_setup"
down_revision = "20261218_free_weights"


def upgrade():
    for table, column in (
        ("programs", sa.Column("equipment_setup", sa.String(16))),
        ("workout_exercises", sa.Column("published_equipment", sa.JSON)),
    ):
        if context.is_offline_mode() or column.name not in {
            item["name"] for item in sa.inspect(op.get_bind()).get_columns(table)
        }:
            op.add_column(table, column)


def downgrade():
    op.drop_column("workout_exercises", "published_equipment")
    op.drop_column("programs", "equipment_setup")
