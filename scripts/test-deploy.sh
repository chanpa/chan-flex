#!/usr/bin/env bash
# Disposable local registry and databases, run from a checkout.
set -euo pipefail
base=${1:?local app image}
export COMPOSE_PROJECT_NAME=rollout$$
root=$(mktemp -d)
repo=localhost:5067/$COMPOSE_PROJECT_NAME
commit=abcdef0123456789abcdef0123456789abcdef01
cp compose.yaml scripts/{rollout,release-version}.sh "$root"
sed -n '/^DATABASE_URL=/,/^REDIRECT_URI=/p' scripts/smoke-docker.sh > "$root/runtime.env"
docker run -d --name "$COMPOSE_PROJECT_NAME" -p 127.0.0.1:5067:5000 registry:2
cd "$root"
cleanup() {
    docker rm -fv "$COMPOSE_PROJECT_NAME-db" || true
    docker compose down || true
    docker rm -fv "$COMPOSE_PROJECT_NAME" || true
    docker run --rm --user 0 -v "$root:/test" "$base" rm -rf /test/data /test/backups
    rm -rf "$root"
}
trap cleanup EXIT
versions=(v1.0.0 v1.1.0 v1.2.0)
if [[ ${2:-} == recovery ]]; then versions=(v1.0.0 v2.0.0 v2.1.0 v3.0.0); fi
for version in "${versions[@]}"; do
    fault=
    if [[ $version == v1.2.0 ]]; then
        # Simulate storage exhaustion on the second backup.
        fault=$(cat <<'FAULT'
ENTRYPOINT ["/bin/sh", "-c", "if test -n \"$(ls /backups/*.sqlite3 2>/dev/null)\"; then ulimit -f 0; fi; exec \"$@\"", "fixture"]
FAULT
)
    fi
    if [[ $version == v2.0.0 ]]; then
        fault='USER root
RUN echo "raise RuntimeError()" > alembic/env.py
USER 10001:10001'
    fi
    if [[ $version == v3.0.0 ]]; then
        fault='USER root
COPY <<PY alembic/versions/fault.py
from alembic import op
revision = "fault"
down_revision = "20261209_session_exercise_order"
def upgrade():
    op.execute("CREATE TABLE partial (id INTEGER)")
    raise RuntimeError()
PY
USER 10001:10001'
    fi
    if [[ $version == v2.1.0 ]]; then
        fault='CMD ["false"]'
    fi
    docker build -t "$repo:$version" - <<BUILD
FROM $base
$fault
LABEL org.opencontainers.image.version=$version org.opencontainers.image.revision=$commit
BUILD
    docker push "$repo:$version"
    digest=$(docker image inspect -f '{{index .RepoDigests 0}}' "$repo:$version")
    case $version in
        v1.0.0) old=$digest ;;
        v1.1.0) new=$digest ;;
        v1.2.0) broken=$digest ;;
        v2.0.0) migration=$digest ;;
        v2.1.0) unready=$digest ;;
        v3.0.0) partial=$digest ;;
    esac
done
mkdir data backups
docker run --rm --user 0 -v "$root:/test" "$base" chown 10001:10001 /test/{data,backups}
for backend in sqlite postgres; do
    echo "CHANFLEX_IMAGE=$old" > .env
    if [[ $backend == postgres ]]; then
        docker run -d --name "$COMPOSE_PROJECT_NAME-db" --network "${COMPOSE_PROJECT_NAME}_default" \
            -e POSTGRES_PASSWORD=fixture postgres:17-alpine
        until docker exec "$COMPOSE_PROJECT_NAME-db" pg_isready -h 127.0.0.1; do sleep 1; done
        sed -i "1cDATABASE_URL=postgresql+psycopg://postgres:fixture@$COMPOSE_PROJECT_NAME-db/postgres" runtime.env
    fi
    docker compose run --rm app python -m app.runtime init
    docker compose up --wait --wait-timeout 60
    docker compose exec -T app python - <<'PY'
import os, sqlite3, psycopg
url = os.environ["DATABASE_URL"]
db = sqlite3.connect("/data/chanflex.db") if url.startswith("sqlite") else psycopg.connect(url.replace("+psycopg",""))
with db:
    db.execute("INSERT INTO users (id,google_id,email) VALUES ('1','last','test@example.test')")
