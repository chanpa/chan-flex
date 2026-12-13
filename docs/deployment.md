# Deployment

For a fresh image-based installation, see [Docker provisioning](docker.md). The following procedure applies to the legacy host checkout.

ChanFlex is deployed to the systemd service `chanflex` from the server checkout.
The deploy command accepts a remote branch or commit SHA and updates that exact
revision:

```sh
make deploy REF=origin/main
```

Run it from a clean checkout on the server. The script fetches from `origin`,
backs up the configured database, stops the service, checks out the requested
revision, syncs production dependencies from `uv.lock`, applies Alembic
migrations, starts the service, and checks `/healthz`. If an update step fails,
it attempts to return to the previous code revision and start that release.

The script saves backups under
`~/.local/state/chanflex/backups` by default. SQLite databases are copied with
SQLite's online backup API. PostgreSQL databases are saved in `pg_dump` custom
format; the server needs `pg_dump` installed. Set `CHANFLEX_BACKUP_DIR` to use a
different location. These pre-deploy copies stay on the server; configure a
separate off-host backup and retention policy for protection against disk or
host failure.

## Before deploying

1. Build the stylesheet locally with `npm ci && make css`.
2. Commit the generated `app/frontend/static/styles.css` together with its
   source changes. CI checks that the generated file is current.
3. Push the release commit and wait for CI to pass.
4. Deploy `origin/main` or the exact commit SHA from the server.

CI builds the stylesheet, checks that the generated CSS is committed, runs
Ruff lint and formatting checks, and verifies that the application imports.

## Recovery notes

Deploys have a short downtime while systemd is stopped for dependency syncing
and migrations. Database migrations are not automatically downgraded on
failure. Keep schema changes backward-compatible with the previous app version
where possible. If a migration makes the old version unusable, stop the service
and restore the printed pre-deploy backup before starting the old release.
Restoring a backup discards writes made after that backup was taken.

Check service health and logs with:

```sh
sudo systemctl is-active chanflex
sudo journalctl -u chanflex -n 100 --no-pager
```
