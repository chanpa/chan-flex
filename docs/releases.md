# Publish a Chan Flex release

## Establish trust before the first tag

1. Confirm the Docker server runs linux/amd64. The workflow builds a single
   platform. For another CPU, change the build platform and use a matching
   runner for the production smoke test before enabling updates.
2. On GitHub, activate a tag ruleset for `v*` restricting creation to the
   release maintainers through the bypass list. In a separate active ruleset
   restrict updates and deletion for the same tags with no bypass. Set the
   Actions repository variable `RELEASE_ACTORS` to the space-separated GitHub
   logins of those maintainers, matching case. Missing trust settings block
   publication. The protected-ref flag alone cannot check the ruleset contents.
3. Restrict repository write access and workflow changes to trusted people.
   Require review on main and tag only reviewed commits. Use read-only default
   Actions permissions. Allow this repository's publishing job to write the
   GHCR package. Remove other writers and keep home credentials read-only.
   A writer outside this workflow could replace a registry tag. Serialization
   and the existing-version check protect releases within this workflow.
   Never store production runtime credentials in the repository or runner.

## Release and retrieve

From a clean checkout of the reviewed commit, choose an unused stable
`vMAJOR.MINOR.PATCH` with decimal components and no leading zeros.

```sh
git tag -a v1.2.3 -m "Chan Flex v1.2.3"
git push origin refs/tags/v1.2.3
```

Open the tag's CI run. Branch pushes, unrelated tags, prereleases and build
suffixes cannot publish. For a newly created protected stable tag, CI looks for
a successful main push of the exact tagged commit. Its latest run attempt
must have successful `source`, `migrations`, `publication`, `tooling` and `verify`
jobs plus all seven browser groups (journeys, catalog, alternatives, training,
workouts, progress and remaining). A [documentation-only run](testing.md#documentation-only-changes)
cannot qualify because it skips the suites. When CI finds a qualifying
run, the tag's run
summary links to that job. If the result is missing, unfinished, or cannot be
confirmed, CI runs the full suite on the tag. A fresh runner
builds the image and exercises Compose with disposable credentials and data
before pushing it. The job summary pairs the tag and commit with the immutable
image reference. Copy that entire reference for [installation](docker.md).

```sh
image=ghcr.io/chanpa/chan-flex@sha256:DIGEST
docker pull "$image"
docker image inspect --format '{{json .Config.Labels}}' "$image"
```

Compare the OCI version, revision and source to the tag, commit and repository.
If checks fail, inspect CI logs. Retry a transient failure only if the version
has never been published. A failure after push can leave a published image.
Check the registry and logs first. Use a new version for fixes.

## Rehearse without production access

Run `scripts/test-release.sh` from a clean checkout on an isolated Linux Docker
engine with Buildx, Compose 2.30+ and daemon loopback port 5066 free. It starts
a temporary registry, checks event eligibility, rejects a broken image, pushes
a working image, removes its local tag, pulls by digest and checks the commit.
A second publication must fail.

To verify GitHub enforcement, use a separate test repository and GHCR package
with the same rules and no production consumers. Confirm an unauthorized tag
push is denied. Push an unrelated tag and a prerelease and check no versions
appear. Tag a commit with failing tests and no successful main verification.
Confirm the tag runs the full suite, fails `verify`, and skips `publish`.
Tag a passing commit without a successful main run and confirm both suites
run before the image checks. Push a passing commit directly to main, wait
for both suites and `CI / verify` to pass, then tag that commit. Confirm the
tag summary links to the main job, both suites are skipped on the tag,
and the image checks still run. For both successful tags, compare the
pulled digest and labels with the job summary. Rerunning publication must
leave the published digest unchanged.
