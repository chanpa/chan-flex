import json
import os
import sqlite3
import subprocess
from collections.abc import Callable
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path

import pytest


REPO = Path(__file__).resolve().parents[1]
SQLITE_SUFFIXES = ("", "-wal", "-shm", "-journal")
RECOVERY_FILES = [f"recovery.db{suffix}" for suffix in SQLITE_SUFFIXES]
CANDIDATE_FILES = [f"data/chanflex.db{suffix}" for suffix in SQLITE_SUFFIXES]
MARKER = "backups/.expected-users"


@dataclass(frozen=True)
class Migration:
    source: Path
    install: Path
    log: Path
    run: Callable[..., subprocess.CompletedProcess[str]]


def executable(path: Path, contents: str) -> None:
    path.write_text(contents)
    path.chmod(0o755)


@pytest.fixture
def migration(tmp_path: Path) -> Migration:
    source = tmp_path / "old.db"
    with closing(sqlite3.connect(source)) as db:
        db.executescript("""
            CREATE TABLE alembic_version(version_num TEXT);
            INSERT INTO alembic_version VALUES ('old');
            CREATE TABLE users(id TEXT);
            INSERT INTO users VALUES ('second'), ('first');
        """)
    install = tmp_path / "install"
    (install / "data").mkdir(parents=True)
    (install / "backups").mkdir()
    fakebin = tmp_path / "bin"
    fakebin.mkdir()
    executable(
        fakebin / "sudo",
        """#!/bin/sh
echo "$@" >> "$LOG"
if [ "$2" = disable ] && [ -n "$COMPETING" ]; then
    printf late > "$CHANFLEX_INSTALL_DIR/$COMPETING"
fi
if [ "$2" = show ]; then echo "$STATE"; fi
""",
    )
    executable(fakebin / "docker", '#!/bin/sh\necho "docker $*" >> "$LOG"\n')
    executable(fakebin / "curl", "#!/bin/sh\nexit 0\n")
    log = tmp_path / "commands"
    log.touch()

    def run(*, competing="", state="inactive", choice=2):
        return subprocess.run(
            ["bash", REPO / "scripts/server-setup.sh"],
            input=f"{choice}\n{source}\n\nghcr.io/example/app@sha256:{'a' * 64}\n"
            "test@example.test\nclient\nsecret\ngoogle-secret\ny\n",
            text=True,
            capture_output=True,
            env=os.environ
            | {
                "PATH": f"{fakebin}:{os.environ['PATH']}",
                "CHANFLEX_INSTALL_DIR": str(install),
                "LOG": str(log),
                "COMPETING": competing,
                "STATE": state,
            },
        )

    return Migration(source=source, install=install, log=log, run=run)


def test_clean_install_still_refuses_existing_database(migration):
    database = migration.install / "data/chanflex.db"
    database.write_bytes(b"existing")

    result = migration.run(choice=1)

    assert result.returncode != 0 and "already exists" in result.stderr
    assert database.read_bytes() == b"existing"
    assert not migration.log.read_text()


def test_no_accounts_blocks_publication_and_startup(migration):
    with closing(sqlite3.connect(migration.source)) as source:
        source.execute("DELETE FROM users")
        source.commit()

    result = migration.run()

    assert result.returncode != 0 and "No existing user accounts" in result.stderr
    assert not (migration.install / "recovery.db").exists()
    assert not (migration.install / "data/chanflex.db").exists()
    assert not (migration.install / MARKER).exists()
    assert "docker compose" not in migration.log.read_text()


@pytest.mark.parametrize(
    "occupied",
    [*CANDIDATE_FILES, *RECOVERY_FILES, MARKER],
)
def test_occupied_destination_refused_before_shutdown(migration, occupied):
    path = migration.install / occupied
    path.write_bytes(b"existing")

    result = migration.run()

    assert "systemctl" not in migration.log.read_text()
    assert "docker compose" not in migration.log.read_text()
    assert result.returncode != 0 and path.name in result.stderr
    assert path.read_bytes() == b"existing"


@pytest.mark.parametrize(
    "competing",
    [*CANDIDATE_FILES, MARKER],
)
def test_interrupted_transfer_preserves_competing_file_and_recovery(
    migration, competing
):
    result = migration.run(competing=competing)

    assert result.returncode != 0
    assert "Recovery copy verified" in result.stdout
    assert "Account marker installed" not in result.stdout
    assert competing in result.stderr
    assert (migration.install / competing).read_bytes() == b"late"
    recovery = migration.install / "recovery.db"
    with closing(sqlite3.connect(recovery)) as db:
        assert db.execute("SELECT id FROM users ORDER BY id").fetchall() == [
            ("first",),
            ("second",),
        ]
    saved = recovery.read_bytes()

    retry = migration.run()

    assert retry.returncode != 0 and "recovery.db already exists" in retry.stderr
    assert recovery.read_bytes() == saved
    assert (migration.install / competing).read_bytes() == b"late"
    assert migration.log.read_text().count("systemctl disable --now") == 1
    assert "docker compose" not in migration.log.read_text()


