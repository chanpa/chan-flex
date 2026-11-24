"""Add archival flag for workout exercises.

Revision ID: 20261124_archive_exercises
Revises: 4641d4187df7
Create Date: 2026-11-24
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "20261124_archive_exercises"
down_revision: Union[str, Sequence[str], None] = "4641d4187df7"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "workout_exercises",
        sa.Column(
            "is_archived",
            sa.Boolean(),
            server_default=sa.false(),
            nullable=False,
        ),
    )


def downgrade() -> None:
    op.drop_column("workout_exercises", "is_archived")
