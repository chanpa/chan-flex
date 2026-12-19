#!/bin/sh
set -eu
run=${1:?Supply the GitHub Actions run ID}
case "$run" in *[!0-9]*) echo "Expected numeric run ID" >&2; exit 1 ;; esac
exec 9>"$(git rev-parse --git-common-dir)/ci-watch-${run}.lock"
flock -n 9 || { echo "Already watching run $run" >&2; exit 1; }
if [ "${2:-}" = --quiet ]; then
    # gh can print a multi-line hint on every successful lookup.
    errors=$(mktemp)
    trap 'rm -f "$errors"' EXIT
    # Surface a failed job as soon as it finishes, even during overlap.
    while :; do
        state=$(gh run view "$run" --json status,conclusion,jobs --jq '
            if any(.jobs[]; (.conclusion // "") as $c |
                $c != "" and $c != "success" and $c != "skipped")
            then "failed"
            elif .status == "completed" then .conclusion
            else "pending" end' 2>"$errors") || {
            cat "$errors" >&2
            echo "CI $run unavailable. Pause overlap." >&2
            exit 1
        }
        case "$state" in
            pending) sleep 10 ;;
            success) echo "CI $run passed"; exit 0 ;;
            *) echo "CI $run needs diagnosis. Pause overlap." >&2; exit 1 ;;
        esac
    done
fi
if gh run watch "$run" --exit-status --compact --interval 10; then
    exit 0
fi
gh run view "$run" --log-failed | awk '/FAILED |AssertionError:|Actual value:|##\[error\]|\.py:[0-9]+:/{if (++n <= 40) print substr($0,1,400)}'
exit 1
