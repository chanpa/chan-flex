"""Keep a private in-progress training visit per person."""

import sqlalchemy as sa
from alembic import context, op

revision = "20261219_visits"
down_revision = "20261219_reminders"


def upgrade():
    if context.is_offline_mode() or not sa.inspect(op.get_bind()).has_table(
        "training_visits"
    ):
        op.create_table(
            "training_visits",
            sa.Column(
                "user_id",
                sa.String(36),
                sa.ForeignKey("users.id", ondelete="CASCADE"),
                primary_key=True,
            ),
            sa.Column("state", sa.JSON(), nullable=False),
        )


def downgrade():
    op.drop_table("training_visits")
