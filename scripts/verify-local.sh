#!/bin/sh
set -eu
if [ "${VERIFY_WORKTREE:-}" != "$(pwd -P)" ] || [ -z "${VERIFY_PENDING:-}" ]; then
    exec python3 "$(dirname "$0")/verification.py" "$0" "$@"
fi
unset PYTEST_ADDOPTS PYTEST_PLUGINS UPDATE_UI_SCREENSHOTS MAKEFLAGS MFLAGS MAKEOVERRIDES
tree() {
    status=$(git status --porcelain --untracked-files=normal)
    if [ -n "$status" ]; then
        echo "Verify from a clean checkout." >&2
        exit 1
    fi
    git rev-parse 'HEAD^{tree}'
}
before=$(tree)
mode=full
if [ "$#" -gt 0 ]; then
    base=$(git rev-parse --verify --end-of-options "$1^{commit}")
    git merge-base --is-ancestor "$base" HEAD
    scope=$(python3 "$(dirname "$0")/change_scope.py" --base "$base")
    case "$scope" in
        docs)
            echo "Documentation only. Skipping focused tests."
            exit 0 ;;
    esac
    make check-uv check-node
    mode="focused:$base:$(git rev-parse HEAD)"
fi
cache=$(git rev-parse --path-format=absolute --git-common-dir)/verified
mkdir -p "$cache"
inputs=$(mktemp)
trap 'rm -f "$inputs"' EXIT
{
    echo "$before"
    echo "$mode"
    uname -smr
    uv --version
    uv run --locked python -VV
    node --version
    npm --version
} > "$inputs"
key=$(git hash-object "$inputs")
if [ -f "$cache/$key" ] && [ -z "${CI:-}" ] && [ -z "${FORCE_VERIFY:-}" ]; then
    echo "Already verified tree $before ($mode) with these tool versions."
    exit 0
fi
rm -f "$cache/$key"
if [ "$mode" = full ]; then
    make test
    make test-e2e
else
    make check-focused BASE="$base"
fi
after=$(tree)
[ "$before" = "$after" ] || { echo "Tree changed during verification." >&2; exit 1; }
cp "$inputs" "$VERIFY_PENDING/$key"
