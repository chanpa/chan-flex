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
    docker run --rm --user 0 -v "$root/data:/data" -v "$root/backups:/backups" "$CHANFLEX_IMAGE" \
        rm -f /backups/.expected-users /backups/recovery.db /backups/interrupted.db /data/source.db /data/chanflex.db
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
stage_sqlite() {
    step=$1
    shift
    run python - "$step" / "$@" --recovery /backups/recovery.db < "$repo/scripts/stage_sqlite.py"
}
rehearse_sqlite() {
    # The disposable source and candidate share the Compose backup mount.
    run rm /backups/.expected-users
    stage_sqlite preflight
    run sh -ec 'printf competing > /backups/.expected-users'
    if stage_sqlite transfer /data/source.db > interrupted.log 2>&1; then
        echo 'Overwrote a competing marker'
        exit 1
    fi
    cat interrupted.log
    grep -q 'Recovery copy verified' interrupted.log
    grep -q 'Database staged' interrupted.log
    saved=$(run sha256sum /backups/recovery.db)
    if stage_sqlite preflight; then echo 'Accepted interrupted transfer'; exit 1; fi
    test "$saved" = "$(run sha256sum /backups/recovery.db)"
    test "$(run cat /backups/.expected-users)" = competing

    run mv /backups/recovery.db /backups/interrupted.db
    run rm /data/chanflex.db /backups/.expected-users
    stage_sqlite preflight
    stage_sqlite transfer /data/source.db
    run python -c 'import json; assert json.load(open("/backups/.expected-users")) == ["person"]'
}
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
        candidate=$base/chanflex.db
    else
        base=postgresql+psycopg://postgres:disposable@db
        candidate=$base/copy.db
        docker compose up -d --wait db
        docker compose exec -T db createdb -U postgres source.db
    fi
    configure "$base/source.db"
    run python -m app.runtime init
    if check; then echo 'Accepted empty installation'; exit 1; fi
    run python - < "$repo/scripts/seed_rehearsal.py"
    verify
    configure "$candidate"
    if check; then echo 'Accepted missing storage'; exit 1; fi
    configure "$base/source.db"
    verify
    configure "$candidate"
    if [ "$backend" = sqlite ]; then
        rehearse_sqlite
    else
        docker compose exec -T db pg_dump -U postgres -Fc source.db > recovery.dump
        docker compose exec -T db createdb -U postgres copy.db
        docker compose exec -T db pg_restore -U postgres --exit-on-error -d copy.db < recovery.dump
        run rm /backups/.expected-users
    fi
    check
    run python -m app.runtime migrate
    check
    verify
    run rm /backups/.expected-users
done
