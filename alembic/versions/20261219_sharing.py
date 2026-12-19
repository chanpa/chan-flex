"""Keep personal publications separate from legacy and seeded Exercises."""

import sqlalchemy as sa
from alembic import context, op

revision = "20261219_sharing"
down_revision = "20261219_private"


def shared_index(condition):
    op.create_index(
        "uq_shared_name",
        "exercises",
        ["name"],
        unique=True,
        sqlite_where=sa.text(condition),
        postgresql_where=sa.text(condition),
    )


def upgrade():
    if not context.is_offline_mode() and "source_id" in {
        c["name"] for c in sa.inspect(op.get_bind()).get_columns("exercises")
    }:
        return
    op.drop_index("uq_shared_name", table_name="exercises")
    op.add_column("exercises", sa.Column("source_id", sa.String(36)))
    op.add_column("exercises", sa.Column("public_author", sa.String(100)))
    op.add_column("exercises", sa.Column("revisions", sa.JSON))
    op.create_index("uq_exercise_source", "exercises", ["source_id"], unique=True)
    shared_index("is_shared AND source_id IS NULL")

    op.create_table(
        "saved_exercises",
        sa.Column(
            "user_id", sa.String(36), sa.ForeignKey("users.id"), primary_key=True
        ),
        sa.Column(
            "exercise_id",
            sa.String(36),
            sa.ForeignKey("exercises.id"),
            primary_key=True,
        ),
    )


def downgrade():
    if context.is_offline_mode():
        raise RuntimeError(
            "Run online to check for Community Exercises before downgrade."
        )
    if op.get_bind().scalar(
        sa.text("SELECT 1 FROM exercises WHERE source_id IS NOT NULL LIMIT 1")
    ):
        raise RuntimeError(
            "Cannot downgrade with Community Exercises. Restore a pre-publication backup."
        )
    op.drop_table("saved_exercises")
    op.drop_index("uq_shared_name", table_name="exercises")
    op.drop_index("uq_exercise_source", table_name="exercises")
    with op.batch_alter_table("exercises") as batch:
        for column in ("source_id", "public_author", "revisions"):
            batch.drop_column(column)
    shared_index("is_shared")
