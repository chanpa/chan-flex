import subprocess
import sys

import pytest


@pytest.fixture
def production(tmp_path):
    return {
        "ENV": "production",
        "CHANFLEX_BACKUP_DIR": str(tmp_path),
        "AUTH_PROVIDER": "google",
        "GOOGLE_CLIENT_ID": "test-client",
        "GOOGLE_CLIENT_SECRET": "test-client-secret",
        "REDIRECT_URI": "https://flex.chanpalizer.com/auth/callback/google",
        "SECRET_KEY": "test-session-secret",
        "ADMIN_EMAIL": "admin@example.test",
        "DATABASE_URL": f"sqlite+aiosqlite:///{tmp_path}/training.db",
    }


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
    assert not (tmp_path / "training.db").exists()
