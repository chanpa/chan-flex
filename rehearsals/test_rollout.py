import pytest

from support import SQLITE


def _app_python(installation, code, *args):
    return installation.compose("exec", "-T", "app", "python", "-", *args, input=code)


def _assert_restored(installation, backend):
    backup = installation.last_rollout["backup"]
    if backend == "postgres":
        database = installation.database
        installation.docker("exec", database, "createdb", "-U", "postgres", "restored")
        # Copy the actual binary dump to the isolated database container intact.
        dump = installation.root / "restore.dump"
        try:
            installation.compose("cp", f"app:{backup}", dump)
            installation.docker("cp", dump, f"{database}:/tmp/restore.dump")
        finally:
            dump.unlink(missing_ok=True)
        installation.docker(
            "exec",
            database,
            "pg_restore",
            "-e",
            "-U",
            "postgres",
            "-d",
            "restored",
            "/tmp/restore.dump",
        )
        for db in ("postgres", "restored"):
            rows = installation.docker(
                "exec",
                database,
                "psql",
                "-U",
                "postgres",
                "-d",
                db,
                "-Atc",
                "SELECT u.id, s.weight_kg, s.reps_completed FROM users u "
                "JOIN workout_sessions w ON w.user_id = u.id "
                "JOIN session_sets s ON s.session_id = w.id ORDER BY w.id",
            ).stdout
            assert rows.splitlines() == ["person|42.5|7", "person|50|8"]
    else:
        _app_python(
            installation,
            """
import sqlite3
import sys

with sqlite3.connect(sys.argv[1]) as backup, sqlite3.connect("/data/restored.db") as restored:
    backup.backup(restored)
    rows = restored.execute(
        "SELECT u.id, s.weight_kg, s.reps_completed FROM users u "
        "JOIN workout_sessions w ON w.user_id = u.id "
        "JOIN session_sets s ON s.session_id = w.id ORDER BY w.id"
    ).fetchall()
    assert rows == [("person", 42.5, 7), ("person", 50, 8)], rows
""",
            backup,
        )


@pytest.mark.parametrize("backend", ["sqlite", "postgres"])
def test_upgrade_and_restore(installation, base_image, backend):
    old = installation.publish(base_image, "v1.0.0")
    new = installation.publish(base_image, "v1.1.0")
    installation.start(old, backend=backend, seed=True)
    installation.rollout("v1.1.0", new)
    assert (installation.root / ".env").read_text() == f"CHANFLEX_IMAGE={new}\n"
    assert installation.last_rollout["outcome"] == "success"
    installation.assert_running(new)
    installation.assert_records()
    _assert_restored(installation, backend)
    installation.compose("stop", "app")
    installation.compose(
        "run",
        "--rm",
        "-T",
        "app",
        "python",
        "-",
        input="""
import os
import sqlite3
import psycopg

url = os.environ["DATABASE_URL"]
db = sqlite3.connect("/data/chanflex.db") if url.startswith("sqlite") else psycopg.connect(url.replace("+psycopg", ""))
with db:
    db.execute("DELETE FROM session_sets")
    db.execute("DELETE FROM workout_sessions")
    db.execute("DELETE FROM workout_exercises")
    db.execute("DELETE FROM workouts")
    db.execute("DELETE FROM programs")
    db.execute("DELETE FROM users")
""",
    )
    for action in ("migrate", "check"):
        result = installation.compose(
            "run",
            "--rm",
            "-T",
            "app",
            "python",
            "-m",
            "app.runtime",
            action,
            check=False,
        )
        assert result.returncode and "account" in result.stderr.lower(), result


