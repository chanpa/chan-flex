# Move an existing installation to Docker

Schedule a maintenance window covering the final copy, migration and checks.
Keep unattended updates disabled until acceptance. For a genuinely empty
server use [clean provisioning](docker.md). **Never use init during cutover.**
Stop at any error or mismatch and follow the rollback section below.

## Prepare while the old app serves traffic

1. Follow [Docker prerequisites and configuration](docker.md) through writing
   `runtime.env` only. Pull the verified image by digest before the outage.
   Copy [check_cutover.py](../scripts/check_cutover.py) beside Compose. For
   SQLite, defer the ownership change on `data` and `backups` until after
   transfer and copy [stage_sqlite.py](../scripts/stage_sqlite.py) there too.
   Keep the same Google client, secret, callback, admin address and session
   secret from the running service. Check the registered HTTPS callback and
   the proxy's original Host header and loopback upstream on port 8001.
2. Inspect `systemctl cat chanflex.service` privately. Resolve the effective
   DATABASE_URL with its environment file and working directory (legacy
   SQLite defaults to ./chanflex.db there). Verify the absolute file or
   PostgreSQL host, port, database, schema and owner with the old operator.
   Preserve the old unit, enabled state, checkout, virtual environment and
   private configuration. Allow space for both databases and a separate
   recovery copy. Test the procedure on disposable data first.
3. Sign in and record the account email, Active Session URL, logged weights
   and reps, and a Finished Session URL, details and total kg. Keep these
   private. Confirm the old database contains the corresponding IDs.
4. For SQLite run `python3 stage_sqlite.py preflight .` from the private
   installation directory **before blocking traffic**. Use Python with
   SQLite support. Stop if `recovery.db`, `data/chanflex.db` or
   `backups/.expected-users` is present. Also stop if either database has
   a `-wal`, `-shm` or `-journal` file beside it, even if the database itself
   is missing. SQLite can apply a previous installation's changes or remove
   its journal on open. Keep all files intact and choose a fresh destination.

## Freeze writes and copy

Block public traffic at the proxy, retaining operator-only access. Drain
requests and stop all writers including scheduled jobs. On the old host run
`sudo systemctl disable --now chanflex.service` to prevent restart on boot.
Verify the unit is inactive, no worker or other database writer remains and
`ss -ltn 'sport = :8001'` has no listener. Keep the original database untouched.

Record final counts per account using the source database's read-only client.
Include incomplete sets. Investigate missing records before continuing.

```sql
SELECT u.email, count(DISTINCT w.id), count(s.id)
FROM users u LEFT JOIN workout_sessions w ON w.user_id = u.id
LEFT JOIN session_sets s ON s.session_id = w.id
GROUP BY u.id, u.email;
```

Run the following from the new private installation directory with umask 077.
Use new destinations each time and retain the recovery file separately.

### SQLite

Set OLD_DB to the verified absolute path. Use the SQLite backup API through
the same staging script as server setup to include committed WAL data.
Use `sqlite+aiosqlite:////data/chanflex.db` in runtime.env. The script reports
each completed step and refuses to overwrite a file that appeared after
preflight. It checks both databases for sidecar files again during transfer.
Keep the destination private and free of other writers through startup.
Keep the separate recovery copy even if a later step fails.

```sh
set -eu
test -s "$OLD_DB"
python3 stage_sqlite.py transfer . "$OLD_DB"
docker run --rm --user 0 -v "$PWD/data:/data" -v "$PWD/backups:/backups" "$image" \
    chown -R 10001:10001 /data /backups
```

### PostgreSQL

Use matching client tools and protected libpq service entries named old
and candidate. Create a separate empty candidate database owned by the app
role, reachable from Compose. Check the service targets with
`SELECT current_database(), current_user, inet_server_addr(), inet_server_port();`
and point runtime.env at the candidate only. Ensure the role can create
objects and read and write tables. Restore as that role.

```sh
set -eu
test ! -e recovery.dump
pg_dump -Fc -d service=old -f recovery.dump
pg_restore --exit-on-error --single-transaction --no-owner --no-acl -d service=candidate recovery.dump
```

## Verify and switch

Supply email, sessions and sets from the frozen source. Repeat the check
for each expected account before and after migration. A schema check alone
cannot identify the correct training history. SQLite staging records the
verified recovery copy's account IDs in `backups/.expected-users`. For
PostgreSQL the first successful check records those IDs. Preserve
this private file separately from the database, including during restores.
Migration, startup and readiness reject a missing marker or missing recorded
accounts. This safeguard cannot detect loss of individual sessions.

```sh
set -eu
check_records() {
    docker compose run --rm -T app python - "$email" "$sessions" "$sets" < check_cutover.py
}
check_records
docker compose run --rm app python -m app.runtime migrate
docker compose run --rm app python -m app.runtime check
check_records
docker compose up -d --wait --wait-timeout 60
curl -fsS -H 'Host: flex.chanpalizer.com' http://127.0.0.1:8001/healthz
```

Expect status ok. Through the existing HTTPS proxy check styles, sign in
with Google, confirm the dashboard account, resume the same Active Session
and compare logged sets. Open the saved Finished Session from history and
compare its URL, exercises, weights, reps and total kg. Avoid training edits
during validation. Reopen traffic only after all checks pass. Keep the old
service disabled and retain recovery material until backups have been tested.

## Roll back a failed cutover

Keep maintenance mode on. Preserve logs and the candidate data. Run
`docker compose down`, confirm no containers or migration jobs remain and
check port 8001 again. If any new writes may have landed, keep both services
offline, back up both copies and reconcile changes before selecting the
authoritative database. Never overwrite newer records. If no changes need
preserving, confirm the old unit still targets the frozen source. Restore
its original boot setting and run `sudo systemctl start chanflex.service`.
Repeat health, sign-in and both session checks before restoring traffic.
Start any later attempt in a new directory with a fresh final copy.

## Disposable rehearsal

On an isolated Docker host with curl, port 8065 free, postgres:17-alpine and
a locally built app image, run `scripts/rehearse-cutover.sh chanflex:test`
from the repository root. Separate source and candidate databases use the
same image to simulate the old and new processes. The rehearsal rejects an
empty schema and missing destination, resumes the stopped source, restores
a fresh copy and checks the migrated app. For SQLite a competing marker
interrupts transfer after backup. The rehearsal checks that retry preserves
the marker and the recovery checksum before staging a clean copy.
It checks the production Host and
OAuth redirect, then uses a disposable signed session to verify 42.5 kg × 7
and a Finished Session of 50 kg × 8 totaling 400 kg. Actual proxy TLS,
Google authentication and systemd remain host checks.

## After confirmed cutover

Operator confirmation on [#94](https://github.com/chanpa/chan-flex/issues/94)
records that all supported hosts completed Docker cutover and no longer need
the checkout fallback. Use [manual upgrades by digest](rollout.md) for
deployment and `docker compose logs app` for application logs. Keep the
migration and rollback procedures above available for recovery reference;
they do not authorize resuming checkout deployment. Retain encrypted off-host
backups separately.
