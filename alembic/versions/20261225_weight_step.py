"""Store the account's weight increment in grams."""

import sqlalchemy as sa
from alembic import context, op

revision = "20261225_weight_step"
down_revision = "20261224_catalog_enums"
branch_labels = None
depends_on = None


def upgrade():
    # SQLite may have added the column before an interrupted upgrade.
    if not context.is_offline_mode() and any(
        c["name"] == "weight_step_grams"
        for c in sa.inspect(op.get_bind()).get_columns("users")
    ):
        return
    op.add_column(
        "users",
        sa.Column(
            "weight_step_grams", sa.Integer, nullable=False, server_default="2500"
        ),
    )


def downgrade():
    op.drop_column("users", "weight_step_grams")
