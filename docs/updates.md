# Automatic home updates

Use the trusted, single-writer [release channel](releases.md). Only the
verified workflow may push to the package. Registry write access implies
deployment access. The poller uses the repository in the installed .env
digest, accepts stable vMAJOR.MINOR.PATCH tags and checks OCI labels.
It never needs an inbound port, source tree, build or host Python.

## Provision once

Finish [installation](docker.md) or [cutover](deployment.md), including
checking sign-in and saved records. Confirm the installed image has the
version and revision labels and runs by digest. Keep automatic updates off
until then. Copy [updates.sh](../scripts/updates.sh),
[release-version.sh](../scripts/release-version.sh) and
[rollout.sh](../scripts/rollout.sh) beside compose.yaml. Use the same
Docker user, context and Compose project throughout. Install Bash, util-linux
flock, GNU coreutils, curl and jq. Protect the directory with mode 700.

Public packages allow anonymous reads. For a private GHCR package use a
dedicated account with package read permission and a classic token limited
to read:packages. In the installation directory create registry.netrc
(mode 600) with the following single line, substituting the real values.

```text
machine ghcr.io login USERNAME password TOKEN
```

Also run `docker login ghcr.io -u USERNAME` as the scheduler user and
paste the same token at the password prompt. Protect Docker credentials
and rotate both copies together. Never include these files in the image.

## Schedule and control

For a system Docker installation add this line with `crontab -e` for the
installation owner. Adjust the absolute path and minute interval. Use a
persistent cron service enabled at boot. For rootless Docker configure the
same DOCKER_HOST as the operator and enable the Docker user service at boot.

```cron
*/10 * * * * cd /srv/chanflex && umask 077 && /bin/bash updates.sh poll >>updates.log 2>&1
```

Each poll exits paused by default. From that directory run
`bash updates.sh resume` to opt in. Allow up to ten minutes after
publication plus download, backups and startup. Expect a maintenance
window during the final backup, migration and readiness checks. To limit
downtime to a particular hour, replace the hour wildcard in cron.

Use `tail -n 40 updates.log` for discovery, digest changes, registry and
Docker errors. Use `tail -n 20 rollout.log` for rollout identities, stages
and recovery points. Rotate both logs and retain the persistent hidden
files. The next scheduled poll catches up after network loss. An overlapping
poll exits while its predecessor holds the lock.

Run `bash updates.sh pause` before manual work. It waits for the active
poll to finish and stays paused across reboots. Follow the
[recovery guide](rollout.md) for rollback, holds and restore. Repair the
cause and verify the site before resuming. Never remove state to bypass a
digest mismatch. Investigate package access and publish a fresh version.

After resuming, use `bash updates.sh retry` for the highest release if
its rollout failed. A normal poll suppresses that identity until a deliberate
retry or a higher release. A recovery hold blocks both commands. Discovery
and download errors before rollout are checked again on schedule. The first
observed candidate digest is pinned even across a failed download.

## Rehearsal

On a disposable Linux engine with ports 8069 and 5069 free run
`bash scripts/test-updates.sh chanflex:test` from the checkout using the
local production image. This exercises an isolated registry, reversed
publication, saved sessions across an offline app restart, registry loss
after download, catch-up, manual rollout and rollback between polls, changed
tags, failed rollout suppression and retry.

Before enabling production, also rehearse on an isolated GHCR package.
Compare its private tag list with the selected release across more than
100 tags. Confirm that credentials with package read permission alone work.
Pause, publish a newer version and reboot the machine. Check that the old
digest still serves the same saved records after two cron intervals. Resume
and confirm that the next poll installs the new digest exactly once.

## Rehearse a tag push (OPS-07)

On a disposable Linux amd64 Docker host with loopback ports 8001 and 5070
free, use a checkout with both HEAD and HEAD^ supporting image publication.
Install the polling tools above, Git, Make, Node per .nvmrc, uv, Docker
Buildx and Compose. From the repository root run

```sh
uv run --locked playwright install --with-deps chromium
scripts/test-journey.sh
```

The script publishes HEAD^ as v1.0.0 to a temporary loopback registry and
seeds SQLite. It starts a two-second poller before pushing an ordinary
branch, an unrelated tag and finally HEAD as v1.0.1 to a local bare remote.
The receive hook runs source checks and the release build and publication
scripts. Allow five minutes per push and three more minutes for rollout.
Save the success line with the tag, revision, digest and backup path.
The script checks the running image against the published digest and runs
the same Chromium checks on both sides of the upgrade.

The browser resolves the production hostname to loopback and uses a signed
test session. The Google redirect is checked separately without following
it. This leaves real Google consent, TLS, the reverse proxy, GitHub tag
protection, hosted Actions and GHCR access for operator verification.

Exit cleanup removes the temporary checkout, registry, Compose project,
test images, database and backups. If forcibly interrupted, stop the test
processes and discard the disposable host. Docker build cache and downloaded
base images can remain on a reused test host.
