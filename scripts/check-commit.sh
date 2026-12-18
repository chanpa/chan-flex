#!/usr/bin/env bash
set -eu
tests=(tests/test_health.py)
declare -A targets=()
while IFS= read -r -d '' path; do
    case "$path" in
        tests/test_*.py) tests+=("$path") ;;
        app/*session*) targets[test-python-sessions]=1 ;;
        app/*program*|app/*plan*) targets[test-python-programs]=1 ;;
        app/*progress*) targets[test-python-progress]=1 ;;
    esac
    case "$path" in
        app/frontend/*|package*.json|tailwind.config.*)
            targets[check-css]=1
            targets[check-html]=1 ;;
    esac
done < <(git diff --cached --name-only --diff-filter=ACMR -z)
if [[ -v targets[check-css] ]]; then
    npm ci
fi
if (( ${#targets[@]} )); then
    make "${!targets[@]}"
fi
uv run --locked pytest -q "${tests[@]}"
