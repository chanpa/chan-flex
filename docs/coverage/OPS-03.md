# OPS-03

## Current browser evidence

—

## Other evidence and remaining checks

For #395, only one of 61 simulated lookups in the
[CI workflow](../../.github/workflows/ci.yml) allowed reuse. It was a
successful main push of the tagged commit with every required job.
Removing, failing, skipping or cancelling any of the eight Chromium
jobs, four Python jobs or `verify` triggered full checks. The workflow’s
`verify` step accepted only the four valid outcomes in 101 scenarios
covering branches, tags, reuse and documentation. No tag was created.

For #348, the 14 simulated tag lookups covered a complete main run and
each required Python, browser or verify job missing in turn, including
the new navigation group. Only the
complete set enabled reuse. The aggregate check rejected unexpected
results for normal, docs-only and reused runs. No release tag was created.

For #346, local checks ran the workflow's tag lookup filter with each
required job missing, skipped, cancelled or failed. Only a complete successful
set returned the verify job ID. The verification shell step rejected each
unexpected job result across normal, documentation-only and reused runs.
Live protected tag publication remains untested.

For #344, 12 local executions of the workflow verification script checked
normal runs, documentation changes and release reuse against success,
failure, cancellation and skipped tooling. The tag lookup filter returned
the verification job only for successful tooling and rejected failed,
cancelled, skipped and missing tooling. A live tag rehearsal remains pending.

