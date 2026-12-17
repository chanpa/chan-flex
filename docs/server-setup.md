# Server setup command

Run `make server-setup` from the Chan Flex checkout on the Linux server, as the
same account that runs Docker and owns the Compose installation. The command
offers three choices:

1. **Clean install** creates a new SQLite database. It asks for the verified
   GHCR image digest and Google settings, writes protected runtime files,
   initializes the database and checks health. Use only on an empty install.
2. **Migrate existing SQLite install** asks for the old database path and
   checks for an existing recovery copy, database, account marker or SQLite
   sidecar files (`-wal`, `-shm`, `-journal`) for either copy before
   stopping the named systemd service (default `chanflex.service`). Once the
   service is inactive, setup verifies a separate recovery copy, stages the
   database and records the verified accounts. It reports each completed step
   and refuses to replace files even if they appear after the initial check.
   Only then does it migrate and start Docker. Keep traffic blocked until
   you verify training history in the browser. See [cutover](deployment.md)
   for operator checks, rollback and PostgreSQL.
3. **Enable automatic updates** copies the poller scripts beside Compose,
   confirms the app is running, adds one idempotent ten-minute cron entry and
   opts in to updates.

The command runs under Bash when invoked from Make, so it can be started from
Fish with `make server-setup`. The runtime secrets are entered without echo
and written only to `/srv/chanflex/runtime.env`. No GitHub Actions secret is
needed. `RELEASE_ACTORS` remains a repository variable configured on GitHub.

The helper expects Docker Compose, Python 3 with SQLite, sudo access for
stopping and checking the old systemd service, plus the existing OS cron
service for scheduled updates. It deliberately refuses to initialize when a
database file already exists. Keep the recovery copy and old service available
until the browser checks pass. After an interrupted transfer, preserve all
files and follow the [rollback instructions](deployment.md#roll-back-a-failed-cutover)
before retrying in a fresh installation directory.
