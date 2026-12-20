import subprocess
import sys

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

from app.application import create_app
from app.exercise_catalog import DEFINITIONS
from app.services.exercise_revisions import official_id


def run(environment, action):
    return subprocess.run(
        [sys.executable, "-m", "app.runtime", action],
        env=environment,
        capture_output=True,
        text=True,
    )


def test_fresh_installation_is_explicit(production, tmp_path):
    for action in ("check", "migrate", "serve"):
        assert run(production, action).returncode
        assert not (tmp_path / "training.db").exists()
    for action in ("init", "check", "migrate"):
        result = run(production, action)
        assert result.returncode == 0, result.stderr
    assert run(production, "init").returncode


@pytest.mark.parametrize(
    "setting,value",
    [
        ("ENV", "dev"),
        ("AUTH_PROVIDER", "local"),
        ("GOOGLE_CLIENT_ID", ""),
        ("GOOGLE_CLIENT_SECRET", ""),
        ("REDIRECT_URI", "http://localhost:8001/auth/callback/google"),
        ("SECRET_KEY", ""),
        ("ADMIN_EMAIL", ""),
        ("DATABASE_URL", ""),
    ],
)
def test_invalid_production_config_aborts_before_init(
    production, tmp_path, setting, value
):
    production[setting] = value
    result = run(production, "init")
    assert result.returncode and setting in result.stderr
    for secret in ("test-client-secret", "test-session-secret"):
        assert secret not in result.stderr + result.stdout
    assert not (tmp_path / "training.db").exists()


@pytest.fixture
def app_with_dotenv(tmp_path):
    import shutil
    from pathlib import Path

    package = tmp_path / "app"
    shutil.copytree(
        Path(__file__).parents[1] / "app",
        package,
        ignore=shutil.ignore_patterns(".env", "__pycache__"),
    )
    (package / ".env").write_text(
        "AUTH_PROVIDER=google\n"
        "SECRET_KEY=file-key\n"
        "GOOGLE_CLIENT_ID=file-client\n"
        "GOOGLE_CLIENT_SECRET=file-secret\n"
        "REDIRECT_URI=https://example.test/${GOOGLE_CLIENT_ID}\n"
    )
    return tmp_path


def test_app_entry_point_rejects_missing_production_secret(production, app_with_dotenv):
    production["PYTHON_DOTENV_DISABLED"] = "True"
    del production["GOOGLE_CLIENT_SECRET"]
    result = subprocess.run(
        [sys.executable, "-c", "from app.main import app"],
        cwd=app_with_dotenv,
        env=production,
        capture_output=True,
        text=True,
    )
    assert result.returncode and "Missing GOOGLE_CLIENT_SECRET" in result.stderr
    assert production["SECRET_KEY"] not in result.stderr


def test_entry_point_prefers_process_values_over_app_dotenv(app_with_dotenv):
    result = subprocess.run(
        [
            sys.executable,
            "-c",
            """
from fastapi.testclient import TestClient
from app.main import app

with TestClient(app) as client:
    print(client.get("/auth/login", follow_redirects=False).headers["location"])
""",
        ],
        cwd=app_with_dotenv,
        env={"GOOGLE_CLIENT_ID": "process-client"},
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    assert "client_id=process-client" in result.stdout
    assert "redirect_uri=https%3A%2F%2Fexample.test%2Fprocess-client" in result.stdout


@pytest.fixture
async def installation(production, migration_url, monkeypatch):
    production["DATABASE_URL"] = migration_url
    result = run(production, "init")
    assert result.returncode == 0, result.stderr
    monkeypatch.setenv("DATABASE_URL", migration_url)
    engine = create_async_engine(migration_url)
    try:
        yield engine
    finally:
        await engine.dispose()


async def test_runtime_provisions_official_exercises(production, installation):
    async def installed():
        async with installation.connect() as db:
            rows = await db.execute(
                text("""
                SELECT official_key, id FROM exercises
                WHERE is_shared AND NOT is_archived AND created_by IS NULL
            """)
            )
            return sorted(rows.all())

    initial = await installed()
    assert [key for key, _ in initial] == sorted(row["key"] for row in DEFINITIONS)
    async with installation.begin() as db:
        assert await db.scalar(text("SELECT count(*) FROM programs")) == 0
        params = {"id": initial[0].id}
        await db.execute(
            text("DELETE FROM exercise_muscles WHERE exercise_id=:id"), params
        )
        await db.execute(text("DELETE FROM exercises WHERE id=:id"), params)
    assert run(production, "check").returncode == 0
    with TestClient(create_app()) as client:
        assert client.get("/healthz").json() == {"status": "ok"}
    assert await installed() == initial[1:]
    for _ in range(2):
        result = run(production, "migrate")
        assert result.returncode == 0, result.stderr
        assert await installed() == initial


async def test_failed_migration_rolls_back_exercises_and_allows_retry(
    production, installation
):
    # Leave the final reserved ID occupied after earlier additions can succeed.
    key = DEFINITIONS[-1]["key"]
    reserved = official_id(key)
    async with installation.begin() as db:
        await db.execute(text("DELETE FROM exercise_muscles"))
        await db.execute(
            text("DELETE FROM exercises WHERE id <> :id"), {"id": reserved}
        )
        await db.execute(text("UPDATE exercises SET official_key=NULL"))
    failed = run(production, "migrate")
    assert failed.returncode != 0
    assert key in failed.stderr and reserved in failed.stderr
    async with installation.begin() as db:
        assert await db.scalar(text("SELECT count(*) FROM exercises")) == 1
        assert await db.scalar(text("SELECT count(*) FROM exercise_muscles")) == 0
        await db.execute(text("DELETE FROM exercises"))
    retry = run(production, "migrate")
    assert retry.returncode == 0, retry.stderr
    async with installation.connect() as db:
        assert await db.scalar(text("SELECT count(*) FROM exercises")) == len(
            DEFINITIONS
        )


async def test_discover_and_copy_installed_exercises(installation, login_as):
    async with installation.begin() as db:
        await db.execute(
            text(
                "INSERT INTO users (id,google_id,email) VALUES ('1','1','test@example.org')"
            )
        )
        ids = set(await db.scalars(text("SELECT id FROM exercises")))
    with TestClient(create_app(), follow_redirects=False) as client:
        login_as(client, "1")
        pages = "".join(
            client.get(f"/discover/exercises?limit=100&offset={offset}")
            .raise_for_status()
            .text
            for offset in range(0, len(ids), 100)
        )
        assert all(f"/discover/exercises/{exercise_id}" in pages for exercise_id in ids)
        follow = client.post("/discover/programs/full-body-ab/follow")
        assert follow.status_code == 303, follow.text
        copy = client.post("/discover/workouts/tendon-knee/copy", data={"revision": 1})
        assert copy.status_code == 303, copy.text
    async with installation.connect() as db:
        assert set(await db.scalars(text("SELECT id FROM exercises"))) == ids
        choices = (
            await db.execute(
                text("""
            SELECT w.program_id, we.exercise_id FROM workouts w
            JOIN workout_exercises we ON we.workout_id=w.id
        """)
            )
        ).all()
        assert {program is None for program, _ in choices} == {True, False}
        assert all(exercise_id in ids for _, exercise_id in choices)
