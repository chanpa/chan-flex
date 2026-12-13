#!/bin/sh
set -eu
run=${1:?Supply the GitHub Actions run ID}
case "$run" in *[!0-9]*) echo "Expected numeric run ID" >&2; exit 1 ;; esac
exec 9>"$(git rev-parse --git-common-dir)/ci-watch-${run}.lock"
flock -n 9 || { echo "Already watching run $run" >&2; exit 1; }
if gh run watch "$run" --exit-status --compact --interval 10; then
    exit 0
fi
gh run view "$run" --log-failed | awk '/FAILED |AssertionError:|Actual value:|##\[error\]|\.py:[0-9]+:/{if (++n <= 40) print substr($0,1,400)}'
exit 1
