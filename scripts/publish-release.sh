#!/usr/bin/env bash
set -eu
scripts/release-eligible.sh
ref="$IMAGE:${GITHUB_REF#refs/tags/}"

# Concurrency is serialized by version in Actions. Fail closed on registry errors.
if result=$(docker buildx imagetools inspect "$ref" 2>&1); then
    echo "$ref is already published" >&2
    exit 1
elif [[ $result != "ERROR: $ref: not found" ]]; then
    echo "$result" >&2
    exit 1
fi

scripts/smoke-docker.sh "$ref" >&2
result=$(docker push "$ref")
echo "$result" >&2
[[ $result =~ digest:\ (sha256:[0-9a-f]{64}) ]]
echo "$IMAGE@${BASH_REMATCH[1]}"
