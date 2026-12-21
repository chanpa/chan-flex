"""Store preparation and optional timer cues on the account."""

import sqlalchemy as sa
from alembic import context, op

revision = "20261229_hold_preferences"
down_revision = "20261228_program_cover"
branch_labels = None
depends_on = None


def upgrade():
    existing = set()
    if not context.is_offline_mode():
        existing = {c["name"] for c in sa.inspect(op.get_bind()).get_columns("users")}
    if "hold_preparation" not in existing:
        op.add_column(
            "users",
            sa.Column(
                "hold_preparation", sa.Integer, nullable=False, server_default="3"
            ),
        )
    if "timer_cues" not in existing:
        op.add_column(
            "users",
            sa.Column(
                "timer_cues", sa.Boolean, nullable=False, server_default=sa.false()
            ),
        )


def downgrade():
    op.drop_column("users", "timer_cues")
    op.drop_column("users", "hold_preparation")
