"""Add independent archival flags for Programs and Workouts.

Revision ID: 20261208_archive_plans
Revises: 20261124_archive_exercises
"""

import sqlalchemy as sa
from alembic import op

revision = "20261208_archive_plans"
down_revision = "20261124_archive_exercises"
branch_labels = None
depends_on = None


def upgrade() -> None:
    for table_name in ("programs", "workouts"):
        op.add_column(
            table_name,
            sa.Column(
                "is_archived", sa.Boolean(), nullable=False, server_default=sa.false()
            ),
        )


def downgrade() -> None:
    for table_name in ("workouts", "programs"):
        op.drop_column(table_name, "is_archived")
