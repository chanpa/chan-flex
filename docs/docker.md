# Install Chan Flex on an empty server

For a new installation only. Keep automatic updates disabled. Never run
`init` to recover missing data or transfer an existing installation.

Use Linux with Docker Engine 25+ enabled at boot and Compose 2.30+.
Check `docker version` for the server architecture and confirm the release
supports it (tested on linux/amd64). Copy only [compose.yaml](../compose.yaml)
from the matching release into a new private installation directory. Run all
commands there with the same Docker context. No host Python or checkout is needed.
Authenticate to GHCR with read-only package access if required.

Replace DIGEST with the verified SHA-256 hex value for the release.

```sh
umask 077
image=ghcr.io/chanpa/chan-flex@sha256:DIGEST
docker pull "$image"
printf 'CHANFLEX_IMAGE=%s\n' "$image" > .env
mkdir data backups
docker run --rm --user 0 -v "$PWD/data:/data" -v "$PWD/backups:/backups" "$image" chown 10001:10001 /data /backups
touch runtime.env
chmod 600 runtime.env .env
```

The one-time ownership step accounts for rootless UID mapping. The application
runs as 10001:10001. Back up these directories and secrets separately from the
image. Write these raw lines to runtime.env, replacing placeholders with private
values, without quotes. Register the exact redirect URI in Google OAuth.

```dotenv
DATABASE_URL=sqlite+aiosqlite:////data/chanflex.db
SECRET_KEY=REPLACE_WITH_RANDOM_SECRET
ADMIN_EMAIL=REPLACE_WITH_EMAIL
GOOGLE_CLIENT_ID=REPLACE_WITH_CLIENT_ID
GOOGLE_CLIENT_SECRET=REPLACE_WITH_CLIENT_SECRET
REDIRECT_URI=https://flex.chanpalizer.com/auth/callback/google
```

For external PostgreSQL, supply a dedicated empty database and a role with
migration rights. Replace DATABASE_URL with a URL like
`postgresql+psycopg://user:encoded-password@db.example.org/chanflex?sslmode=require`.
The database must be reachable from the container. The image includes PostgreSQL
17 client tools for servers up through 17. Use the same Compose service and
DATABASE_URL for migrations, backups under /backups and serving. Never put
credentials into build arguments or share rendered Compose configuration.

```sh
docker compose run --rm app python -m app.runtime init
docker compose run --rm app python -m app.runtime check
docker compose up -d --wait --wait-timeout 60
curl -fsS -H 'Host: flex.chanpalizer.com' http://127.0.0.1:8001/healthz
curl -fsS -H 'Host: flex.chanpalizer.com' http://127.0.0.1:8001/static/styles.css -o /dev/null
```

Expect a healthy service and JSON status ok. Inspect `docker compose logs app`
on failure. Startup checks the Alembic revision without migrating. For an
existing installation the separate `python -m app.runtime migrate` command
requires an existing schema. Only run it after stopping writers and verifying
a recovery copy. Keep the TLS proxy on the same host forwarding
https://flex.chanpalizer.com to 127.0.0.1:8001 with the original Host header.
Open the styled landing page, sign in through Google and confirm your dashboard.
Run `docker compose exec app python -m app.runtime health` after signing in.
Initialization creates `backups/.expected-users` with an empty list. The first
runtime check that sees accounts records their IDs there. Keep this private
file with the installation, including during restores. Never reset it to
bypass a missing account warning.

## Offline rehearsal

On an isolated test machine with port 8001 free, build from the checkout with
`docker build -t chanflex:test .` and run `scripts/smoke-docker.sh chanflex:test`.
For a reboot rehearsal, provision a disposable installation, save a record,
and record `docker inspect -f '{{.Image}}' "$(docker compose ps -q app)"`.
Block registry access while preserving database connectivity. Reboot without
stopping the app manually. Confirm the same image ID, healthy status and saved
record before restoring registry access. Docker restarts the existing container
unless explicitly stopped. Keep the installed image and container locally.

See [manual upgrades by digest](rollout.md) after provisioning.
