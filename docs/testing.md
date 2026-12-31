# Testing

Run the unit and ASGI integration tests with:

```sh
uv run pytest
```

Run `sh scripts/install-git-hooks.sh` once per clone. Git resolves
`.githooks` in each worktree. Make selects the Node major in `.nvmrc` from
PATH or installed nvm versions. For interactive shell activation, review
`.envrc` and run `direnv allow` if you use direnv.

## Documentation-only changes

Commits, branch pushes and batch verification skip tests when every changed
path is one of the following.

- `README.md`, `GLOSSARY.md` or `AGENTS.md` at the repository root
- A file ending in `.md` under `docs/` or `.agents/skills/`, except `docs/ui.md`

For `docs/product-spec.md` or `docs/coverage/` edits, the lightweight
story consistency check still runs. Stage each story with its evidence.
The commit hook checks a snapshot of the index, so an untracked file
cannot satisfy a new story. The branch check considers the entire diff,
including deleted paths and the original names of renamed files. A final
docs commit on a branch with code changes still leaves the branch subject
to normal checks.

On pull requests and pushes to main, the `reuse` job classifies the diff.
For documentation alone, `verify` requires the classification to succeed
and the source, migration, publication, tooling, browser, image and PostgreSQL jobs to be skipped. Empty or
unavailable diffs select normal checks. Release tags always use the
[release verification rules](releases.md#release-and-retrieve).

## Code and mixed changes

Pre-commit runs `make check-commit` for coverage consistency, Ruff, a health
check, staged Python tests and focused suites selected by changed app paths.
The [UI check](ui-guide.md#check-ownership) runs on the staged snapshot,
including for an index-only change. Focused pushes, batch verification and
the CI source job use the reviewed or event base. Frontend changes also run
CSS and template checks.

Staging `scripts/batch*.py`, `scripts/verification.py`, `scripts/verify-local.sh`,
`scripts/check-focused.sh`, `scripts/focused_browser.py`, `scripts/change_scope.py` or
either GitHub substitute (`tests/batch_gh.sh` and `tests/batch_gh.py`) selects both
`tests/test_workflow.py` and `tests/test_obsolete_verification.py`. When available,
`jq` handles static API responses. Python handles the rest, including filtered
queries, edits and writes, and runs all requests on machines without `jq`.
Additions, edits, deletions and
either side of a rename count. Each selected file runs once in the hook’s
health and staged test invocation. Staged deletions are omitted from that
invocation. A failed suite blocks the commit. Unstaged edits alone do not
expand selection. Checks read the working
tree except for staged UI and story checks, test selection and the generated stylesheet.

From a clean checkout, run `make test` to reproduce the shared checks.
It installs locked dependencies, checks generated CSS, Jinja formatting,
story coverage and Ruff, imports the app in a fresh production-only Python
environment and runs the Python tests. Node and Python versions are
selected from `.nvmrc` and `.python-version`. The shared checks use the exact uv
version in `.tool-versions`. If your PATH doesn't provide that version,
Make installs it under `.uv-bin/` for the checkout. For direct `uv` commands,
use the version in `.tool-versions` on your shell's PATH.

Before scheduling full suites, check `git config --get core.hooksPath` and
the enabled hooks. Run focused checks while editing. Count successful hook
runs for the same changes and run any missing suites explicitly. For CI
failures, filter `gh run view RUN_ID --log-failed` to the failed assertion
and nearby browser snapshot before expanding the log.

Use `make check-html` to check templates. Run
`npx prettier --write "app/frontend/templates/**/*.html"` to format them.

The CSS check compares a temporary Tailwind build with the staged stylesheet.
If they differ, run `make css` and stage the resulting CSS with the template changes.

Push branches from a clean checkout of the commit being pushed. Fetch
`origin/main` before starting work. Pre-push uses the merge base with
`origin/main`. Batch verification supplies the reviewed base directly.
To reproduce either run, use `make verify-focused BASE="$(git merge-base HEAD origin/main)"`.

This checks coverage consistency, Ruff, formatting and health. The committed
diff selects migration tests for Alembic, database and versioned catalog
inputs under `app/`, plus privacy and ownership tests for application, migration and seed changes. Selection
includes deletions and both sides of renames. Run the specific tests for
your behavior as you work, including any affected browser journey. For data
and access changes, also run the relevant migration and privacy cases if the
path or test name falls outside the selectors in `scripts/check-focused.sh`.
Use the commit hook results for checks already run on the same code.

For Chromium, [the selector](../scripts/focused_browser.py) prints each
journey and every path that triggered it across the committed diff.
It installs browser dependencies only when needed and runs each selected
test once with all its parameters. A failure blocks verification and push.

| Changed area | Selected journeys |
| --- | --- |
| Active Session template or script, sessions route, session writes | Separate-side Plank correction at 390 and 1280 pixels, mobile Hold and Cardio timers, resistance review |
| Cardio timer script, service or session partial | Mobile Hold and Cardio timers |
| Session detail template or workout history service | All three Active Session checks plus personal records across Exercise, overview and finished session |
| Progress templates or strength progress service | Personal records |
| Progress Exercise partial, Progress service or route | Personal records and Cardio chart selection and drilldown |
| Cardio Exercise progress service | Cardio chart selection and drilldown |

Use `make verify-local` for full verification from a clean checkout.
It runs `make test-full`, which performs the shared checks and runs all
Python and Chromium cases in one pytest worker pool. Run `make test-full`
directly to test work in progress without reading or writing a verification result.
Successful verification results are shared across worktrees under the
common Git directory in `verified/`, keyed by mode, focused base, Git tree
(including lockfiles), OS, kernel, architecture and Python, uv, Node and
npm versions. Focused results also require the same head SHA, even if a
replacement commit has the same tree. A push can reuse batch verification
on that base and head. Full verification needs its own result.
Use `FORCE_VERIFY=1` with either command after changing local
system dependencies.

The combined run uses pytest-xdist with one worker per available CPU
and one extra per two CPUs, capped at 12. The separate suites use up to
eight workers. Set `PYTEST_WORKERS=0` for serial debugging or a smaller
positive count to limit memory use, for example `make test-full PYTEST_WORKERS=4`. Commit checks use workers when the workflow
suite is selected. Health checks alone stay serial.

Hosted PR and main runs with code changes run these groups concurrently.
Each pytest group reports its 25 slowest phases.

| Target | Tests |
| --- | --- |
| `make test-publication` | Tooling tests using the publication or overlapping worker fixtures |
| `make test-tooling` | All other workflow, batch and Git hook tests in `tooling_files` |
| `make test-migrations` | Runtime, migration and seed files in `migration_files` |
| `make test-source` | All other Python files and the shared checks |
| `make test-browser-journeys` | Application journeys and Exercise ordering in an Active Session |
| `make test-browser-catalog` | Catalog publication, discovery and equipment setups |
| `make test-browser-navigation` | Library and Discover navigation at both widths for new and existing accounts, published cards and Program Runs |
| `make test-browser-alternatives` | Exercise alternatives |
| `make test-browser-training` | Dashboard, timers, Cardio sessions, focused training and weekly goals |
| `make test-browser-workouts` | Workout start, creation and publication, collected in that order |
| `make test-browser-progress` | Progress charts, Hold results and diagnostic rehearsals |
| `make test-browser-remaining` | All other browser files, including UI screenshots |

Run `make browser-deps` before an individual browser group. New files
automatically run in source or remaining. The [Makefile](../Makefile)
derives Remaining by excluding the files assigned to the other seven groups.
See the [Chromium timing comparison](coverage/OPS-08.md#chromium-timing-comparison)
for the group counts, timings and how to repeat the measurement.
The local `make test` and `make test-e2e` targets include every group
in their respective suites.
Each Chromium worker reuses a browser process and closes all contexts after
each test. Use `pytestmark = pytest.mark.asyncio(loop_scope="session")`
in async browser modules and request the `browser` fixture. The `browser_app`
fixture gives each case its own training data. It uses the
upgraded installation by default. Request `fresh` through indirect
parametrization for a new installation. Name scenarios with `pytest.param`
and keep fixtures that write extra history at function scope.

Workers build each SQLite template once per run and share only the closed
original. Each browser module stops its server before later tests can
freeze the worker’s clock. Within a module the worker restores the selected template with SQLite backup
when the server is idle. If a connection or request is still open, it
stops that server and starts another with a new database file.
Training dates use the start of each case unless the module supplies a
fixed `browser_now`, as the visual checks do.
Reset and runtime installation fixtures give each SQLite test a fresh
copy, including the installation’s account marker. PostgreSQL runs the
real initialization in each isolated schema.

Use `signed_in_page` for the seeded Playwright account. For the Local
Developer account, call `sign_in_locally(page, base_url)` to run the local
login and callback in the page’s request context. Keep the sign-in link in
journeys that exercise it. Use `start_workout` for Session starts so the
page has loaded the submission handlers before the next interaction.

The Python app fixture reuses local routes with new request dependencies,
sessions and state per case. Call `create_app` directly for startup and
configuration checks.

For synchronous SQLite tests that inspect the result of a migration, use
`tests.sqlite_migrations.upgrade(database, revision)` or `downgrade` with
a disposable file under `tmp_path`. The Alembic environment starts its own
event loop. Synchronous migrations run on the worker’s main thread with
a 60-second alarm, or 30 seconds for each browser template upgrade.
An active alarm from the test runner takes precedence. Keep subprocesses
for async tests and checks of CLI output,
failure status, offline SQL or production startup.

The combined `verify` check requires all groups plus the image smoke test
and PostgreSQL. A protected release tag can reuse successful Python and
browser jobs from a verified main push of the exact tagged commit. Image
and PostgreSQL checks still run for tags.

The default suite uses SQLite. For the same race and request transaction
cases on PostgreSQL, point `CHANFLEX_TEST_POSTGRES_URL` at a disposable
`postgresql+psycopg://` database with permission to create schemas and run
`make test-postgres`. Workers start the long migrations first, then take
the shorter transaction cases. Each case creates and drops its own schema. CI uses
a separate PostgreSQL 17 service. Never use a production database.

Set `CHANFLEX_BROWSER_DIAGNOSTICS=1` for Playwright traces, screenshots
and console, page and network errors under pytest's temporary directory.
CI retains failed journeys in `browser-diagnostics-<group>` for three days alongside
visual comparisons. Match `test.txt` to the failure and open its zip locally
with `uv run playwright show-trace PATH.zip`. Traces may contain test cookies.

For an Exercise Progress mismatch, compare the selected, last requested
and visible metrics in `<context>-<page>-chart.json`. Check the viewport,
whether HTMX processed the filter form and the last 24 observed events
for changes, requests, swaps and settling. Missing observations and
metrics outside Duration, Distance, Average pace and Average speed show
as unavailable. The JSON omits URLs, credentials and training data.
Passing cases discard diagnostics. A missing event alone cannot establish
why the chart failed.

For a CI run, use `sh scripts/watch-ci.sh RUN_ID`. It prints a compact
status and selected failure lines. Coordinators use `sh scripts/watch-ci.sh RUN_ID --quiet`
to print only the outcome. A failed job exits early even when other jobs
are still running. A lookup error also exits unsuccessfully. Confirm live
status before classifying a failure. The Progress visual checks compare the
tab strip with Overview in the same browser, then check rendered chart
geometry and colors. Pytest keeps the tab images in its temporary directory.

## Focused checks

Choose a column to run just the browser journeys or the Python unit and ASGI
tests for one area. The selections cover common changes within each area.

| Area | Browser | Python |
| --- | --- | --- |
| Program cards, following and Runs | `make test-ui-programs` | `make test-python-programs` |
| Session logging, retries and exercise order | `make test-ui-sessions` | `make test-python-sessions` |
| Progress charts, metrics and records | `make test-ui-progress` | `make test-python-progress` |
| Program and chart screenshot comparisons | `make test-ui-screenshots` | — |

Combine targets with `make test-python-sessions test-ui-sessions`. To narrow
a run further, use pytest's built-in options, for example
`PYTEST_ADDOPTS="-k dark" make test-ui-screenshots`.

## UI regression checks

Run `make test-ui` for the Program, Session and Progress browser checks.
The full `make test-e2e` suite includes them. Both targets install Chromium
and fetch the pinned Barlow font through npm when missing. The screenshot
fixture selects DejaVu Sans Mono in Chromium for system monospace labels,
matching the hosted Linux runner. Check that the font is installed when
regenerating reference images.

Progress and Active Session load their libraries from
`app/frontend/static/vendor`. The two JavaScript files are unmodified
`dist/htmx.min.js` from `htmx.org@2.0.4` and `Sortable.min.js` from
`sortablejs@1.15.2`, with each npm package's LICENSE alongside it. When
updating either dependency, use a versioned filename and update the
template and Docker smoke check. `test_training_controls_load_without_external_scripts`
blocks requests outside the application and checks navigation icons, HTMX and
the drag controls.

`e2e/test_ui_regressions.py` compares the Program grid and a crowded record
chart against `e2e/screenshots/` at 390 and 1280 pixels in light and dark
themes. The same target checks the Dashboard with a resumable Workout,
the Progress overview, an expanded Program preview with muscle names, a
Workout draft and the first logging card. The fixture fixes the date at
11 March 2026 and starts the browser clock at noon UTC. Each viewport
also logs all sets, reviews the results, opens the Finish dialog and
checks the finished report at 12:35:17 UTC. The chart
uses a fixed date range spanning six consecutive workouts at the right edge.
The phone test taps Complete and checks that the next
action is visible and unobstructed before any further interaction.

When the browser suite fails in CI, download the `ui-screenshots` artifact
from the workflow run. It retains captured PNGs and available pixel diffs
for three days. If the suite fails before capturing images, no artifact is
created.

Locally, inspect the actual PNG in pytest's temporary directory alongside
the baseline. Equal-sized mismatches also produce a diff image. A comparison
fails if the dimensions change or more than 0.1% of pixels differ by 32 or
more in any RGB channel. For intentional changes, regenerate on Linux with
`UPDATE_UI_SCREENSHOTS=1 make test-ui-screenshots`, inspect every changed image, then
run `make test-ui-screenshots` again with updates disabled. Stage only reviewed PNGs.

Start the app for local development and manual testing with:

```sh
make dev
```

This installs dependencies, applies local database migrations, seeds the
exercise library and sample Programs, builds the stylesheet, and starts the app at
<http://127.0.0.1:8001>. It uses `chanflex.db` in the project directory unless
`DATABASE_URL` is set. Local sign-in uses a fixed `Local Developer` account and
does not need Google credentials. The account’s Programs include Mentzer-Inspired
Low Volume, Full Body A/B, Upper / Lower, and Push / Pull / Legs.

To test Google sign-in locally, set
`AUTH_PROVIDER=google` and provide `GOOGLE_CLIENT_ID` and
`GOOGLE_CLIENT_SECRET`, then run `make dev`. Production defaults to Google
sign-in and rejects the local provider.

## Seed the local Exercise catalog

Apply migrations with `make upgrade`, then run `make seed` for the core
selection or `make seed-ppl` for the Push / Pull / Legs selection. You can
also run the tracked command directly with
`uv run python -m seed_catalog core` or `uv run python -m seed_catalog ppl`.
Exercise definitions for all selections are maintained in
[`app/exercise_catalog.py`](../app/exercise_catalog.py). Follow uses the same
defaults when an Official Program needs a missing Exercise.

Each run reports how many Exercises it added and how many already existed.
An existing Official key keeps its ID. The default selection applies corrections
to existing Official Exercises using the same
installer as production initialization and migration. Partial selections only
add missing entries. Both `make dev` and `make reset`
run `uv run python -m seed_catalog default` after migrations. On a fresh
database this loads 107 Exercises using the core definitions first, followed by
PPL entries with new names, 43 additional strength Exercises, 21 isometric holds and 11 cardio
Exercises. The catalog includes a
video link when a matching creator video has been verified; see
`docs/exercise-video-audit.md` for the per-exercise results.

To recreate the disposable local `chanflex.db`, unset `DATABASE_URL` and run
`make reset`. This deletes the local database before migrating and seeding it.
With the default exercise catalog already loaded, `uv run python -m seed_programs`
adds missing sample Programs to the Local Developer account. Rerunning the command
preserves edits, archived plans, and Workout Sessions.

### Author an Official Exercise

Add one dictionary to `EXPANDED_EXERCISES` or `CARDIO_EXERCISES` in
[`app/exercise_catalog.py`](../app/exercise_catalog.py). For a focused hold add one
`Hold` to [`HOLDS`](../app/isometric_exercises.py). Its first argument is the permanent
key and its second is the display name. Copy a nearby example and supply a
unique key and name, description, instructions, verified video URL or empty
string, equipment category and all required item codes from
[`ITEMS`](../app/services/equipment.py). Use `[]` for confirmed no equipment.
Strength needs a category and unique muscle assignments including a primary.
Reps are the default. Use `strength_unit="seconds"` for a hold. Cardio needs
an activity and empty muscles. Its activity determines supported measurements.
The legacy core and PPL selections share definitions with a few inline
`ppl` overrides. Leave versioned equipment and hold migration inputs unchanged.

Set `description` or `instructions` explicitly to `None` to remove that guidance.
Missing fields and blank text fail validation. Use `""` to clear a video.
Full seeds and migrations replace the guidance and equipment for that key.
Partial selections only add missing Exercises.

Keep the key through a rename. Original keys use the original names, including
Plank and Side Plank whose IDs reserve the timed versions. A new movement,
activity or measurement needs a new key. Check any Program or Workout using
the previous name. To retire a key, remove its definition and put its exact
key and previous measurement signature in `RETIRED`, for example
`{"Old Press": "reps"}`. Keep that entry until restoring the same movement.
Before removal, print the signatures with

```sh
uv run python -c 'from app.exercise_catalog import DEFINITIONS; from app.official_exercise import inventory; print(inventory(DEFINITIONS))'
```

CI compares with the target branch, including keys added after the initial
catalog. The original 107 keys in `tests/fixtures/exercise_keys_v1.json` are
a frozen baseline for releases before explicit keys. Run
`EXERCISE_BASE=origin/main uv run pytest tests/test_official_catalog.py tests/test_exercise_seeding.py`
locally. Seed a fresh migrated local database with
`uv run python -m seed_catalog default`, then search Discover by name,
filter by equipment and check the detail page. A full seed or production migration archives explicitly retired keys and restores
returning keys on the same IDs. Partial seeds leave existing rows alone.
Replace retired choices in current Official Programs and Workout listings,
including alternatives, in the same release. Preserve earlier revisions.
An unexplained missing installed key or a broken current Official choice
aborts synchronization. Community references remain available for review
and block new distribution until repaired or restored.

Run the Playwright browser tests with:

```sh
make test-e2e
```

The `tests` package keeps same-named modules distinct, so you can also
pass focused Python and Chromium paths to one pytest invocation after
`make browser-deps`.

The first browser run installs Playwright's Chromium headless shell.
CI runs `make browser-deps` for alternatives, progress and remaining to
install Tailwind for stylesheet probes and local fonts for screenshots.
Other groups run `make install-chromium`. Each runner checks that
Chromium launches and installs system dependencies if that check fails.
Each worker serves its temporary SQLite database in a local Uvicorn
thread. Tests leave `chanflex.db` alone and use local sign-in.

For visual changes, open the rendered page at mobile and desktop widths before
reporting the change. Compare it with the original and a sibling page that uses
the same component. Check computed styles for changed fills or opacity and
measure the gap when matching another page's spacing.

## Regression test patterns

- **Browser setup and navigation.** Reuse the browser fixture and create
  a fresh context or page for each case. The fixture closes it and saves
  failure diagnostics. Seed repeated prerequisites when another journey
  exercises the editor. After navigation, wait for a visible destination
  before reading an immediate count or checking that something is absent.
  Use [signed_in_page](../e2e/browser_helpers.py) for the default account.
  Pass the start button to `start_workout` before interacting with an Active
  Session. Its forms can be visible before the submit handlers have loaded.
  See [Workout publication](../e2e/test_workout_publication.py).

- **Custom HTTP handlers.** Exercise the factory-built app over HTTP. Check
  the status, rendered response, and relevant framework headers, such as
  `Allow` on a 405. If the handler resolves identity, exercise supported
  database dependency overrides and verify the original error still renders
  when lookup fails. See [HTTP error tests](../tests/test_http_errors.py).
- **Controls that move after an action.** Use Playwright to verify the new
  order and where keyboard focus lands. Also cover the case where the person
  moves focus elsewhere while the action is pending. See
  [Active Session browser tests](../e2e/test_application_journeys.py) and [training options, review and keyboard checks](../e2e/test_active_session_js.py).

## Pull request checks

The `CI` workflow runs for pull requests and pushes to `main`. Its status check
is **CI / verify**. To prevent merging a pull request before the checks pass,
enable a branch rule for `main` in the GitHub repository settings:

1. Open **Settings → Rules → Rulesets** (or **Branches → Branch protection
   rules** in the classic settings).
2. Create a ruleset or branch protection rule targeting `main`.
3. Require a pull request before merging and require the **CI / verify** status
   check to pass.
4. Save the rule.

GitHub enforces required checks at merge time. The workflow alone cannot enforce
that rule; repository settings must be updated by someone with the needed
repository permissions.

See the [story coverage audit](story-coverage.md) for existing browser assertions and remaining gaps by product story.

## Docker release rehearsals

Run these scenarios from the repository root on Linux with Docker Buildx,
Compose 2.24.4 or newer, and the command-line tools used by the
[installation](docker.md) and [update](updates.md) scripts. Use a disposable
local daemon with the Docker label `chan-flex-rehearsal=true`, and export
`DOCKER_HOST` with its Unix socket URL. A disposable VM or a dedicated
rootless daemon can provide that isolation. The tests allocate their own
loopback ports and use separate registries, Compose projects and storage.

Run one scenario by its pytest node ID. Add `-x` to stop at the first failure.

```sh
uv run --locked pytest --docker-rehearsal 'rehearsals/test_rollout.py::test_upgrade_and_restore[sqlite]'
uv run --locked pytest --docker-rehearsal 'rehearsals/test_rollout.py::test_upgrade_and_restore[postgres]'
uv run --locked pytest --docker-rehearsal rehearsals/test_rollout.py
uv run --locked pytest --docker-rehearsal rehearsals/test_updates.py
uv run --locked pytest --docker-rehearsal rehearsals/test_cleanup.py
```

Pytest reports failed commands with their output and retains rollout logs
in the scenario's temporary directory. The fixtures remove owned containers,
networks, database files and image references after a failure or interruption.
The daemon may keep build cache and shared base images. See
[tag-push rehearsal](updates.md#rehearse-a-tag-push-ops-07) for the Chromium
scenario and hosted checks.

## Batch tooling

Run `uv run pytest tests/test_workflow.py tests/test_batch_order.py tests/test_batch_audit.py` to rehearse the
[batch commands](../.agents/skills/implement-batch/SKILL.md) with temporary
Git remotes, linked worktrees and a simulated GitHub CLI. No credentials
are needed for these tests. For real batches use a full clone of
chanpa/chan-flex with origin configured, authenticated gh and the normal
local verification prerequisites. Only the coordinator should run the GitHub write commands below with
current permission. Keep the report outside the worktree.

Run `python3 scripts/batch.py PARENT status` for the worker, verifying
PR, next queued ticket and next action. Use `show` for full checkpoint
history and `gh run view RUN --log-failed` for job diagnostics. After
prepare, use `python3 scripts/batch.py PARENT handoff ISSUE --shared "hold docs"`
with your shared file constraints. Check the last recorded note and story
IDs from the issue body. Handoff expands and deduplicates inclusive ranges
like `SESSION-01–05` and `SESSION-01-SESSION-05` against the product spec
beside the CLI. Keep the same prefix and padding. Mark additions in the
issue, for example `new PLAN-13`, and add coverage with each new story.
Resolve unknown IDs or invalid ranges before delegation. Supply the entire
corrected scope with `--stories EX-02-03 OPS-08` to replace inferred IDs.
Both views use read-only observations. They neither refresh tracking
refs nor record decisions. Resolve missing or stale observations with
prepare or reconcile and check manual blockers before resuming.

For a shared Implementation order like #291 and #280, initialize both
checkpoints with each parent's full ordered list of native children.
Inspection compares both live tables, children and checkpoints with merge
history on origin/main. It reports the source, phase, owning parent and
next ticket. After #296, for example, `python3 scripts/batch.py 291 status --order 281 282`
checks the first two pending tickets against current instructions.
Use `--order` on status or handoff for a pending prefix or the full
remaining sequence. Without it, compare current instructions yourself.
Reconcile conflicts before continuing. This shared plan is serial.
Without a phase table, inspection follows the explicit checkpoint order.

Add `--compact` to a mutation, for example
`python3 scripts/batch.py PARENT verify ISSUE --compact`, for a short
result and a suggested next step from the checkpoint. Use `status` for
live blockers. Scripts can omit the flag for the original JSON, and
`show` always returns the full checkpoint. Errors keep their exit status.
Compact verification keeps the bounded log on disk and prints its path
on failure. Filter large checkpoints locally before sending any excerpts.

Compact mode saves long Git and GitHub command errors in owner-only
`batches/command-*.log` files under the common Git directory and prints
the path with the error excerpt. Keep these diagnostics local.

### Worker reports and phase handoffs

After recording the exact review revision, run the following from any
linked checkout. The commands read recorded state and never approve work.

```sh
python3 scripts/batch.py PARENT reports ISSUE
python3 scripts/batch.py PARENT summary ISSUE
```

The first command creates and prints a private directory under the common
Git directory at `batches/reports/PARENT/ISSUE/BASE/HEAD`. Use `umask 077`.
Write the [publication evidence](#publication-evidence) to `evidence.json`.
Save independent reports as `standards.md` and `spec.md`. Start each with
`pass` or `blocked` on line one and the full base and head commit IDs on
line two separated by a single space. Put the detailed findings, regression
evidence and optional suggestions below. Keep credentials and raw logs out.
The second command checks the report revisions and evidence format. Send its
two lines and at most one short blocker or follow-up to the coordinator.
Inspect findings by path as needed. The coordinator must still check live
state, judge the evidence, record both decisions and run verification.

On a failed watch, pause overlap. While the ticket is still verifying,
`python3 scripts/batch.py PARENT diagnose ISSUE` prints a prompt for a fresh
read-only CI worker. Confirm the run belongs to the reviewed PR head.
Write redacted findings and reproduction steps to `ci-RUN.md` in the same
directory. Report the job, cause or uncertainty and path in three lines.
Only the coordinator changes the ticket stage or delegates repairs.

At a phase boundary, use
`python3 scripts/batch.py PARENT phase LAST --next-parent NEXT_PARENT --next-issue NEXT --note "Remaining order and constraints"`.
Omit `--next-parent` for the same parent. The command checks the completed
prefix and first unfinished ticket of the target checkpoint, then prints
the path of a private handoff file. Each handoff retains the merge SHA,
checkpoint paths, next ticket and up to 500 characters of recovery notes.
Keep the agreed roadmap order across parents. The file captures observations
only. A fresh coordinator rechecks live status, permissions, stop points
and worktrees before continuing. These files survive ticket cleanup.

The simulated GitHub trace for #262 counts one read per returned page
(including one for an empty list) or individual CLI lookup. The fixture
has two child pages, one open PR, successful CI and no dependencies.
Adding ten unrelated closed PR pages gives these counts.

| Command | Before, 1 page | Before, 11 pages | After, 1 page | After, 11 pages |
| --- | ---: | ---: | ---: | ---: |
| status | 9 | 19 | 9 | 9 |
| handoff with inferred stories | 10 | 20 | 9 | 9 |
| publish unchanged known PR | 6 | 46 | 6 | 6 |

Inspection shares the issue response within the command. For open issues
without closed dependencies it reads all issue timeline pages and checks
each distinct merged PR referenced from this repository for an exact closing
line, main base and merge ancestry. The fixture has one timeline page and
no such merges. Repeat publication
checks open PRs and closed PRs for the branch and confirms the result
again after reading the checklist. Audit, closed dependencies, closed
issues and discovery without a recorded PR can still require full history.
These are simulated reads, not network timings or actual HTTP totals.

### Malformed checklists

To reproduce a failure such as `case='unicode-heading'`, rerun the group
shown in the failure with
`uv run --locked pytest -v 'tests/test_workflow.py::test_invalid_criteria[opening]'`.
The other groups are `fences`, `sections` and `items`. Omit `[opening]` to run
all 16 inputs. Pytest selects groups of four. Individual subtests have
names in failure output but no selectable node IDs.

### Publication evidence

After both reviews and verification, run
`python3 scripts/batch.py PARENT publish ISSUE --evidence FILE`.
Supply JSON with full reviewed SHAs, a summary, story IDs with validation
results and every acceptance item in order, copying its exact text after
the checkbox. Use a specific assertion or observed manual result.
The coordinator judges the evidence. Use `null` for a gap.

```json
{
  "base": "FULL_BASE_SHA",
  "head": "FULL_HEAD_SHA",
  "summary": "Resume publication",
  "stories": "- OPS-08 — test_resume_writes_with_human_edits recorded one PR creation.",
  "criteria": {
    "Reuse an existing PR.": "test_resume_writes_with_human_edits recorded one PR creation.",
    "Verify the deployment.": null
  }
}
```

For [parent audit](#parent-audit), use one story bullet per observation
in `stories`. Use IDs from the product spec. Join multiple IDs with a comma and space, then use a spaced
em dash and repeat the criterion result exactly. Begin the result with a
bare test name such as `test_ready` or the word `Manual`. Follow it with
a space and at least two words describing the observed outcome, as in
`test_ready reports active` or `Manual finish left both dates unchanged.`
The audit leaves other opening formats and explicit non-results open.
The maintainer checks that the observation demonstrates the criterion.

Under a single `## Acceptance criteria` or `### Acceptance criteria` heading, list one unique criterion
per line until the next heading. Use a dash or a numbered marker with up
to nine digits, such as `- [ ] Ready`, `1. [x] Tested` or `2) [X] Reviewed`.
Both `[x]` and `[X]` mean checked. Put examples under a separate heading.
Start headings and code fences in column one, outside lists and quotes.
Preparation checks the live list before creating a worktree. Correct any
reported line and retry. Preparation, publication and audit reject ambiguous indentation because a nested
heading or fence could hide an open item. Only CR, LF and CRLF start
new lines. Unicode separators remain part of the text.
A gap leaves the checkbox alone, appears in User story validation and prevents automatic
closing. Repeat publish after interruption. It checks the remote branch,
PR and checklist before continuing. A new revision needs fresh reviews,
verification and evidence.

GitHub [does not support conditional writes by default](https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api#use-conditional-requests).
Neither [issue updates](https://docs.github.com/en/rest/issues/issues#update-an-issue)
nor [PR updates](https://docs.github.com/en/rest/pulls/pulls#update-a-pull-request)
document a guard against a concurrent body edit. Another read can reveal
drift but cannot prevent an overwrite. Publish can push the reviewed branch
and create a PR. It never replaces an existing body. The [merge SHA
guard](https://docs.github.com/en/rest/pulls/pulls#merge-a-pull-request)
protects the head only.

For pending publication run `python3 scripts/batch.py PARENT compare ISSUE`.
Check the proposed revision and any stale evidence warning. Review the
separate issue and PR diffs from original to proposed and original to live.
Each comparison saves available versions in a fresh private directory
under `batches/publication-*/` in the common Git directory. Inspect
`issue.original.md`, `issue.proposed.md`, `issue.live.md` and their
`pr.*.md` counterparts there. These files capture a snapshot only.
A new PR has no original body. If the PR was
edited before the first read, publish saves the revised proposal before
stopping without a push. After a lost create response, use the submitted
description in `original_pr` as the comparison point for that edit. Coordinate with
other editors and apply only the reviewed changes on GitHub. Preserve
unrelated notes and tasks. If criteria were added, removed or revised,
reassess the checklist and supply evidence for the entire live list in
order. Use null for gaps. Run publish again to see the revised proposal.
A report with unchanged criterion text and order still requires the
original or proposed checkbox marks. To keep new PR prose, include it
in the report summary or story validation and match the rendered
description exactly. Repeat
publish with the reconciled report. Publication stays pending until the
CLI confirms the PR identity and text, reviewed revision and checklist.
After a lost create response, repeat publish to find the existing PR.
Reconcile and eligibility check the remote evidence again because the
reads cannot lock both bodies.

Repeat `reconcile ISSUE` until current CI appears. A partial publication
can discover CI for its recorded PR while the body and revision still
match. Fill the gaps and repeat publish before overlap or merge eligibility.
CI discovery cannot refresh publication evidence. Republish whenever the
reviewed head or base changes, even if the CI run is green.
If the same head was reviewed against an earlier base, reconciliation
requires a new CI run that GitHub associates with this PR, head and base.
If GitHub omits that association, review, verify and publish a new head.

Only with separate
maintainer permission use `merge ISSUE --authorize-merge --head HEAD`
for a completed publication. If the result is uncertain, repeat reconcile
to confirm the merged head on main and issue closure before cleanup.
Legacy manual PRs still use the existing eligibility and reconciliation
commands.

Put each closing keyword and issue reference on its own line in the PR
description, for example `Closes #2`. The CLI ignores references embedded
in prose. It expects merge commits containing the PR head and the CI
workflow's verify check.
Investigate ambiguous history manually. The audit requires a successful
main push run for each exact merge SHA. It exits unsuccessfully on gaps.
Verification runs `make verify-focused BASE=BASE_SHA` in the recorded worktree and sends
its log to stderr unless `--compact` is set. Keep the worktree clean. Local verification polls the
branch, HEAD and working tree every half second. Batch verification also
checks the recorded revision, review invalidation and local origin/main.
It fetches before and after the checks, so a change only on the server
becomes visible at the next fetch. You can record reviews while checks run.

After restart, use `status` from any linked checkout. A running coordinator
holds the attempt log locked. Wait for it to finish. If activity is uncertain
(including old checkpoints without logs), confirm the checks have stopped
before retrying. Never kill a process based on a recorded PID. A retry
supersedes unfinished attempts and revokes earlier success. A late result
cannot restore it. After failure inspect the log, resolve the cause and
repeat verification. After success follow the remaining review and CI gates.

`show` lists the last five attempts per ticket with reviewed base and head,
identity, UTC timestamps, outcome when known and local log path. Starting
a sixth drops the oldest entry and log. The owner-only logs under the common
Git directory’s `batches/` keep the last 64 KiB of combined Make output,
Git fetch output and error details. Live output may skip chunks when stderr
is full so verification can still stop promptly. Logs may contain secrets.
Keep them private and redact
any excerpts before sharing. The general review history is retained.

A changed revision, a dirty checkout or a blocking review stops the owned
check process group. If checks stop, inspect the reported revision, preserve
edits, integrate latest main and record the clean replacement for both
reviews and verification before pushing. Only successful checks that pass
final validation add a shared cache entry. The pre-push hook still applies.

Cleanup uses git worktree
remove without force, so save any ignored files you need first.

For authorized overlap, pass `--overlap` at initialization or use
`overlap enable` on an existing checkpoint. Use `overlap disable` for serial work.
Check `show` from a linked worktree for the change history. Even
when enabled, a later worker needs current permission and an explicit
`--allow-overlap` on prepare and record while its predecessor verifies.
A blocked decision, changed base or head, or return to implementing clears
current approvals and verification. Inspect history for previous decisions.
Record the revision first, then each decision in its own review command.

### Parent audit

Run `python3 scripts/batch.py PARENT audit` after the final merge.
The report checks every native child, even earlier merges outside the
checkpoint. Each needs a complete checklist, closure, one matching merge
on main and successful main CI on that merge commit. A parent criterion
matches automatically only when exactly one native child has identical
criterion text.

For differing wording, multiple sources or another parent's child, add
`--mapping FILE`. Copy the exact parent and child criterion text without
checkboxes into this JSON structure. For example, the first #280 criterion
needs observations from both #300 under #291 and #290 under #280.

```json
{
  "Parent criterion": [
    {"parent": 291, "issue": 300, "criterion": "First child criterion"},
    {"issue": 290, "criterion": "Second child criterion"}
  ]
}
```

Omitting `parent` selects the audited parent. Check each `REVIEW` line
against the linked child, merged PR, reviewed head, story IDs and test
or manual result. A missing or ambiguous observation, superseded review
or pending main check can leave a criterion `OPEN`. Gaps cause a nonzero
exit. The report leaves issues and checkpoints unchanged. The maintainer
judges the combined evidence and decides on checklist edits and closure.
