"""Remember the one newly logged result an active session can undo."""

import sqlalchemy as sa
from alembic import context, op

revision = "20261231_session_undo"
down_revision = "20261230_exercise_copies"
branch_labels = None
depends_on = None


def upgrade():
    inspect = None if context.is_offline_mode() else sa.inspect(op.get_bind())
    columns = (
        {c["name"] for c in inspect.get_columns("workout_sessions")}
        if inspect
        else set()
    )
    if "undo_result_id" not in columns:
        op.add_column(
            "workout_sessions",
            sa.Column("undo_result_id", sa.String(36), nullable=True),
        )
    if "result_revision" not in columns:
        op.add_column(
            "workout_sessions",
            sa.Column(
                "result_revision", sa.Integer, nullable=False, server_default="0"
            ),
        )
    # The navigation header looks up all of this user's active attempts.
    # Older databases may include more than one such attempt.
    if not inspect or not any(
        index["name"] == "ix_active_sessions_user"
        for index in inspect.get_indexes("workout_sessions")
    ):
        op.create_index(
            "ix_active_sessions_user",
            "workout_sessions",
            ["user_id"],
            sqlite_where=sa.text("finished_at IS NULL"),
            postgresql_where=sa.text("finished_at IS NULL"),
        )
    # Dashboard and Progress check for a completed set on each finished attempt.
    if not inspect or not any(
        index["name"] == "ix_session_sets_session_id"
        for index in inspect.get_indexes("session_sets")
    ):
        op.create_index("ix_session_sets_session_id", "session_sets", ["session_id"])


def downgrade():
    op.drop_index("ix_session_sets_session_id", table_name="session_sets")
    op.drop_index("ix_active_sessions_user", table_name="workout_sessions")
    op.drop_column("workout_sessions", "result_revision")
    op.drop_column("workout_sessions", "undo_result_id")
