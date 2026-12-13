# Upgrade an installed release

Start with a healthy [Docker installation](docker.md) and a single writer
(the app service). Finish and verify any cutover first. Keep automatic
updates disabled while working manually. Use the same Docker context,
Compose project and private installation directory throughout. Keep only the
installed CHANFLEX_IMAGE digest line in .env. Keep credentials and the explicit
DATABASE_URL in runtime.env. Do not edit either file or change mounts during
the upgrade. Allow space for two database copies and both images.

Copy [rollout.sh](../scripts/rollout.sh) and
[release-version.sh](../scripts/release-version.sh) to that directory.
Use Bash, Linux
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
tag. It records both versions in the same permanent `.release-images`
directory as the poller. Reusing a version with another digest is rejected
even after rollback. It pulls the candidate if the digest is absent locally,
checks its version and revision labels and takes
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
backup into separate SQLite and PostgreSQL databases. Repeat with
`bash scripts/test-deploy.sh chanflex:test recovery` to check failed
startup and migration rollback, a partial SQLite migration with a stale
revision, blocked retry and deliberate restore into a separate file.

## Recovery

Pause automatic polling and wait for any active deployment to finish before
manual work. Keep the installation directory including hidden files on
persistent storage. Each attempt writes its identity to
`.failed-releases/TAG` before preparation and clears it on success. A repeat
is suppressed across restarts. After fixing the cause, append `--retry` to
the original rollout command with the identical tag, commit and image. Only
retry a release newer than the installed version. A verified newer release
can supersede a failed one when no recovery hold exists.

A hold in `.recovery-required` blocks even deliberate retries. Check
`rollout.log`, the scheduler journal, `docker compose ps -a` and app logs.
The last migration entry identifies the final backup and previous image.
If interrupted, check for unfinished one-shot containers before touching
the database. Keep traffic closed and stop the app. Preserve the current
database separately, including SQLite journal and WAL files. A separate
PostgreSQL dump or storage snapshot may be needed. Prefer repairing forward
on a copy with a compatible release.

For deliberate restore, keep the original and restore to a fresh destination.
For SQLite copy the verified final backup to an unused filename under data
owned by the app user. For PostgreSQL use
`pg_restore -e -d NEW_EMPTY_DATABASE backups/NAME.dump` with the correct
server and account. Check the restored copy offline with the previous image.
Compare records with the preserved database and reconcile every post-backup
write before switching. If there are unresolved differences, remain paused.

Point runtime.env at the reconciled copy and set the single CHANFLEX_IMAGE
line in .env to the verified compatible digest (normally the previous one
for a restored backup). Unset shell overrides. Run the following in order,
stopping on any error.

```bash
docker compose run --rm app python -m app.runtime check
docker compose up -d --wait --wait-timeout 60
docker compose exec app python -m app.runtime health
docker inspect -f '{{.Image}}' "$(docker compose ps -q app)"
docker image inspect -f '{{.Id}}' "$(cut -d= -f2 .env)"
```

Confirm both IDs match. Verify sign-in, the Active Session and Finished
Session totals before reopening traffic. Only then remove
`.recovery-required` and resume polling. Keep the failed tag record until
a successful retry.

Automatic rollback requires both images to target the original schema.
If the candidate could have applied migrations, even an unchanged revision
can hide partial DDL. Treat that situation as manual recovery. A recovered
rollout still exits unsuccessfully and leaves the failed tag suppressed.
The previous digest must pass a schema check before restarting, then pass
the normal running image and HTTP health checks. No script restores live
data.

After verifying installation and recovery, [opt in to automatic updates](updates.md).
