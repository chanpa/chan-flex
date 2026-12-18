import subprocess
import sys

import pytest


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
