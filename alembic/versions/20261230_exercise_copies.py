"""Remember each private copy and the catalog revision it adopted."""

import sqlalchemy as sa
from alembic import context, op

revision = "20261230_exercise_copies"
down_revision = "20261229_hold_preferences"
branch_labels = None
depends_on = None


def upgrade():
    if not context.is_offline_mode() and sa.inspect(op.get_bind()).has_table(
        "exercise_copies"
    ):
        return
    op.create_table(
        "exercise_copies",
        sa.Column(
            "user_id", sa.String(36), sa.ForeignKey("users.id"), primary_key=True
        ),
        sa.Column(
            "listing_id", sa.String(36), sa.ForeignKey("exercises.id"), primary_key=True
        ),
        sa.Column(
            "exercise_id",
            sa.String(36),
            sa.ForeignKey("exercises.id"),
            nullable=False,
            unique=True,
        ),
        sa.Column("revision", sa.String(64), nullable=False),
    )


def downgrade():
    op.drop_table("exercise_copies")
