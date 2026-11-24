"""preserve workout exercises used by session history

Revision ID: 20261012archive
Revises: 4641d4187df7
Create Date: 2026-10-12
"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op


revision: str = "20261012archive"
down_revision: Union[str, Sequence[str], None] = "4641d4187df7"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.batch_alter_table("workout_exercises", schema=None) as batch_op:
        batch_op.add_column(
            sa.Column(
                "is_archived",
                sa.Boolean(),
                nullable=False,
                server_default=sa.false(),
            )
        )


def downgrade() -> None:
    with op.batch_alter_table("workout_exercises", schema=None) as batch_op:
        batch_op.drop_column("is_archived")
