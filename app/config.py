import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv.main import DotEnv

DEFAULT_DATABASE_URL = "sqlite+aiosqlite:///./chanflex.db"


@dataclass(frozen=True)
class Settings:
    production: bool
    provider: str
    secret_key: str = field(repr=False)
    database_url: str = field(repr=False)
    client_id: str = ""
    client_secret: str = field(default="", repr=False)
    redirect_uri: str = "http://localhost:8001/auth/callback/google"


def load_settings(*, require_production=False) -> Settings:
    env = dict(os.environ)
    # DotEnv.dict bypasses load_dotenv's process opt-out.
    disabled = env.get("PYTHON_DOTENV_DISABLED", "").casefold() in {
        "1",
        "true",
        "t",
        "yes",
        "y",
    }
    if not require_production and not disabled:
        defaults = DotEnv(Path(__file__).with_name(".env"), override=False).dict()
        env = {k: v for k, v in defaults.items() if v is not None} | env

    production = env.get("ENV") == "production"
    if require_production and not production:
        raise RuntimeError("Require ENV=production")
    provider = env.get("AUTH_PROVIDER", "google" if production else "local")
    if provider not in {"google", "local"}:
        raise RuntimeError("AUTH_PROVIDER must be either 'google' or 'local'")
    if production and provider == "local":
        raise RuntimeError("AUTH_PROVIDER local cannot be enabled in production")
    if require_production and "AUTH_PROVIDER" not in env:
        raise RuntimeError("Require AUTH_PROVIDER=google")

    def required(key):
        value = env.get(key, "")
        if not value.strip():
            raise RuntimeError(f"Missing {key}")
        return value

    if production:
        if (
            env.get("REDIRECT_URI")
            != "https://flex.chanpalizer.com/auth/callback/google"
        ):
            raise RuntimeError("Require production REDIRECT_URI")
        required("ADMIN_EMAIL")
        required("DATABASE_URL")

    return Settings(
        production=production,
        provider=provider,
        secret_key=required("SECRET_KEY"),
        database_url=env.get("DATABASE_URL", DEFAULT_DATABASE_URL),
        client_id=required("GOOGLE_CLIENT_ID") if provider == "google" else "",
        client_secret=required("GOOGLE_CLIENT_SECRET") if provider == "google" else "",
        redirect_uri=env.get("REDIRECT_URI", Settings.redirect_uri),
    )
