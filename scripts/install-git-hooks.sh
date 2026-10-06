#!/bin/sh
set -eu

repo_root="$(git rev-parse --show-toplevel)"
hooks_dir="$repo_root/.githooks"
existing_hooks_dir="$(git -C "$repo_root" config --local --get core.hooksPath || true)"

if [ -n "$existing_hooks_dir" ] && [ "$existing_hooks_dir" != "$hooks_dir" ]; then
    echo "core.hooksPath is already set to: $existing_hooks_dir" >&2
    echo "Update that setting manually if you want to use this repository's hooks." >&2
    exit 1
fi

if [ ! -x "$hooks_dir/pre-commit" ]; then
    echo "Missing executable hook: $hooks_dir/pre-commit" >&2
    exit 1
fi

git -C "$repo_root" config --local core.hooksPath "$hooks_dir"
echo "Installed repository hooks from $hooks_dir"
