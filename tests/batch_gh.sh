#!/bin/sh
# Serve static API reads without starting Python thousands of times.
# Delegate mutations, filters and simulated concurrent edits to batch_gh.py.
dir=${0%/*}
key=${2#repos/chanpa/chan-flex/}
if [ "$1" = api ] && { [ "$#" = 2 ] || [ "$3 $4" = "--paginate --slurp" ]; } &&
   command -v jq >/dev/null; then
    result=$(jq -er --arg key "$key" --arg option "$3" '
        select(has($key) and .edit.after != $key) | .[$key]
        | if $option == "--paginate" then "\(length) \(tojson)"
          elif type == "object" then "1 \(tojson)"
          else empty end
    ' "$dir/responses") && {
        pages=${result%% *}
        while :; do
            printf '%s\n' "$key" >> "$dir/requests"
            [ "$pages" -gt 1 ] || break
            pages=$((pages - 1))
        done
        printf '%s\n' "${result#* }"
        exit 0
    }
fi
exec python3 "$dir/batch_gh.py" "$@"
