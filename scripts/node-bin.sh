#!/bin/sh
# Print the installed bin directory for the major pinned by .nvmrc.
set -eu
major=$(sed 's/^v//; s/\..*//' .nvmrc)
if [ "$(node -p 'process.versions.node.split(".")[0]' 2>/dev/null || true)" = "$major" ]; then
    dirname "$(command -v node)"
    exit
fi
for root in "${NVM_DIR:-$HOME/.nvm}/versions/node" "$HOME/.nvm/versions/node" "${XDG_DATA_HOME:-$HOME/.local/share}/nvm"; do
    version=$(ls -1 "$root" 2>/dev/null | grep "^v$major\." | sort -V | tail -1)
    if [ -n "$version" ] && [ -x "$root/$version/bin/node" ]; then
        echo "$root/$version/bin"
        exit
    fi
done
exit 1