[scripts/test-release.sh](../../scripts/test-release.sh) checks tag and actor eligibility, failed smoke, isolated registry publication, revision after digest pull and duplicate refusal. The [tag-push scenario](../../rehearsals/test_tag_journey.py) rejects branch pushes and invalid tags through a local Git remote and publishes a stable tag. Pushing a stable tag with a broken production import to a disposable remote stopped the rehearsal hook before image build or publication. The [CI workflow](../../.github/workflows/ci.yml) gates publication on `verify`, including Chromium and a clean image build. [Image smoke](../../scripts/smoke-docker.sh) follows Full Body A/B on an unseeded installation and checks the new Barbell Squat link after replacement and restart. The HTTP and persistence checks passed with production dependencies and no seed scripts. Docker execution is pending CI. The [initial PR #128 run](https://github.com/chanpa/chan-flex/actions/runs/49369711357) passed 130 pytest tests and 27 Chromium tests and skipped `publish` on the pull request event. This run predates the explicit uv pin. For #201, local execution of the workflow lookup with mocked Actions responses confirmed reuse and the summary link for an exact successful main push. A different SHA, PR or tag runs, unfinished and failed main runs, an unsuccessful latest job, an unrelated job, API errors and malformed data all selected the full suite. Workflow inspection confirmed that PRs and direct main pushes still run both suites, the clean image smoke runs on both tag paths, and `publish` requires successful `verify`. The isolated Docker rehearsal is pending because the Docker daemon was unavailable. The hosted [ruleset and CI rehearsal](../releases.md) remains pending for both successful tag paths and publication blocking after failed tag verification.

For #225, the publish job requires the PostgreSQL job alongside verify. The tag publication path has not been exercised for this change.

The combined `verify` job now includes PostgreSQL and image checks. A local shell test exercised 2,048 combinations of job results and reuse settings. Only all-success or confirmed reuse with both suites skipped and all other checks passing allowed publication to proceed to its tag eligibility checks.

For #245, `test_audit_includes_previous_children_outside_scope` in
`tests/test_workflow.py` passed against a local remote. It reports an
unchecked criterion and missing main run on an earlier merge, then accepts
a successful push run on that SHA while still reporting an unresolved child.
Live Actions evidence remains pending. Release gates are unchanged.

For #246, the local `test_audit_includes_previous_children_outside_scope`
regression in `tests/test_workflow.py` still checks missing main verification
on an earlier merge using simulated Actions responses. Release gates are
unchanged. Live publication was outside this rehearsal.

For #247, `test_audit_includes_previous_children_outside_scope` still
reported missing main verification using simulated Actions responses.
Only local checks gained cancellation. Hosted PR, main and release workflows
are unchanged. Live release publication was outside this rehearsal.

For #248, the existing coverage check in the source verification path
passed locally after reclassifying the lower-level evidence. A disposable
copy with an HTTP citation in OPS-08 browser evidence failed with exit
status 2. Hosted verification and release publication were outside this check.

For #249, `test_delayed_ci_and_lost_merge` in `tests/test_workflow.py`
rejects successful CI for another head and confirms ancestry on a local
main after a simulated lost merge response. Release gates are unchanged.
Live hosted verification and tag publication remain outside this rehearsal.

For #249, `test_repaired_head_requires_fresh_publication` simulates green CI
after a manual push and again after main advances. In both cases the CLI
rejects eligibility and merge with evidence for the previous revision.
After republishing on the new base, the CLI still rejects the old run
and restores eligibility with a new run tied to the current PR and base.

For #249, `test_publication_drift_blocks_ci_eligibility_and_overlap`
rejects eligibility despite green CI when a managed PR loses validation
but retains its closing reference, or the issue checklist changes.

For #250, `test_inspection_overlap_and_failed_checks` in
`tests/test_workflow.py` passed. A failed verify check paused work even
when the simulated run still reported success. Inspection left the
checkpoint unchanged and did not fetch. Hosted CI and tag publication
were outside this read-only rehearsal.

`test_inspection_before_reconciliation` also caught a failed verify job
and a changed PR body between managed publication and reconciliation.

For #250, `test_repaired_head_requires_fresh_publication` checks that
status requests reviews, verification and publication in order when main
advances without changing the PR head.

`test_inspection_during_verification` runs status during local checks
after both reviews pass. It confirms the coordinator is told to check
that verification has stopped before retrying.

For #258, `test_complete_criteria_still_require_order_and_verified_merge`
in `tests/test_workflow.py` audits a closed child with a single merge on
a temporary main branch. It accepts a successful push run on that commit,
then rejects an open issue, a second matching merge, a successful run on
another SHA and a missing run. `test_ordered_criteria` checks that an open
numbered item blocks verification even with a successful run.
`test_inline_code_cannot_hide_unchecked_criterion` confirms audit reports
the open item between inline code and a fenced example.
`test_invalid_criteria` checks that Unicode separators, nested fences
and an indented heading cannot produce a verified audit. For each of 16
inputs it checks both issue bodies, zero writes and the verified batch
bytes after publish and audit. GitHub and
Actions were simulated. Hosted checks and release publication remain untested.

For #260, `test_workflow_overlap` in `tests/test_workflow.py` replays
source, reuse, image, postgres and both Chromium groups against a temporary
remote. A failed journeys job while remaining runs pauses overlap. Without
a failure, delayed verify allows authorized overlap but still blocks
eligibility. Only successful CI without requested changes permits the
eligibility check to pass. No merge or remote write occurs. Hosted Actions
and tag publication remain outside this simulated PR rehearsal.

For #262, `test_audit_includes_previous_children_outside_scope` in
`tests/test_workflow.py` verifies a merge on page eleven with successful
main CI. Status resolves the closed dependency and flags a second matching
merge on that page. `test_delayed_ci_and_lost_merge` changes the PR body
after review thread checks and confirms the authorized merge stops before
writing. These simulations do not exercise live GitHub or release tags.

For #310, the aggregate job shell passed a local matrix of 1,296 combinations
of ref type, scope, reuse, lookup and downstream results. Documentation-only
success requires classification and four skipped job groups on a non-tag
ref. The tag lookup with simulated GitHub responses accepted a successful
main run with source, both browser groups and verify. Skipped, missing or
failed suites led to full checks. No release tag was created.

For #422, `test_ci_scope_and_rules` in `tests/test_ui_check.py` ran the
workflow's scope and UI commands in a disposable Git repository. A guide
alone selected documentation checks. A stale index alone selected full
verification and failed with regeneration instructions. Regeneration
passed, then a committed legacy replacement failed against its parent.
The local rehearsal passed. Hosted CI and tag publication remain unverified
here. Release eligibility and reuse requirements are unchanged.
