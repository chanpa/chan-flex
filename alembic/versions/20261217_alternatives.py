"""Preserve individual options within a Workout position."""

import sqlalchemy as sa
from alembic import op

revision = "20261217_alternatives"
down_revision = "20261216_following_paused"
branch_labels = None
depends_on = None


def _separate_ties():
    # A legacy tie is never evidence that two exercises are interchangeable.
    op.execute("""
        WITH ranked AS (
            SELECT id, row_number() OVER (
                PARTITION BY workout_id ORDER BY position, option_index, id
            ) AS new_position
            FROM workout_exercises
            WHERE NOT is_archived AND workout_id IN (
                SELECT workout_id FROM workout_exercises
                WHERE NOT is_archived
                GROUP BY workout_id, position HAVING count(*) > 1
            )
        )
        UPDATE workout_exercises
        SET position = ranked.new_position
        FROM ranked WHERE workout_exercises.id = ranked.id
    """)


def upgrade():
    op.add_column(
        "workout_exercises",
        sa.Column("option_index", sa.Integer(), nullable=False, server_default="0"),
    )
    _separate_ties()


def downgrade():
    _separate_ties()
    op.drop_column("workout_exercises", "option_index")
