"""Add archival flag for workout exercises.

Revision ID: 20261124_archive_exercises
Revises: 20261012archive
Create Date: 2026-11-24
"""

from typing import Sequence, Union

revision: str = "20261124_archive_exercises"
down_revision: Union[str, Sequence[str], None] = "20261012archive"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # The parent revision already adds this column. This revision remains in
    # the history so databases that applied it before the histories converged
    # can continue upgrading without trying to add the column twice.
    pass


def downgrade() -> None:
    pass
