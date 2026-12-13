#!/usr/bin/env bash
# Run in the private Compose installation directory.
set -Eeuo pipefail
umask 077
tag=${1:?release tag}
commit=${2:?commit SHA}
image=${3:?image digest}
digest='^[a-z0-9][a-z0-9.:/_-]*@sha256:[0-9a-f]{64}$'
source "$(dirname "$0")/release-version.sh"
if ! [[ $tag =~ $stable && $commit =~ ^[0-9a-f]{40}$ && $image =~ $digest ]]; then
    echo "Expected vX.Y.Z, full commit SHA and repository@sha256:digest" >&2
    exit 2
fi
exec 9>.deploy.lock
flock -n 9 || { echo "Upgrade already running" >&2; exit 1; }
stage=preflight
backup=none
previous=unknown
record() {
    echo "$(date -u +%FT%TZ) stage=$stage tag=$tag commit=$commit image=$image previous=$previous backup=${backup:-none} outcome=$1" | tee -a rollout.log >&2
}
if [[ -e .recovery-required ]]; then
    cat .recovery-required >&2
    record blocked
    exit 1
fi
mkdir -p .failed-releases
failed=.failed-releases/$tag
release="$tag $commit $image"
if [[ -f $failed ]] && [[ ${4:-} != --retry || $(cat "$failed") != "$release" ]]; then
    record suppressed
    exit 1
fi
manual() {
    if [[ -e .recovery-required ]]; then
        echo "Pause updates, stop writers and preserve later writes. See docs/rollout.md for recovery." >&2
        record manual
    fi
}
fail() {
    if (( BASH_SUBSHELL )); then exit 1; fi
    record failed
    if [[ $stage == migration || $stage == readiness ]]; then
        docker compose stop app
        stage=rollback
        [[ $compatible == yes ]]
        export CHANFLEX_IMAGE=$previous
        docker compose run --rm -T app python -m app.runtime check
        docker compose up -d --wait --wait-timeout 60
        verify_running
        record recovered
        rm .recovery-required
    fi
    exit 1
}
trap fail ERR
previous=$(sed -n 's/^CHANFLEX_IMAGE=//p' .env)
[[ $previous =~ $digest && $(cat .env) == "CHANFLEX_IMAGE=$previous" ]]
export CHANFLEX_IMAGE=$previous
current=$(docker image inspect -f '{{index .Config.Labels "org.opencontainers.image.version"}}' "$previous")
remember "$current" "$previous"
remember "$tag" "$image"
echo "$release" > "$failed"
[[ -d data && -d backups ]]

verify_running() {
    local id expected
    id=$(docker compose ps -q app)
    expected=$(docker image inspect -f '{{.Id}}' "$CHANFLEX_IMAGE")
    [[ $(docker inspect -f '{{.Image}}' "$id") == "$expected" ]]
    docker compose exec -T app python -m app.runtime health
}

verify_running
# A replacement can see a different bind mount or runtime.env from the live service.
identity='
import hashlib, os
from pathlib import Path
from sqlalchemy.engine import make_url
value = os.environ["DATABASE_URL"]
url = make_url(value)
if url.drivername == "sqlite+aiosqlite":
    path = Path(url.database).resolve(strict=True)
    path.relative_to("/data")
    value += f":{path.stat().st_dev}:{path.stat().st_ino}"
print(hashlib.sha256(value.encode()).hexdigest())
'
live=$(docker compose exec -T app python -c "$identity")
configured=$(docker compose run --rm -T app python -c "$identity")
[[ $live == "$configured" ]]
docker image tag "$previous" "chanflex-previous:${previous##*:}"
stage=pull
record started
docker image inspect "$image" >/dev/null 2>&1 || docker pull "$image"
[[ $(docker image inspect -f '{{index .Config.Labels "org.opencontainers.image.version"}} {{index .Config.Labels "org.opencontainers.image.revision"}}' "$image") == "$tag $commit" ]]
export CHANFLEX_IMAGE=$image

snapshot() {
    docker compose run --rm -T app python scripts/backup_database.py .
}
stage=preliminary
backup=$(snapshot)
record checked
stage=stop
echo "$release previous=$previous" > .recovery-required
trap manual EXIT
docker compose stop app
stage=final
if ! final=$(snapshot); then
    record failed
    export CHANFLEX_IMAGE=$previous
    stage=resume
    docker compose start app --wait --wait-timeout 60
    verify_running
    record resumed
    rm .recovery-required
    exit 1
fi
backup=$final
echo "backup=$backup" >> .recovery-required
# A failed non-transactional migration may change tables without advancing
# Alembic's revision. Require a matching candidate head BEFORE migration.
compatible=no
if docker compose run --rm -T app python -m app.runtime check; then
    compatible=yes
fi
stage=migration
record started
docker compose run --rm -T app python -m app.runtime migrate
stage=readiness
docker compose up -d --wait --wait-timeout 60
verify_running
stage=install
printf 'CHANFLEX_IMAGE=%s\n' "$image" > .env.next
mv .env.next .env
record success
rm "$failed" .recovery-required
