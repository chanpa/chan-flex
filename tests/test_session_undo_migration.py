import sqlite3

from tests.sqlite_migrations import downgrade, upgrade


def test_undo_upgrade_leaves_existing_sessions_ineligible(tmp_path):
    database = tmp_path / "sessions.db"
    previous = "20261230_exercise_copies"
    revision = "20261231_session_undo"
    upgrade(database, previous)
    with sqlite3.connect(database) as db:
        db.executescript("""
            INSERT INTO users (id, google_id, email) VALUES ('1', 'old', 'old@test');
            INSERT INTO workouts (id, name, library_user_id) VALUES ('w', 'Lift', '1');
            INSERT INTO workout_sessions (id, user_id, workout_id, started_at, finished_at)
            VALUES ('active', '1', 'w', '2026-12-20', NULL),
                   ('finished', '1', 'w', '2026-12-19', '2026-12-19');
        """)
    upgrade(database, revision)
    query = (
        "SELECT id, undo_result_id, result_revision FROM workout_sessions ORDER BY id"
    )
    with sqlite3.connect(database) as db:
        assert db.execute(query).fetchall() == [
            ("active", None, 0),
            ("finished", None, 0),
        ]
        assert (
            "WHERE finished_at IS NULL"
            in db.execute(
                "SELECT sql FROM sqlite_master WHERE name='ix_active_sessions_user'"
            ).fetchone()[0]
        )
        db.execute("DROP INDEX ix_active_sessions_user")
        db.execute("ALTER TABLE workout_sessions DROP COLUMN result_revision")
        db.execute(
            "UPDATE workout_sessions SET undo_result_id = 'set' WHERE id = 'active'"
        )
        # Replay an interrupted SQLite upgrade where the column already exists.
        db.execute("UPDATE alembic_version SET version_num = ?", (previous,))
    upgrade(database, revision)
    with sqlite3.connect(database) as db:
        assert db.execute(query).fetchall() == [
            ("active", "set", 0),
            ("finished", None, 0),
        ]
        assert "ix_active_sessions_user" in {
            row[1] for row in db.execute("PRAGMA index_list(workout_sessions)")
        }
        assert [
            row[2]
            for row in db.execute("PRAGMA index_info(ix_session_sets_session_id)")
        ] == ["session_id"]
    downgrade(database, previous)
    with sqlite3.connect(database) as db:
        assert db.execute("SELECT COUNT(*) FROM workout_sessions").fetchone() == (2,)
        assert not {"undo_result_id", "result_revision"} & {
            row[1] for row in db.execute("PRAGMA table_info(workout_sessions)")
        }
        assert not db.execute(
            "PRAGMA index_info(ix_session_sets_session_id)"
        ).fetchall()
