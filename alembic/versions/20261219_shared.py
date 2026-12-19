"""Preserve all existing public contributions and isolate private names."""

import sqlalchemy as sa

from alembic import context, op

revision = "20261219_shared"
down_revision = "20261219_setup"


def upgrade():
    if not context.is_offline_mode() and "is_shared" in {
        c["name"] for c in sa.inspect(op.get_bind()).get_columns("exercises")
    }:
        return
    with op.batch_alter_table(
        "exercises", naming_convention={"uq": "exercises_name_key"}
    ) as batch:
        batch.add_column(
            sa.Column("is_shared", sa.Boolean, nullable=False, server_default=sa.true())
        )
        batch.drop_constraint("exercises_name_key", type_="unique")
        batch.create_unique_constraint("uq_exercise_visibility", ["name", "is_shared"])


def downgrade():
    with op.batch_alter_table("exercises") as batch:
        batch.drop_constraint("uq_exercise_visibility", type_="unique")
        batch.create_unique_constraint("exercises_name_key", ["name"])
        batch.drop_column("is_shared")
