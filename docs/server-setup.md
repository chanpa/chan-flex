# Server setup command

Run `make server-setup` from the Chan Flex checkout on the Linux server, as the
same account that runs Docker and owns the Compose installation. The command
offers three choices:

1. **Clean install** creates a new SQLite database. It asks for the verified
   GHCR image digest and Google settings, writes protected runtime files,
   initializes the database and checks health. Use only on an empty install.
2. **Migrate existing SQLite install** asks for the old database path, stops
   the named systemd service (default `chanflex.service`), creates and checks a
   SQLite recovery copy, copies existing account IDs to the protected marker,
   migrates and starts Docker. It does not configure a reverse proxy or restore
   public traffic. Verify training history in the browser first. PostgreSQL
   cutover remains documented in `deployment.md`.
3. **Enable automatic updates** copies the poller scripts beside Compose,
   confirms the app is running, adds one idempotent ten-minute cron entry and
   opts in to updates.

The command runs under Bash when invoked from Make, so it can be started from
Fish with `make server-setup`. The runtime secrets are entered without echo
and written only to `/srv/chanflex/runtime.env`. No GitHub Actions secret is
needed. `RELEASE_ACTORS` remains a repository variable configured on GitHub.

The helper expects Docker Compose, Python 3, sudo access for stopping the old
systemd service and writing the account marker, plus the existing OS cron
service for scheduled updates. It deliberately refuses to initialize when a
database file already exists. Keep the recovery copy and old service available
until the browser checks pass.
