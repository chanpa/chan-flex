#!/usr/bin/env bash
# Run in the private, persistent Compose installation directory.
set -euo pipefail
umask 077
export LC_ALL=C
exec 8>.updates.lock
case ${1:-} in
    pause) flock 8; rm -f .updates-enabled; exit ;;
    resume) flock 8; touch .updates-enabled; exit ;;
    poll) flock -n 8 || exit 0 ;;
    retry) flock -n 8 ;;
    *) echo "Expected poll, pause, resume or retry" >&2; exit 2 ;;
esac
[[ -f .updates-enabled ]] || { echo paused; exit 0; }
if [[ -e .recovery-required ]]; then
    cat .recovery-required >&2
    exit 1
fi

installed=$(sed -n 's/^CHANFLEX_IMAGE=//p' .env)
[[ $installed =~ ^(localhost:[0-9]+|ghcr\.io)/[a-z0-9./_-]+@sha256:[0-9a-f]{64}$ ]]
repo=${installed%@*}
name=${repo#*/}
labels='{{index .Config.Labels "org.opencontainers.image.version"}} {{index .Config.Labels "org.opencontainers.image.revision"}}'
identity=$(docker image inspect -f "$labels" "$installed")
current=${identity% *}
number='(0|[1-9][0-9]*)'
stable="^v$number[.]$number[.]$number$"
[[ $current =~ $stable && ${identity#* } =~ ^[0-9a-f]{40}$ ]]
echo "$(date -u +%FT%TZ) tag=$current commit=${identity#* } image=$installed outcome=installed"

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
request=(curl -q -fsS --max-time 60)
if [[ $repo == ghcr.io/* ]]; then
    login=()
    if [[ -f registry.netrc ]]; then login=(--netrc-file registry.netrc); fi
    "${request[@]}" "${login[@]}" "https://ghcr.io/token?service=ghcr.io&scope=repository:$name:pull" |
        jq -er '"Authorization: Bearer " + (.token // .access_token | select(length > 0))' > "$tmp/auth"
    request+=(-H "@$tmp/auth")
    api=https://ghcr.io/v2/$name
else
    api=http://${repo%%/*}/v2/$name
fi

# Follow the registry's pagination cursor only on this package and host.
url="$api/tags/list?n=100"
while :; do
    "${request[@]}" -D "$tmp/headers" "$url" | jq -er '.tags[]' >> "$tmp/tags"
    next=$(sed -nE 's/^Link: *<([^>]+)>.*rel="next".*/\1/Ip' "$tmp/headers")
    [[ -n $next ]] || break
    if [[ $next == /* ]]; then next=${api%/v2/*}$next; fi
    [[ $next == "$api/tags/list?"* && $next != "$url" ]]
    url=$next
done
tag=$(grep -Ex "$stable" "$tmp/tags" | sort -V | tail -1)
if [[ $(printf '%s\n' "$current" "$tag" | sort -V | tail -1) != "$tag" ]]; then exit 0; fi
hash=$("${request[@]}" -H "Accept: application/vnd.oci.image.index.v1+json" \
    -H "Accept: application/vnd.oci.image.manifest.v1+json" \
    -H "Accept: application/vnd.docker.distribution.manifest.v2+json" \
    "$api/manifests/$tag" | sha256sum)
image=$repo@sha256:${hash%% *}
mkdir -p .release-images
remember() {
    local file=.release-images/$1
    if [[ -e $file && $(cat "$file") != "$2" ]]; then
        echo "tag=$1 image=$2 outcome=changed" >&2
        exit 1
    fi
    echo "$2" > "$file.next"
    mv "$file.next" "$file"
}
remember "$current" "$installed"
remember "$tag" "$image"
[[ $tag != "$current" ]] || exit 0
args=()
if [[ -e .failed-releases/$tag ]]; then
    read -r failed commit previous < ".failed-releases/$tag"
    [[ $tag == "$failed" && $previous == "$image" ]]
    if [[ $1 != retry ]]; then
        echo "tag=$tag commit=$commit image=$image outcome=suppressed"
        exit 0
    fi
    args+=(--retry)
elif [[ $1 == retry ]]; then
    echo "No failed rollout for $tag" >&2
    exit 1
fi
docker pull "$image"
identity=$(docker image inspect -f "$labels" "$image")
[[ ${identity% *} == "$tag" ]]
bash rollout.sh "$tag" "${identity#* }" "$image" "${args[@]}"
