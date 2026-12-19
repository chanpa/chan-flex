"""Scope private Exercise names to their creator and retain archived movements."""

import sqlalchemy as sa

from alembic import context, op

revision = "20261219_private"
down_revision = "20261219_identity"


def upgrade():
    if not context.is_offline_mode() and "is_archived" in {
        c["name"] for c in sa.inspect(op.get_bind()).get_columns("exercises")
    }:
        return
    with op.batch_alter_table("exercises") as batch:
        batch.add_column(
            sa.Column(
                "is_archived", sa.Boolean, nullable=False, server_default=sa.false()
            )
        )
        batch.drop_constraint("uq_exercise_visibility", type_="unique")
    for name, columns, condition in (
        ("uq_shared_name", ["name"], "is_shared"),
        ("uq_personal_name", ["created_by", "name"], "NOT is_shared"),
    ):
        op.create_index(
            name,
            "exercises",
            columns,
            unique=True,
            sqlite_where=sa.text(condition),
            postgresql_where=sa.text(condition),
        )


def downgrade():
    with op.batch_alter_table("exercises") as batch:
        batch.drop_index("uq_shared_name")
        batch.drop_index("uq_personal_name")
        batch.create_unique_constraint("uq_exercise_visibility", ["name", "is_shared"])
        batch.drop_column("is_archived")
