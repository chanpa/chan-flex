# Move an existing installation to Docker

Schedule a maintenance window covering the final copy, migration and checks.
Keep unattended updates disabled until acceptance. For a genuinely empty
server use [clean provisioning](docker.md). **Never use init during cutover.**
Stop at any error or mismatch and follow the rollback section below.

## Prepare while the old app serves traffic

1. Follow [Docker prerequisites and configuration](docker.md) through writing
   `runtime.env` only. Pull the verified image by digest before the outage.
   Copy [check_cutover.py](../scripts/check_cutover.py) beside Compose.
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

Set OLD_DB to the verified absolute path. Use the SQLite CLI backup API to
include committed WAL data. A plain copy of the main file can miss writes.
Use `sqlite+aiosqlite:////data/chanflex.db` in runtime.env.

```sh
set -eu
test -s "$OLD_DB"
test ! -e recovery.db
sqlite3 -readonly "$OLD_DB" '.backup recovery.db'
test "$(sqlite3 -readonly recovery.db 'PRAGMA integrity_check')" = ok
docker compose run --rm -T app sh -ec 'test ! -e /data/chanflex.db && cat > /data/chanflex.db' < recovery.db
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
cannot identify the correct training history. The first successful check
records the database's account IDs in `backups/.expected-users`. Preserve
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
Start any later attempt from a fresh final copy.

## Disposable rehearsal

On an isolated Docker host with curl, port 8065 free, postgres:17-alpine and
a locally built app image, run `scripts/rehearse-cutover.sh chanflex:test`
from the repository root. Separate source and candidate databases use the
same image to simulate the old and new processes. The rehearsal rejects an
empty schema and missing destination, resumes the stopped source, restores
a fresh copy and checks the migrated app. It checks the production Host and
OAuth redirect, then uses a disposable signed session to verify 42.5 kg × 7
and a Finished Session of 50 kg × 8 totaling 400 kg. Actual proxy TLS,
Google authentication and systemd remain host checks.

## Checkout retirement status

[#94](https://github.com/chanpa/chan-flex/issues/94) remains open. There is no
recorded operator confirmation covering migration and the end of fallback
requirements for every supported host. The [cutover and release evidence in
PR #71](https://github.com/chanpa/chan-flex/pull/71) is from isolated
rehearsals.

Before retiring the checkout path, record which hosts are supported and, for
each host, the operator's confirmation that the Docker cutover passed the
checks in [Verify and switch](#verify-and-switch), the recovery backup was
tested, and the fallback window has ended. Until then, retain the checkout
procedure below and the [cutover rollback procedure](#roll-back-a-failed-cutover).

## Legacy checkout only

Before switching, `make deploy REF=origin/main` (or an exact commit SHA)
still updates a clean server checkout. Build and commit CSS with `npm ci &&
make css` and wait for CI before using it. The script backs up under
`~/.local/state/chanflex/backups` by default, stops systemd, updates the
checkout and dependencies, migrates, restarts and checks health. Its backup
precedes the write freeze and its code rollback cannot reverse migrations.
Use the final frozen recovery copy described above for cutover. Inspect
`sudo journalctl -u chanflex -n 100 --no-pager` for service failures.
Retain encrypted off-host backups separately.
