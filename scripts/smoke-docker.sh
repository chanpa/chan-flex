#!/bin/sh
# Exercise an already built image on an isolated Docker host.
set -eu
export CHANFLEX_IMAGE="${1:?supply a local image}"
root=$(mktemp -d)
cp compose.yaml "$root"
cat > "$root/compose.override.yaml" <<'EOF'
services:
  app:
    ports: !reset []
EOF
cd "$root"
export COMPOSE_PROJECT_NAME="smoke$$"
cleanup() {
    docker compose down
    docker run --rm --user 0 -v "$root:/test" "$CHANFLEX_IMAGE" rm -rf /test/data /test/backups
    rm -rf "$root"
}
trap cleanup EXIT
mkdir data backups
docker run --rm --user 0 -v "$root/data:/data" -v "$root/backups:/backups" "$CHANFLEX_IMAGE" chown 10001:10001 /data /backups
cat > runtime.env <<'ENV'
DATABASE_URL=sqlite+aiosqlite:////data/chanflex.db
GOOGLE_CLIENT_ID=smoke-client
GOOGLE_CLIENT_SECRET=smoke-client-secret
ADMIN_EMAIL=test@example.test
SECRET_KEY=smoke-test-only
REDIRECT_URI=https://flex.chanpalizer.com/auth/callback/google
ENV
docker compose run --rm app python -m app.runtime init
docker compose up --wait --wait-timeout 60
docker compose exec -T app python - <<'PY'
import os
import httpx
import sqlite3

assert os.getuid() != 0
with httpx.Client(base_url="http://127.0.0.1:8001", headers={"Host":"flex.chanpalizer.com"}) as client:
    assert "/auth/login" in client.get("/").raise_for_status().text
    assert "accounts.google.com" in client.get("/auth/login").headers["location"]
    assert "tailwindcss" in client.get("/static/styles.css").raise_for_status().text
    for asset in ("recovery.webp", "gym.webp", "anton.ttf", "anton-license.txt"):
        assert client.get(f"/static/{asset}").raise_for_status().content, asset
with sqlite3.connect("/data/chanflex.db") as db:
    db.execute("INSERT INTO users (id,google_id,email) VALUES ('1','smoke','test@example.test')")
PY
docker compose up --force-recreate --pull never --wait --wait-timeout 60
docker compose restart
docker compose up --wait --pull never --wait-timeout 60
docker compose exec -T app python - <<'PY'
import sqlite3
with sqlite3.connect("/data/chanflex.db") as db:
    assert db.execute("SELECT google_id FROM users").fetchall() == [("smoke",)]
PY
