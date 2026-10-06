#!/usr/bin/env bash
set -euo pipefail

APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SERVICE="${SERVICE:-chanflex}"
HEALTH_URL="${HEALTH_URL:-http://127.0.0.1:8001/healthz}"
HEALTH_HOST="${HEALTH_HOST:-flex.chanpalizer.com}"
DEPLOY_REF="${1:-}"

if [[ -z "$DEPLOY_REF" ]]; then
    echo "Usage: scripts/deploy.sh <origin/main|commit-sha>" >&2
    exit 2
fi

cd "$APP_DIR"
if [[ -n "$(git status --porcelain)" ]]; then
    echo "Refusing to deploy from a dirty working tree." >&2
    exit 1
fi

git fetch --prune origin
TARGET="$(git rev-parse --verify "${DEPLOY_REF}^{commit}")"
PREVIOUS="$(git rev-parse HEAD)"
VENV_PYTHON="$APP_DIR/.venv/bin/python"

if [[ ! -x "$VENV_PYTHON" ]]; then
    echo "Missing project environment at $APP_DIR/.venv; provision it before deploying." >&2
    exit 1
fi

BACKUP="$("$VENV_PYTHON" "$APP_DIR/scripts/backup_database.py" "$APP_DIR")"
echo "Database backup: $BACKUP"
echo "Deploying $TARGET (previous: $PREVIOUS)"

health_check() {
    for _ in {1..15}; do
        if curl --silent --show-error --fail \
            --header "Host: $HEALTH_HOST" "$HEALTH_URL" >/dev/null; then
            return 0
        fi
        sleep 2
    done
    return 1
}

rollback_code() {
    echo "Deployment failed; attempting to restore code at $PREVIOUS." >&2
    sudo systemctl stop "$SERVICE" || true
    git checkout --detach "$PREVIOUS" || true
    uv sync --locked --no-dev || true
    sudo systemctl start "$SERVICE" || true
    if health_check; then
        echo "Previous release is healthy again. Database backup remains at $BACKUP." >&2
    else
        echo "Rollback health check failed. Database backup is at $BACKUP; inspect system logs." >&2
    fi
}

if ! sudo systemctl stop "$SERVICE"; then
    echo "Could not stop systemd service $SERVICE." >&2
    exit 1
fi

if ! git checkout --detach "$TARGET"; then
    rollback_code
    exit 1
fi
if ! uv sync --locked --no-dev; then
    rollback_code
    exit 1
fi
if ! "$APP_DIR/.venv/bin/python" -c '
from pathlib import Path
import sys
from dotenv import load_dotenv
from alembic.config import main

app_dir = Path(sys.argv[1])
load_dotenv(app_dir / "app/.env")
main(argv=["upgrade", "head"])
' "$APP_DIR"; then
    rollback_code
    exit 1
fi
if ! sudo systemctl start "$SERVICE"; then
    rollback_code
    exit 1
fi

if ! health_check; then
    rollback_code
    exit 1
fi

echo "Deployment healthy at $TARGET."
