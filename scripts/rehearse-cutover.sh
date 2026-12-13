#!/bin/sh
# Run from repository root on an isolated Docker host.
set -eu
export CHANFLEX_IMAGE="${1:?supply a local application image}"
export COMPOSE_PROJECT_NAME="cutover$$"
repo=$PWD
root=$(mktemp -d)
cd "$root"
sed 's/127.0.0.1:8001:/127.0.0.1:8065:/; s/interval: 15s/interval: 2s/' "$repo/compose.yaml" > compose.yaml
cat >> compose.yaml <<'YAML'
  db:
    image: postgres:17-alpine
    environment:
      POSTGRES_PASSWORD: disposable
    healthcheck:
      test: ["CMD", "pg_isready", "-h", "127.0.0.1", "-U", "postgres"]
      interval: 1s
      retries: 30
YAML
cleanup() {
    docker compose down -v
    docker run --rm --user 0 -v "$root/data:/data" -v "$root/backups:/backups" "$CHANFLEX_IMAGE" rm -f /backups/recovery.db /data/source.db /data/copy.db
    rm -rf "$root"
}
trap cleanup EXIT
mkdir data backups
docker run --rm --user 0 -v "$root/data:/data" -v "$root/backups:/backups" "$CHANFLEX_IMAGE" chown 10001:10001 /data /backups

configure() {
    cat > runtime.env <<ENV
DATABASE_URL=$1
GOOGLE_CLIENT_ID=cutover
GOOGLE_CLIENT_SECRET=disposable
SECRET_KEY=fixture
ADMIN_EMAIL=test@example.test
REDIRECT_URI=https://flex.chanpalizer.com/auth/callback/google
ENV
}
run() { docker compose run -T --rm app "$@"; }
check() { run python - test@example.test 2 2 < "$repo/scripts/check_cutover.py"; }
verify() {
    docker compose up -d --wait --wait-timeout 60 app
    curl -fsS -H 'Host: flex.chanpalizer.com' http://127.0.0.1:8065/healthz
    docker compose exec -T app python - <<'PY'
import base64, re
from urllib.parse import urlparse, parse_qs
from itsdangerous import TimestampSigner
import httpx

client = httpx.Client(base_url="http://127.0.0.1:8001", headers={"Host":"flex.chanpalizer.com"})
login = urlparse(client.get("/auth/login").headers["location"])
assert login.hostname == "accounts.google.com"
assert parse_qs(login.query)["redirect_uri"] == ["https://flex.chanpalizer.com/auth/callback/google"]
cookie = TimestampSigner("fixture").sign(base64.b64encode(b'{"user_id":"person"}')).decode()
client.headers["Cookie"] = "session=" + cookie
history = client.get("/sessions").raise_for_status().text
for sid in ("active", "finished"):
    assert f'href="/sessions/{sid}"' in history
active = client.get("/sessions/active").raise_for_status().text
assert 'value="42.5"' in active and 'value="7"' in active
finished = client.get("/sessions/finished").raise_for_status().text
visible = " ".join(re.sub("<[^>]+>", " ", finished).split())
assert "50.0 kg × 8" in visible and "400 Total kg lifted" in visible, visible
PY
    docker compose stop app
}

for backend in sqlite postgres; do
    echo "Rehearsing $backend"
    if [ "$backend" = sqlite ]; then
        base=sqlite+aiosqlite:////data
    else
        base=postgresql+psycopg://postgres:disposable@db
        docker compose up -d --wait db
        docker compose exec -T db createdb -U postgres source.db
    fi
    configure "$base/source.db"
    run python -m app.runtime init
    if check; then echo 'Accepted empty installation'; exit 1; fi
    run python - <<'PY'
import asyncio
from datetime import datetime
from app.db import AsyncSessionLocal
from app.db.models import User, Program, Exercise, Workout, WorkoutExercise, WorkoutSession, SessionSet
from app.db.models.exercise import Equipment, ExerciseCategory

async def seed():
    async with AsyncSessionLocal() as db:
        user = User(id="person", email="test@example.test", google_id="test")
        program = Program(user=user, name="Plan")
        workout = Workout(program=program, name="Test day", day_number=1)
        exercise = Exercise(name="Bench", equipment=Equipment.BARBELL, category=ExerciseCategory.STRENGTH)
        item = WorkoutExercise(workout=workout, exercise=exercise, position=1, sets=2, reps=8)
        for sid, weight, reps in [("active",42.5,7),("finished",50,8)]:
            session = WorkoutSession(id=sid, user=user, workout=workout, started_at=datetime(2026,1,1),
                                     finished_at=datetime(2026,1,1,1) if sid=="finished" else None)
            db.add(SessionSet(session=session, workout_exercise=item, set_number=1,
                              completed=True, weight_kg=weight, reps_completed=reps))
        await db.commit()
asyncio.run(seed())
PY
    verify
    configure "$base/copy.db"
    if check; then echo 'Accepted missing storage'; exit 1; fi
    configure "$base/source.db"
    verify
    configure "$base/copy.db"
    if [ "$backend" = sqlite ]; then
        run python - <<'PY'
import sqlite3
source = sqlite3.connect("file:/data/source.db?mode=ro", uri=True)
source.backup(sqlite3.connect("/backups/recovery.db"))
recovery = sqlite3.connect("file:/backups/recovery.db?mode=ro", uri=True)
assert recovery.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
recovery.backup(sqlite3.connect("/data/copy.db"))
PY
    else
        docker compose exec -T db pg_dump -U postgres -Fc source.db > recovery.dump
        docker compose exec -T db createdb -U postgres copy.db
        docker compose exec -T db pg_restore -U postgres --exit-on-error -d copy.db < recovery.dump
    fi
    check
    run python -m app.runtime migrate
    check
    verify
done
