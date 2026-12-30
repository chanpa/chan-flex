#!/bin/sh
# Exercise an already built image on an isolated Docker host.
set -eu
export CHANFLEX_IMAGE="${1:?supply a local image}"
fixture=$(cd "$(dirname "$0")" && pwd)/rehearsal.env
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
cp "$fixture" runtime.env
docker compose run --rm app python -m app.runtime init
docker compose up --wait --wait-timeout 60
docker compose exec -T app python - <<'PY'
import base64
import json
import os
import sqlite3
from pathlib import Path

import httpx
from itsdangerous import TimestampSigner
from app.exercise_catalog import DEFINITIONS

assert os.getuid() != 0
for path in ("docs/gallery", "docs/gallery.html", "docs/ui.toml", "scripts/gallery.py"):
    assert not Path(path).exists(), path
for path in Path("app").rglob("*"):
    if path.is_file():
        assert b"Sample circuit" not in path.read_bytes(), path
with sqlite3.connect("/data/chanflex.db") as db:
    db.execute("INSERT INTO users (id,google_id,email) VALUES ('1','smoke','test@example.test')")
    installed = db.execute("SELECT official_key, id FROM exercises WHERE is_shared AND NOT is_archived").fetchall()
    assert sorted(key for key, _ in installed) == sorted(row["key"] for row in DEFINITIONS)
    assert db.execute("SELECT count(*) FROM programs").fetchone() == (0,)

with httpx.Client(base_url="http://127.0.0.1:8001", headers={"Host":"flex.chanpalizer.com"}) as client:
    assert "/auth/login" in client.get("/").raise_for_status().text
    for path in ("/gallery", "/docs/gallery/picker-row.html", "/static/gallery.html"):
        assert client.get(path).status_code == 404, path
    assert "accounts.google.com" in client.get("/auth/login").headers["location"]
    assert "tailwindcss" in client.get("/static/styles.css").raise_for_status().text
    for asset in (
        "recovery.webp", "gym.webp", "anton.ttf", "anton-license.txt",
        "barlow-latin-500-normal.woff2", "barlow-latin-700-normal.woff2", "barlow-license.txt",
        "vendor/htmx-2.0.4.min.js", "vendor/sortable-1.15.2.min.js",
        *(f"cover-{i}.webp" for i in range(6)),
    ):
        assert client.get(f"/static/{asset}").raise_for_status().content, asset

    # Sign in the disposable account without contacting Google.
    session = base64.b64encode(json.dumps({"user_id": "1"}).encode())
    client.cookies.set("session", TimestampSigner(os.environ["SECRET_KEY"]).sign(session).decode())
    preview = client.get("/discover/exercises?search=Barbell+Squat").raise_for_status()
    assert "/discover/exercises/" + dict(installed)["Barbell Squat"] in preview.text
    followed = client.post("/programs/discover/full-body-ab/follow")
    assert followed.status_code == 303, followed.text
    with sqlite3.connect("/data/chanflex.db") as db:
        assert set(db.execute("SELECT official_key, id FROM exercises")) == set(installed)
    assert "Full Body A/B" in client.get(followed.headers["location"]).raise_for_status().text
PY
docker compose up --force-recreate --pull never --wait --wait-timeout 60
docker compose restart
docker compose up --wait --pull never --wait-timeout 60
docker compose exec -T app python - <<'PY'
import sqlite3
with sqlite3.connect("/data/chanflex.db") as db:
    assert db.execute("SELECT google_id FROM users").fetchall() == [("smoke",)]
    assert db.execute("""
        SELECT e.id FROM programs p
        JOIN workouts w ON w.program_id = p.id
        JOIN workout_exercises we ON we.workout_id = w.id
        JOIN exercises e ON e.id = we.exercise_id
        WHERE p.user_id = '1' AND p.source_listing_id = 'full-body-ab'
          AND e.name = 'Barbell Squat' AND e.created_by IS NULL
    """).fetchone() is not None
PY