PY
    if [[ ${2:-} == recovery ]]; then
        expect_recovery() {
            if bash rollout.sh "$1" "$commit" "$2"; then exit 1; fi
            grep "stage=$3 .*outcome=failed" rollout.log
            tail -1 rollout.log | grep outcome=recovered
            [[ $(docker inspect -f '{{.Image}}' "$(docker compose ps -q app)") == "$(docker image inspect -f '{{.Id}}' "$old")" ]]
            docker compose exec -T app python -m app.runtime health
        }
        expect_recovery v2.1.0 "$unready" readiness
        expect_recovery v2.0.0 "$migration" migration
        if bash rollout.sh v3.0.0 "$commit" "$partial"; then exit 1; fi
        tail -1 rollout.log | grep 'backup=/backups/.*outcome=manual'
        [[ -z $(docker compose ps -q app) ]]
        if bash rollout.sh v2.0.0 "$commit" "$migration" --retry; then exit 1; fi
        tail -1 rollout.log | grep outcome=blocked
        backup=$(grep 'outcome=manual' rollout.log | grep -o 'backup=[^ ]*' | cut -d= -f2)
        docker compose run --rm -T app cp "$backup" /data/restored.db
        sed -i 's/chanflex.db/restored.db/' runtime.env
        docker compose up -d --wait --wait-timeout 60
        docker compose exec -T app python - <<'PY'
import sqlite3
live = sqlite3.connect("/data/chanflex.db")
restored = sqlite3.connect("/data/restored.db")
assert restored.execute("SELECT google_id FROM users").fetchall() == [("last",)]
assert live.execute("SELECT name FROM sqlite_schema WHERE name='partial'").fetchall()
assert not restored.execute("SELECT name FROM sqlite_schema WHERE name='partial'").fetchall()
PY
        exit 0
    fi
    if [[ $backend == sqlite ]]; then
        id=$(docker compose ps -q app)
        reject() {
            if bash rollout.sh "${3:-v1.1.0}" "$commit" "$1" --retry; then exit 1; fi
            tail -1 rollout.log | grep "stage=$2 .*outcome=failed"
            [[ $(docker compose ps -q app) == "$id" ]]
            docker compose exec -T app python -m app.runtime health
        }
        reject "localhost:5067/missing@${new#*@}" pull v1.0.1
        docker compose exec -T app cp /data/chanflex.db /data/other.db
        sed -i 's/chanflex.db/other.db/' runtime.env
        reject "$new" preflight
        if bash rollout.sh v1.1.0 "$commit" "$new"; then exit 1; fi
        tail -1 rollout.log | grep outcome=suppressed
        sed -i 's/other.db/chanflex.db/' runtime.env
        docker compose exec -T --user 0 app chown 0 /backups
        reject "$new" preliminary
        docker compose exec -T --user 0 app chown 10001 /backups
        if bash rollout.sh v1.2.0 "$commit" "$broken"; then exit 1; fi
        grep 'stage=final .*outcome=failed' rollout.log
        tail -1 rollout.log | grep 'outcome=resumed'
        [[ $(docker compose ps -q app) == "$id" ]]
        docker compose exec -T app python -m app.runtime health
    fi
    bash rollout.sh v1.1.0 "$commit" "$new" --retry
    grep -Fx "CHANFLEX_IMAGE=$new" .env
    [[ $(docker inspect -f '{{.Image}}' "$(docker compose ps -q app)") == "$(docker image inspect -f '{{.Id}}' "$new")" ]]
    backup=$(tail -1 rollout.log | grep -o 'backup=[^ ]*' | cut -d= -f2)
    if [[ $backend == postgres ]]; then
        docker exec "$COMPOSE_PROJECT_NAME-db" createdb -U postgres restored
        docker compose exec -T app cat "$backup" | docker exec -i "$COMPOSE_PROJECT_NAME-db" pg_restore -e -U postgres -d restored
        for db in postgres restored; do
            docker exec "$COMPOSE_PROJECT_NAME-db" psql -U postgres -d "$db" -Atc 'SELECT google_id FROM users' | grep -Fx last
        done
    else
        docker compose exec -T app python - "$backup" <<'PY'
import sqlite3, sys
for path in ["/data/chanflex.db", sys.argv[1]]:
    restored = sqlite3.connect(":memory:")
    sqlite3.connect(path).backup(restored)
    assert restored.execute("SELECT google_id FROM users").fetchall() == [("last",)]
PY
    fi
    docker compose stop app
    # Keep the same URL, SQLite inode and current schema, losing only the data.
    docker compose run --rm -T app python - <<'PYTHON'
import os, sqlite3, psycopg
url = os.environ["DATABASE_URL"]
db = sqlite3.connect("/data/chanflex.db") if url.startswith("sqlite") else psycopg.connect(url.replace("+psycopg",""))
with db:
    db.execute("DELETE FROM users")
PYTHON
    for action in migrate check; do
        if docker compose run --rm -T app python -m app.runtime "$action"; then
            echo "Accepted empty replacement on $backend during $action"; exit 1
        fi
    done
    docker compose run --rm -T app rm /backups/.expected-users
done
