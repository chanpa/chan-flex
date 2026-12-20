#!/usr/bin/env bash
set -eu
scope=$(python3 scripts/change_scope.py --cached)
if [[ $scope == docs ]]; then
    echo "Documentation only. Skipping commit tests."
    exit 0
fi
make check-quality
tests=()
declare -A selected=()
select_test() {
    if [[ -z ${selected[$1]:-} ]] && git --literal-pathspecs ls-files --error-unmatch -- "$1" >/dev/null 2>&1; then
        selected[$1]=1
        tests+=("$1")
    fi
}

select_test tests/test_health.py
declare -A targets=()
# Treat a rename as deletion plus addition so either path can trigger batch checks.
while IFS= read -r -d '' status && IFS= read -r -d '' path; do
    case "$path" in
        scripts/batch*.py|scripts/verification.py|scripts/verify-local.sh|scripts/check-focused.sh|scripts/focused_browser.py|scripts/change_scope.py|tests/batch_gh.py|tests/batch_gh.sh)
            select_test tests/test_workflow.py
            select_test tests/test_obsolete_verification.py ;;
    esac
    [[ $status != D ]] || continue
    case "$path" in
        tests/test_*.py) select_test "$path" ;;
        app/*session*) targets[test-python-sessions]=1 ;;
        app/*program*|app/*plan*) targets[test-python-programs]=1 ;;
        app/*progress*) targets[test-python-progress]=1 ;;
    esac
    case "$path" in
        app/frontend/*|package*.json|tailwind.config.*)
            targets[check-css]=1
            targets[check-html]=1 ;;
    esac
done < <(git diff --cached --name-status --no-renames --diff-filter=ACDMR -z)
if [[ -v targets[check-css] ]]; then
    npm ci
fi
if (( ${#targets[@]} )); then
    make "${!targets[@]}"
fi
if (( ${#tests[@]} )); then
    # Starting workers costs more than the health check. Reserve them for
    # workflow rehearsals, which each spawn many Git and Python processes.
    workers=()
    if [[ -v selected[tests/test_workflow.py] ]]; then
        workers=(-n "${PYTEST_WORKERS:-auto}" --maxprocesses=8 --dist=worksteal)
    fi
    uv run --locked pytest -q "${workers[@]}" "${tests[@]}"
fi
