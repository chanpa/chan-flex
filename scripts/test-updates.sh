#!/usr/bin/env bash
# Disposable local release channel. Run from a checkout.
set -euo pipefail
base=${1:?local app image}
export COMPOSE_PROJECT_NAME=poll$$
root=$(mktemp -d)
repo=localhost:5069/$COMPOSE_PROJECT_NAME
cp compose.yaml scripts/{rollout,release-version}.sh "$root"
sed -i s/8001:8001/8069:8001/ "$root/compose.yaml"
seeds=$PWD/scripts
script=$PWD/scripts/updates.sh
sed -n '/^DATABASE_URL=/,/^REDIRECT_URI=/p' scripts/smoke-docker.sh > "$root/runtime.env"
docker run -d --name "$COMPOSE_PROJECT_NAME" -p 127.0.0.1:5069:5000 registry:2
cd "$root"
cleanup() {
    docker compose down || true
    docker rm -fv "$COMPOSE_PROJECT_NAME" || true
    docker run --rm --user 0 -v "$root:/test" "$base" rm -rf /test/data /test/backups
    rm -rf "$root"
}
trap cleanup EXIT
publish() {
    docker build --provenance=false -t "$repo:$1" - <<BUILD
FROM $base
LABEL org.opencontainers.image.version=$1 org.opencontainers.image.revision=abcdef0123456789abcdef0123456789abcdef01
${2:-}
BUILD
    result=$(docker push "$repo:$1")
    [[ $result =~ digest:\ (sha256:[0-9a-f]{64}) ]]
    digest=$repo@${BASH_REMATCH[1]}
}
running() {
    [[ $(docker inspect -f '{{.Image}}' "$(docker compose ps -q app)") == "$(docker image inspect -f '{{.Id}}' "$1")" ]]
    docker compose exec -T app python -m app.runtime health
    docker compose exec -T app python - test@example.test 2 2 < "$seeds/check_cutover.py"
}
publish v1.0.0
old=$digest
echo "CHANFLEX_IMAGE=$old" > .env
mkdir data backups
docker run --rm --user 0 -v "$root:/test" "$base" chown 10001:10001 /test/{data,backups}
docker compose run --rm app python -m app.runtime init
docker compose run --rm -T app python - < "$seeds/seed_rehearsal.py"
docker compose up --wait --wait-timeout 60
# A manual deployment and rollback can both happen between polls.
commit=abcdef0123456789abcdef0123456789abcdef01
publish v1.1.0
docker pull "$digest"
docker stop "$COMPOSE_PROJECT_NAME"
bash rollout.sh v1.1.0 "$commit" "$digest"
running "$digest"
docker start "$COMPOSE_PROJECT_NAME"
bash rollout.sh v1.0.0 "$commit" "$old"
publish v1.1.0 'LABEL rebuilt=yes'
bash "$script" resume
if bash "$script" poll; then echo "Accepted changed manual release"; exit 1; fi
if bash rollout.sh v1.1.0 "$commit" "$digest"; then echo "Manual digest changed"; exit 1; fi
running "$old"
bash "$script" pause
publish v1.10.0
new=$digest
publish v1.9.0
bash "$script" poll
running "$old"
bash "$script" pause
docker stop "$COMPOSE_PROJECT_NAME"
docker compose restart app
docker compose up --wait --wait-timeout 60
bash "$script" poll
running "$old"
bash "$script" resume
if bash "$script" poll; then exit 1; fi
running "$old"
docker start "$COMPOSE_PROJECT_NAME"
bash "$script" poll
running "$new"
publish v1.8.0
publish v2.0.0-rc
publish v02.0.0
before=$(docker compose ps -q app)
bash "$script" poll
[[ $(docker compose ps -q app) == "$before" ]]
publish v1.10.0 'LABEL rebuilt=yes'
if bash "$script" poll; then exit 1; fi
running "$new"
publish v2.0.0
mv backups saved
if bash "$script" poll; then exit 1; fi
mv saved backups
bash "$script" poll | grep outcome=suppressed
running "$new"
bash "$script" retry
running "$digest"
