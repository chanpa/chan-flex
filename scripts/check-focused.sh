#!/bin/sh
set -eu

# Inspect the entire branch, including the old side of renames and deletions.
base=${1:?Supply the reviewed base commit}
uv run --locked pytest -q tests/test_health.py
if ! git diff --quiet --no-renames "$base" HEAD -- alembic alembic.ini app/db 'app/*_v[0-9]*.py'; then
    uv run --locked pytest -q tests -k 'upgrade or migration or downgrade'
fi
if ! git diff --quiet --no-renames "$base" HEAD -- app alembic 'seed*.py'; then
    uv run --locked pytest -q tests -k 'private or privacy or owner or another_user or another_account or access or isolated'
fi
python3 scripts/focused_browser.py "$base"
