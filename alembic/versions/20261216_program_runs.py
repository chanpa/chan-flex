"""Preserve personal Programs and their initial Run history."""

import sqlalchemy as sa
from alembic import op

revision = "20261216_program_runs"
down_revision = "20261214_cardio_timers"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "program_runs",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column(
            "program_id",
            sa.String(length=36),
            sa.ForeignKey("programs.id", ondelete="CASCADE"),
            nullable=False,
            unique=True,
        ),
        sa.Column("started_on", sa.DateTime(), nullable=True),
        sa.Column("provisional_started_at", sa.DateTime(), nullable=True),
    )
    with op.batch_alter_table("workout_sessions") as batch:
        batch.add_column(
            sa.Column("program_run_id", sa.String(length=36), nullable=True)
        )
        batch.create_foreign_key(
            "fk_workout_sessions_program_run_id",
            "program_runs",
            ["program_run_id"],
            ["id"],
        )

    op.execute(
        """
        INSERT INTO program_runs (id, program_id, started_on, provisional_started_at)
        SELECT p.id, p.id,
            (SELECT s.started_at FROM workout_sessions s
             JOIN workouts w ON w.id = s.workout_id
             WHERE w.program_id = p.id AND s.finished_at IS NOT NULL
             ORDER BY s.finished_at, s.started_at, s.id LIMIT 1),
            CASE WHEN NOT EXISTS (
                SELECT 1 FROM workout_sessions sf JOIN workouts wf ON wf.id = sf.workout_id
                WHERE wf.program_id = p.id AND sf.finished_at IS NOT NULL
            ) THEN (
                SELECT MIN(sa.started_at) FROM workout_sessions sa
                JOIN workouts wa ON wa.id = sa.workout_id
                WHERE wa.program_id = p.id AND sa.finished_at IS NULL
            ) ELSE NULL END
        FROM programs p
        WHERE EXISTS (
            SELECT 1 FROM workout_sessions sx JOIN workouts wx ON wx.id = sx.workout_id
            WHERE wx.program_id = p.id
        )
        """
    )
    op.execute(
        """
        UPDATE workout_sessions SET program_run_id = (
            SELECT r.id FROM program_runs r
            JOIN workouts w ON w.program_id = r.program_id
            WHERE w.id = workout_sessions.workout_id
        )
        WHERE EXISTS (
            SELECT 1 FROM workouts w JOIN program_runs r ON r.program_id = w.program_id
            WHERE w.id = workout_sessions.workout_id
        )
        """
    )


def downgrade() -> None:
    with op.batch_alter_table("workout_sessions") as batch:
        batch.drop_constraint("fk_workout_sessions_program_run_id", type_="foreignkey")
        batch.drop_column("program_run_id")
    op.drop_table("program_runs")
