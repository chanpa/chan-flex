#!/usr/bin/env bash
set -eu
scripts/release-eligible.sh
tag=${GITHUB_REF#refs/tags/}
[[ $(git rev-parse HEAD) == "$GITHUB_SHA" ]]
docker build --platform linux/amd64 --provenance=false \
    --label "org.opencontainers.image.version=$tag" \
    --label "org.opencontainers.image.revision=$GITHUB_SHA" \
    --label "org.opencontainers.image.source=https://github.com/$GITHUB_REPOSITORY" \
    -t "$IMAGE:$tag" .
