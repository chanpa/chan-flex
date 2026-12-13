#!/usr/bin/env bash
set -eu
export GITHUB_ACTOR=maintainer RELEASE_ACTORS="owner maintainer" GITHUB_REF_PROTECTED=true
eligible() { GITHUB_REF="$1" scripts/release-eligible.sh; }
eligible refs/tags/v1.2.3
for ref in heads/v1.2.3 tags/demo tags/v1.2.3-rc1 tags/v01.2.3 tags/v1.2 tags/v1.2.3+build; do
    if eligible "refs/$ref"; then exit 1; fi
done
if GITHUB_ACTOR=main eligible refs/tags/v1.2.3; then exit 1; fi
if GITHUB_REF_PROTECTED=false eligible refs/tags/v1.2.3; then exit 1; fi

# Manual rollout must reject the same noncanonical version before deployment.
(
    root=$(mktemp -d)
    trap 'rm -rf "$root"' EXIT
    rollout=$PWD/scripts/rollout.sh
    cd "$root"
    status=0
    bash "$rollout" v01.2.3 "$(printf %040d 0)" "localhost:5066/test@sha256:$(printf %064d 0)" || status=$?
    [[ $status == 2 ]]
)

# Use a fresh loopback registry in the Docker daemon's network namespace.
docker run -d --rm --name "test-release-$$" --network host \
    -e REGISTRY_HTTP_ADDR=127.0.0.1:5066 registry:2
trap 'docker stop "test-release-$$"' EXIT
export IMAGE=localhost:5066/test GITHUB_REF=refs/tags/v1.2.3
export GITHUB_SHA=$(git rev-parse HEAD)
export GITHUB_REPOSITORY=example/test
scripts/build-release.sh
# Substitute a broken candidate. The same version must remain available for publication.
candidate="$IMAGE:v1.2.3"
original="$IMAGE:original-$$"
docker tag "$candidate" "$original"
docker build -t "$candidate" - <<EOF
FROM $candidate
CMD ["false"]
EOF
if scripts/publish-release.sh; then exit 1; fi
docker tag "$original" "$candidate"
docker image rm "$original"
release=$(scripts/publish-release.sh)
docker image rm "$candidate"
docker pull "$release"
[[ $(docker inspect --format '{{ index .Config.Labels "org.opencontainers.image.revision" }}' "$release") == "$GITHUB_SHA" ]]
docker tag "$release" "$candidate"
if scripts/publish-release.sh; then exit 1; fi
