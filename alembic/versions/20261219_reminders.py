"""Private Supplementary schedules on Program placements."""

import sqlalchemy as sa
from alembic import context, op

revision = "20261219_reminders"
down_revision = "20261219_roles"


def upgrade():
    fields = {
        "reminder": sa.JSON(),
        "recommendation": sa.JSON(),
        "publication_key": sa.String(64),
    }
    existing = (
        set()
        if context.is_offline_mode()
        else {c["name"] for c in sa.inspect(op.get_bind()).get_columns("workouts")}
    )
    for name in fields.keys() - existing:
        op.add_column("workouts", sa.Column(name, fields[name], nullable=True))


def downgrade():
    for name in ("publication_key", "recommendation", "reminder"):
        op.drop_column("workouts", name)
