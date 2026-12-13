#!/usr/bin/env bash
# Run in a checkout with a disposable Docker daemon and free loopback ports.
set -euo pipefail
unset CHANFLEX_IMAGE COMPOSE_FILE COMPOSE_ENV_FILES
root=$(mktemp -d)
export COMPOSE_PROJECT_NAME=journey${root##*.}
COMPOSE_PROJECT_NAME=${COMPOSE_PROJECT_NAME,,}
export IMAGE=localhost:5070/$COMPOSE_PROJECT_NAME
export GITHUB_ACTOR=test RELEASE_ACTORS=test GITHUB_REF_PROTECTED=true GITHUB_REPOSITORY=test/$COMPOSE_PROJECT_NAME
repo=$PWD
sha=$(git rev-parse HEAD)
export JOURNEY_ROOT=$root
cp compose.yaml scripts/{updates,rollout,release-version}.sh "$root"
sed -n '/^DATABASE_URL=/,/^REDIRECT_URI=/p' scripts/smoke-docker.sh > "$root/runtime.env"
git init -q --bare "$root/remote.git"
git clone -q --no-tags . "$root/source"
cd "$root"
echo "Disposable installation $root ($COMPOSE_PROJECT_NAME)"
cleanup() {
    if [[ -n ${timer:-} ]]; then kill "$timer" || true; wait "$timer" || true; fi
    if [[ -f .env ]]; then
        docker compose down || true
        docker run --rm --user 0 -v "$root:/test" "$old" rm -rf /test/data /test/backups
        docker image rm "chanflex-previous:${old##*:}" || true
    fi
    docker rm -fv "$COMPOSE_PROJECT_NAME" || true
    docker image rm "$IMAGE:v1.0.0" "$IMAGE:v1.0.1" || true
    rm -rf "$root"
}
trap cleanup EXIT
docker run -d --rm --name "$COMPOSE_PROJECT_NAME" -p 127.0.0.1:5070:5000 registry:2
(
    cd source
    git checkout -q --detach "$sha^"
    GITHUB_SHA=$(git rev-parse HEAD)
    export GITHUB_SHA GITHUB_REF=refs/tags/v1.0.0
    scripts/build-release.sh
    docker push "$IMAGE:v1.0.0"
    docker image inspect -f '{{index .RepoDigests 0}}' "$IMAGE:v1.0.0" > ../previous
)
old=$(cat previous)
[[ $old == "$IMAGE@sha256:"* ]]
echo "CHANFLEX_IMAGE=$old" > .env
mkdir data backups
docker run --rm --user 0 -v "$root:/test" "$old" chown 10001:10001 /test/{data,backups}
docker compose run --rm -T app python -m app.runtime init
docker compose run --rm -T app python - < "$repo/scripts/seed_rehearsal.py"
docker compose up --wait --wait-timeout 60
browser() { (cd "$repo" && uv run --locked python scripts/check_release_browser.py); }
browser
original=$(docker compose ps -q app)

cat > remote.git/hooks/post-receive <<'HOOK'
#!/usr/bin/env bash
set -euo pipefail
read -r _ GITHUB_SHA GITHUB_REF
export GITHUB_SHA GITHUB_REF
unset $(git rev-parse --local-env-vars)
cd "$JOURNEY_ROOT/source"
git fetch ../remote.git "$GITHUB_REF"
git checkout -q --detach "$GITHUB_SHA"
scripts/release-eligible.sh || exit 0
make test
git diff --exit-code -- app/frontend/static/styles.css
scripts/build-release.sh
scripts/publish-release.sh > ../published
HOOK
chmod +x remote.git/hooks/post-receive
bash updates.sh resume
(while bash updates.sh poll; do sleep 2; done) &
timer=$!
push() { timeout 300 git -C "$repo" push "$root/remote.git" "$sha:$1"; }
push refs/heads/test
push refs/tags/demo
[[ ! -e published && $(docker compose ps -q app) == "$original" ]]
push refs/tags/v1.0.1
new=$(cat published)
[[ $new == "$IMAGE@sha256:"* && $new != "$old" ]]
deadline=$((SECONDS + 180))
until grep -F "tag=v1.0.1 commit=$sha image=$new " rollout.log 2>/dev/null | grep 'outcome=success'; do
    kill -0 "$timer"
    (( SECONDS < deadline )) || exit 1
    sleep 2
done
id=$(docker compose ps -q app)
[[ $(docker inspect -f '{{.Image}}' "$id") == "$(docker image inspect -f '{{.Id}}' "$new")" ]]
[[ $(docker inspect -f '{{index .Config.Labels "org.opencontainers.image.revision"}}' "$id") == "$sha" ]]
browser
