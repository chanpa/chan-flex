# Upgrade an installed release

Start with a healthy [Docker installation](docker.md) and a single writer
(the app service). Finish and verify any cutover first. Keep automatic
updates disabled while working manually. Use the same Docker context,
Compose project and private installation directory throughout. Keep only the
installed CHANFLEX_IMAGE digest line in .env. Keep credentials and the explicit
DATABASE_URL in runtime.env. Do not edit either file or change mounts during
the upgrade. Allow space for two database copies and both images.

Copy [rollout.sh](../scripts/rollout.sh) to that directory. Use Bash, Linux
flock and the verified release's actual tag, full commit SHA and package digest.
A pull needs read access to the package. Run from the installation directory.

```bash
bash rollout.sh v1.2.3 COMMIT40 ghcr.io/chanpa/chan-flex@sha256:DIGEST64
tail -n 8 rollout.log
docker compose ps
docker compose logs --tail 100 app
```

The command rejects concurrent runs. It checks the current service, compares
database locations and retains the old image locally under a digest-derived
tag. It pulls the candidate, checks its version and revision labels and takes
a preliminary backup while the site remains open. A failure here leaves the
current app running.

Schedule downtime for the final backup, migration and startup checks. The
script stops the writer before the final backup. SQLite uses online backup
and an integrity check. PostgreSQL uses a custom dump and reads the whole
archive through pg_restore. A failed final backup triggers a restart and
health check of the old service. A successful one is followed by a single
migration and Compose startup. The script compares the running image ID to
the pulled digest and checks the Alembic revision and /healthz with Host
flex.chanpalizer.com before replacing .env.

Read rollout.log for UTC stage, outcome, image, commit, tag, previous digest
and backup path. The path /backups/NAME corresponds to ./backups/NAME on the
host. Use the recovery point logged at the migration stage. An earlier backup
can miss late writes. Protect backups and prune old copies only after
verifying recovery. On interruption or failure after migration begins, check
the running service and schema before restarting anything. Keep the prior
image and any newer data. Never copy a backup over the live database.

## Disposable rehearsal

On an isolated Docker host with ports 8001 and 5067 free, build the local
app image as in [the installation guide](docker.md), then run
`bash scripts/test-deploy.sh chanflex:test` from the checkout. This creates
two labeled versions and a fault fixture in a temporary loopback registry.
It tests failed pulls, database drift and backup failures, then checks the
installed digest and saved record both live and after restoring the final
backup into separate SQLite and PostgreSQL databases. These fixtures share
the same migration head. Rehearse schema changes separately.