def test_still_active_service_blocks_copy_and_docker_start(migration):
    result = migration.run(state="active")

    assert result.returncode != 0 and "chanflex.service" in result.stderr
    assert "docker compose" not in migration.log.read_text()
    assert not (migration.install / "recovery.db").exists()


@pytest.mark.parametrize("competing", RECOVERY_FILES)
def test_late_recovery_files_block_staging(migration, competing):
    result = migration.run(competing=competing)

    assert result.returncode != 0 and competing in result.stderr
    assert "Recovery copy verified" not in result.stdout
    assert (migration.install / competing).read_bytes() == b"late"
    assert not (migration.install / "data/chanflex.db").exists()
    assert not (migration.install / MARKER).exists()
    assert "docker compose" not in migration.log.read_text()


def test_migration_stages_committed_accounts_and_independent_recovery(migration):
    with closing(sqlite3.connect(migration.source)) as source:
        source.execute("PRAGMA journal_mode=WAL")
        source.execute("INSERT INTO users VALUES ('third')")
        source.commit()
        result = migration.run()

    assert result.returncode == 0, result.stderr
    assert "Account marker installed" in result.stdout
    assert "app.runtime migrate" in migration.log.read_text()
    assert "docker compose up" in migration.log.read_text()
    expected = ["first", "second", "third"]
    marker = migration.install / MARKER
    assert json.loads(marker.read_text()) == expected
    assert marker.stat().st_mode & 0o777 == 0o600
    candidate, recovery = (
        migration.install / "data/chanflex.db",
        migration.install / "recovery.db",
    )
    assert not candidate.samefile(recovery)
    for path in (candidate, recovery):
        with closing(sqlite3.connect(path)) as db:
            assert [
                row[0] for row in db.execute("SELECT id FROM users ORDER BY id")
            ] == expected


def test_enable_updates_sets_up_private_install_and_cron(tmp_path: Path) -> None:
    fakebin = tmp_path / "bin"
    fakebin.mkdir()
    cron_file = tmp_path / "crontab"
    executable(
        fakebin / "docker",
        "#!/bin/sh\n[ \"$1 $2 $3\" = 'compose ps --status' ] && { echo chanflex-app-1; exit 0; }\nexit 0\n",
    )
    executable(fakebin / "sudo", "#!/bin/sh\nexit 0\n")
    executable(fakebin / "systemctl", "#!/bin/sh\nexit 0\n")
    executable(fakebin / "flock", "#!/bin/sh\nexit 0\n")
    executable(fakebin / "curl", "#!/bin/sh\nexit 0\n")
    executable(fakebin / "jq", "#!/bin/sh\nexit 0\n")
    executable(
        fakebin / "crontab",
        "#!/bin/sh\n"
        'if [ "$1" = -l ]; then test -f "$CRON_FILE" || exit 1; cat "$CRON_FILE"; '
        'else cat > "$CRON_FILE"; fi\n',
    )
    install = tmp_path / "install"
    (install / "data").mkdir(parents=True)
    (install / "backups").mkdir()
    (install / "compose.yaml").write_text("services: {}\n")
    (install / ".env").write_text(
        "CHANFLEX_IMAGE=ghcr.io/example/app@sha256:" + "a" * 64 + "\n"
    )
    (install / "runtime.env").write_text("SECRET_KEY=private\n")
    environment = os.environ | {
        "PATH": f"{fakebin}:{os.environ['PATH']}",
        "CHANFLEX_INSTALL_DIR": str(install),
        "CRON_FILE": str(cron_file),
    }

    result = subprocess.run(
        ["bash", str(REPO / "scripts/server-setup.sh")],
        input="3\n",
        text=True,
        capture_output=True,
        env=environment,
        check=False,
    )

    assert result.returncode == 0, result.stdout + result.stderr
    assert (install / ".updates-enabled").is_file()
    assert "*/10 * * * *" in cron_file.read_text()
    assert all(
        (install / name).is_file()
        for name in ("updates.sh", "release-version.sh", "rollout.sh")
    )


def test_setup_refuses_root_before_touching_install_dir(tmp_path: Path) -> None:
    if os.geteuid() != 0:
        return
    install = tmp_path / "install"
    result = subprocess.run(
        ["bash", str(REPO / "scripts/server-setup.sh")],
        text=True,
        capture_output=True,
        env=os.environ | {"CHANFLEX_INSTALL_DIR": str(install)},
        check=False,
    )
    assert result.returncode == 2
    assert "Run make server-setup as the account" in result.stderr
    assert not install.exists()
