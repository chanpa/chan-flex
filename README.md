# Chan Flex

Before changing UI, search the [component index](docs/ui.md) and follow the [contributor guide](docs/ui-guide.md).

## Set up the Linux server

From Fish, run `make server-setup` as the account that owns Docker. Choose a
clean install, migrate an existing SQLite install, or enable automatic
updates. The helper uses `sudo` for system operations. It refuses to run as
root so the installation files and cron job remain owned by the Docker user.

For PostgreSQL cutover or recovery after a failed migration, follow
[`docs/deployment.md`](docs/deployment.md). For release access and GitHub
configuration, see [`docs/releases.md`](docs/releases.md).
