#!/usr/bin/env bash
set -euo pipefail
umask 077

if (( EUID == 0 )); then
    echo 'Run make server-setup as the account that owns Docker and /srv/chanflex. The script uses sudo only for system operations.' >&2
    exit 2
fi

repo=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
install_dir=${CHANFLEX_INSTALL_DIR:-/srv/chanflex}

say() { printf '\n%s\n' "$1"; }
ask() {
    local name=$1 prompt=$2 value
    read -r -p "$prompt: " value
    [[ -n $value ]] || { echo "$name cannot be empty" >&2; exit 2; }
    printf -v "$name" '%s' "$value"
}
secret() {
    local name=$1 prompt=$2 value
    read -r -s -p "$prompt: " value
    printf '\n'
    [[ -n $value ]] || { echo "$name cannot be empty" >&2; exit 2; }
    printf -v "$name" '%s' "$value"
}
write_runtime() {
    local database_url=$1 tmp
    tmp=$(mktemp "$install_dir/runtime.env.XXXXXX")
    chmod 600 "$tmp"
    {
        printf 'DATABASE_URL=%s\n' "$database_url"
        printf 'SECRET_KEY=%s\n' "$secret_key"
        printf 'ADMIN_EMAIL=%s\n' "$admin_email"
        printf 'GOOGLE_CLIENT_ID=%s\n' "$google_client_id"
        printf 'GOOGLE_CLIENT_SECRET=%s\n' "$google_client_secret"
        printf 'REDIRECT_URI=https://flex.chanpalizer.com/auth/callback/google\n'
    } > "$tmp"
    mv "$tmp" "$install_dir/runtime.env"
}
prepare_files() {
    mkdir -p "$install_dir/data" "$install_dir/backups"
    chmod 700 "$install_dir"
    cp "$repo/compose.yaml" "$install_dir/compose.yaml"
    cp "$repo/scripts/updates.sh" "$repo/scripts/release-version.sh" \
        "$repo/scripts/rollout.sh" "$install_dir/"
    chmod 700 "$install_dir"/*.sh
}
configure_release() {
    ask image 'Paste the full verified image reference (ghcr.io/...@sha256:...)'
    [[ $image =~ ^ghcr\.io/[^[:space:]@]+@sha256:[0-9a-f]{64}$ ]] || {
        echo 'Expected a GHCR image reference pinned by sha256 digest.' >&2; exit 2;
    }
    docker pull "$image"
    printf 'CHANFLEX_IMAGE=%s\n' "$image" > "$install_dir/.env"
    chmod 600 "$install_dir/.env"
}
configure_google() {
    ask admin_email 'Admin email'
    ask google_client_id 'Google OAuth client ID'
    secret secret_key 'Existing SECRET_KEY (paste from old app to keep sessions valid)'
    secret google_client_secret 'Google OAuth client secret'
}
fix_ownership() {
    docker run --rm --user 0 -v "$install_dir/data:/data" \
        -v "$install_dir/backups:/backups" "$image" sh -ec \
        'chown -R 10001:10001 /data /backups && chmod 700 /data /backups'
}
start_and_check() {
    cd "$install_dir"
    if ! docker compose run --rm app python -m app.runtime check; then
        echo 'Database readiness failed. The existing app remains stopped. Keep recovery.db and inspect runtime.env and the database path.' >&2
        return 1
    fi
    if ! docker compose up -d --wait --wait-timeout 60; then
        echo 'Docker did not become healthy. The old app remains stopped. Check these logs:' >&2
        docker compose ps -a >&2 || true
        docker compose logs --tail 100 app >&2 || true
        echo "Recovery copy: $install_dir/recovery.db. Do not start the old app until schema compatibility is confirmed." >&2
        return 1
    fi
    if ! curl -fsS -H 'Host: flex.chanpalizer.com' http://127.0.0.1:8001/healthz; then
        echo 'The container is running but HTTP health failed. Check:' >&2
        docker compose ps -a >&2 || true
        docker compose logs --tail 100 app >&2 || true
        echo "Recovery copy: $install_dir/recovery.db. The old app remains stopped." >&2
        return 1
    fi
    printf '\nOpen https://flex.chanpalizer.com, sign in, and verify your training history.\n'
}
setup_empty() {
    say 'Clean install. This creates a new database. Choose this only for an empty installation.'
    [[ ! -e "$install_dir/data/chanflex.db" ]] || { echo 'Database file already exists; stopping.' >&2; exit 1; }
    mkdir -p "$install_dir"
    configure_release
    configure_google
    prepare_files
    write_runtime 'sqlite+aiosqlite:////data/chanflex.db'
    image=$(sed -n 's/^CHANFLEX_IMAGE=//p' "$install_dir/.env")
    fix_ownership
    cd "$install_dir"
    docker compose run --rm app python -m app.runtime init
    start_and_check
}
setup_existing() {
    local source_db
    say 'Existing SQLite install migration. The old app will be stopped before copying its database.'
    mkdir -p "$install_dir"
    ask source_db 'Absolute path to the old chanflex.db'
    [[ -f $source_db ]] || { echo "Database not found: $source_db" >&2; exit 1; }
    python3 "$repo/scripts/stage_sqlite.py" preflight "$install_dir"
    read -r -p 'Old systemd service name [chanflex.service]: ' service
    service=${service:-chanflex.service}
    configure_release
    configure_google
    prepare_files
    write_runtime 'sqlite+aiosqlite:////data/chanflex.db'
    image=$(sed -n 's/^CHANFLEX_IMAGE=//p' "$install_dir/.env")
    say "Ready to stop $service and take a consistent SQLite backup from $source_db."
    read -r -p 'Continue? [y/N] ' answer
    [[ $answer =~ ^[Yy]$ ]] || exit 1
    python3 "$repo/scripts/stage_sqlite.py" preflight "$install_dir"
    sudo systemctl disable --now "$service"
    if [[ $(sudo systemctl show --property=ActiveState --value "$service") != inactive ]]; then
        echo "Cannot confirm $service is inactive. Aborting before copying or starting Docker." >&2
        exit 1
    fi
    trap 'status=$?; echo "Migration halted after stopping $service. Preserve completed files and review docs/deployment.md before restarting either app." >&2; exit "$status"' ERR
    python3 "$repo/scripts/stage_sqlite.py" transfer "$install_dir" "$source_db"
    fix_ownership
    cd "$install_dir"
    docker compose run --rm app python -m app.runtime migrate
    start_and_check
    trap - ERR
    say 'Confirm existing sessions in the browser before enabling updates or restoring public traffic.'
}
enable_updates() {
    [[ -f "$install_dir/compose.yaml" && -f "$install_dir/.env" && -f "$install_dir/runtime.env" ]] || {
        echo "Finish Docker setup first in $install_dir." >&2; exit 1;
    }
    prepare_files
    cd "$install_dir"
    command -v docker >/dev/null && docker compose ps --status running | grep -q app || {
        echo 'Start and verify the Docker app before enabling updates.' >&2; exit 1;
    }
    if ! command -v flock >/dev/null || ! command -v curl >/dev/null || \
        ! command -v jq >/dev/null || ! command -v crontab >/dev/null; then
        if command -v apt-get >/dev/null; then
            sudo apt-get update
            sudo apt-get install -y util-linux curl jq cron
        else
            echo 'Missing flock, curl, jq or cron. Install them with this server OS package manager.' >&2
            exit 1
        fi
    fi
    if command -v systemctl >/dev/null; then
        if systemctl list-unit-files cron.service >/dev/null 2>&1; then
            sudo systemctl enable --now cron.service
        elif systemctl list-unit-files crond.service >/dev/null 2>&1; then
            sudo systemctl enable --now crond.service
        fi
    fi
    (crontab -l 2>/dev/null | grep -vF 'updates.sh poll' || true
        printf '*/10 * * * * cd %s && umask 077 && /bin/bash updates.sh poll >>updates.log 2>&1\n' "$install_dir") | crontab -
    bash updates.sh resume
    echo "Automatic updates enabled. Check with: test -f $install_dir/.updates-enabled"
}

image=
printf 'Chan Flex server setup\n\n1) Clean install\n2) Migrate existing SQLite install\n3) Enable automatic updates\n'
read -r -p 'Choose 1, 2 or 3: ' choice
case $choice in
    1) setup_empty ;;
    2) setup_existing ;;
    3) enable_updates ;;
    *) echo 'Choose 1, 2 or 3.' >&2; exit 2 ;;
esac