def test_preparation_and_backup_failures_preserve_running_release(
    installation, base_image
):
    old = installation.publish(base_image, "v1.0.0")
    new = installation.publish(base_image, "v1.1.0")
    broken = installation.publish(
        base_image,
        "v1.2.0",
        r"""
ENTRYPOINT ["/bin/sh", "-c", "if test -n \"$(ls /backups/*.sqlite3 2>/dev/null)\"; then ulimit -f 0; fi; exec \"$@\"", "fixture"]
""",
    )
    installation.start(old, seed=True)
    original = installation.container

    def reject(version, image, stage):
        result = installation.rollout(version, image, "--retry", check=False)
        assert result.returncode, result
        assert installation.last_rollout["stage"] == stage, result.stderr
        assert installation.last_rollout["outcome"] == "failed", result.stderr
        assert installation.container == original
        installation.assert_running(old)

    address = installation.repo.split("/")[0]
    reject("v1.0.1", f"{address}/missing@{new.split('@')[1]}", "pull")
    installation.compose(
        "exec", "-T", "app", "cp", "/data/chanflex.db", "/data/other.db"
    )
    installation.set_database(SQLITE.replace("chanflex.db", "other.db"))
    reject("v1.1.0", new, "preflight")
    result = installation.rollout("v1.1.0", new, check=False)
    assert result.returncode and installation.last_rollout["outcome"] == "suppressed"
    installation.set_database(SQLITE)
    installation.compose("exec", "-T", "--user", "0", "app", "chown", "0", "/backups")
    reject("v1.1.0", new, "preliminary")
    installation.compose(
        "exec", "-T", "--user", "0", "app", "chown", "10001", "/backups"
    )
    result = installation.rollout("v1.2.0", broken, check=False)
    assert result.returncode, result
    assert any(
        "stage=final " in line and "outcome=failed" in line
        for line in result.stderr.splitlines()
    ), result.stderr
    assert installation.last_rollout["outcome"] == "resumed", result.stderr
    assert installation.container == original
    installation.assert_running(old)
    installation.rollout("v1.1.0", new, "--retry")
    installation.assert_running(new)
    installation.assert_records()


def test_recovery_hold_and_separate_restore(installation, base_image):
    old = installation.publish(base_image, "v1.0.0")
    migration = installation.publish(
        base_image,
        "v2.0.0",
        """
USER root
RUN echo 'raise RuntimeError()' > alembic/env.py
USER 10001:10001
""",
    )
    unready = installation.publish(base_image, "v2.1.0", 'CMD ["false"]')
    head = installation.docker(
        "run",
        "--rm",
        base_image,
        "python",
        "-c",
        "from alembic.config import Config; from alembic.script import ScriptDirectory; "
        "print(ScriptDirectory.from_config(Config('alembic.ini')).get_current_head())",
    ).stdout.strip()
    partial = installation.publish(
        base_image,
        "v3.0.0",
        f"""
COPY <<PYTHON alembic/versions/fault.py
from alembic import op
revision = "fault"
down_revision = {head!r}
def upgrade():
    op.execute("CREATE TABLE partial (id INTEGER)")
    raise RuntimeError()
PYTHON
""",
    )
    installation.start(old, seed=True)
    for tag, digest, stage in (
        ("v2.1.0", unready, "readiness"),
        ("v2.0.0", migration, "migration"),
    ):
        result = installation.rollout(tag, digest, check=False)
        assert result.returncode, result
        assert any(
            f"stage={stage} " in line and "outcome=failed" in line
            for line in result.stderr.splitlines()
        ), result.stderr
        assert installation.last_rollout["outcome"] == "recovered", result.stderr
        installation.assert_running(old)
    result = installation.rollout("v3.0.0", partial, check=False)
    assert result.returncode and installation.last_rollout["outcome"] == "manual"
    backup = installation.last_rollout["backup"]
    assert backup.startswith("/backups/")
    assert not installation.container
    assert installation.rollout("v2.0.0", migration, "--retry", check=False).returncode
    assert installation.last_rollout["outcome"] == "blocked"
    installation.compose("run", "--rm", "-T", "app", "cp", backup, "/data/restored.db")
    installation.set_database(SQLITE.replace("chanflex.db", "restored.db"))
    installation.compose("up", "--wait", "--wait-timeout", "60")
    installation.assert_running(old)
    installation.assert_records()
    _app_python(
        installation,
        """
import sqlite3

def partial(path):
    with sqlite3.connect(path) as db:
        return db.execute("SELECT name FROM sqlite_schema WHERE name='partial'").fetchall()

assert partial("/data/chanflex.db") == [("partial",)]
assert partial("/data/restored.db") == []
""",
    )
