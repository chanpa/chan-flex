"""Store the optional Program cover."""

import sqlalchemy as sa
from alembic import context, op

revision = "20261228_program_cover"
down_revision = "20261227_workout_cover"
branch_labels = None
depends_on = None


def upgrade():
    existing = set()
    if not context.is_offline_mode():
        existing = {
            c["name"] for c in sa.inspect(op.get_bind()).get_columns("programs")
        }
    for name, kind in (("cover", sa.Integer), ("template_origin", sa.JSON)):
        if name not in existing:
            op.add_column("programs", sa.Column(name, kind, nullable=True))


def downgrade():
    op.drop_column("programs", "template_origin")
    op.drop_column("programs", "cover")
