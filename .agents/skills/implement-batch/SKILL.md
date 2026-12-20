---
name: implement-batch
description: Implement or resume an explicitly requested ordered batch of chan-flex GitHub issues with a fresh worker per ticket and optional overlap during CI.
---

Read AGENTS.md and docs/agents/issue-tracker.md. Act as coordinator. Respect the user's stop point, review requirements and merge permissions. A checkpoint records observations and grants no permissions.

## Start or resume

Run these commands from any worktree of the same clone. Use Git, authenticated GitHub CLI with pagination and slurp support, Python 3 and the project prerequisites in docs/testing.md. The checkpoint lives in the common Git directory under batches/PARENT.json.

```sh
python3 scripts/batch.py PARENT status
# Only if absent, supply the explicitly requested order, including finished tickets.
# For authorized overlap. Omit --overlap for serial work.
python3 scripts/batch.py PARENT init --github --overlap FIRST SECOND THIRD --compact
```

Status reads the checkpoint and checks Git and GitHub without fetching or writing. Treat recorded values as history. Pause if observations are stale or unavailable. Use `--compact` for every mutation that supports it. Filter `show` to the required ticket and fields locally. Keep full JSON, success logs, large diffs and reports out of the coordinator conversation. Return short progress updates at integration, blocking findings and completion.

For a shared Implementation order like #291 and #280, initialize each parent with all its own children in plan order. Keep this plan serial. Check the source, phase, owning parent and next ticket. Compare the current pending sequence or its first few tickets with `status --order FIRST SECOND` or `handoff ISSUE --order FIRST SECOND`. Resolve disagreements with both live parents and checkpoints before continuing. Without a phase table, follow the explicit checkpoint order.

Append --overlap only for explicit permission. GitHub discovery pages through children and PRs, checks native dependencies, assignment and triage labels, and records verified merges. Read the issue and comments for manual blockers. Never silently reorder. Bare init remains an offline checkpoint command. Existing checkpoints work without reinitialization.

Use `python3 scripts/batch.py PARENT overlap enable --note "reason" --compact` or `overlap disable` to record a change. For an existing serial checkpoint, enable overlap when authorized. Check the current instructions on resume. As soon as the preceding PR has a CI run, check the next ticket’s dependencies, manual blockers and likely edits. Start that ticket during CI if independent and authorized. Hold shared edits until merge. Never skip a blocked ticket. Append `--allow-overlap` to each prepare and record command for the single independent later worker only with current authorization. Repeat prepare to check the earlier PR and CI before resuming. Pause the worker immediately on withdrawal or repair, keep the edits and record the earlier ticket as implementing for repairs. Wait for earlier merges before final verification or publication.

Repeat prepare with the same arguments to validate a prepared checkout. Use reconcile for a published ticket. If a queued child landed after initialization, run `python3 scripts/batch.py PARENT reconcile ISSUE --compact` before preparing the next ticket. A closed issue or dependency needs exactly one linked merge with confirmed ancestry on main. Stop on unexplained differences, inspect Git worktrees and the live PR, and preserve edits. Only record a moved revision after accounting for its changes. Never overwrite or recreate a checkpoint to resume.

## Phase boundaries

Use the agreed phase order, including switches between parent issues. Do not invent a phase per ticket. Keep overlap within a phase. After the last merge of a phase, reconcile, finish cleanup and save the handoff before starting the next phase.

```sh
python3 scripts/batch.py PARENT phase LAST --next-parent NEXT_PARENT --next-issue NEXT --note "Remaining order, constraints and recovery pointers"
```

Omit `--next-parent` within one checkpoint. Initialize any required next checkpoint in the requested order first. Keep notes within 500 characters. Point to longer plans and report files. Keep permission details in the current user instructions. Never store credentials.

Pass the returned path, repo root, remaining order, current authorization and stop point to a fresh phase coordinator with `fork_turns="none"`. Have the original session dispatch each phase as a sibling, avoiding nested phase coordinators. Only one coordinator may write at a time. Return only the phase outcome, next handoff path and blockers. The new coordinator reads the handoff, this skill and the tracker workflow. Check status for both parents, compare the live issues, Git worktrees and main with the saved observations, and reconcile before continuing. Honor pauses. If the runtime cannot rotate coordinators, resume from the handoff in the current session without replaying prior reports. After the final phase audit every parent.

## Ticket session

After prepare, generate a scoped prompt with `python3 scripts/batch.py PARENT handoff ISSUE --shared "hold shared files until the preceding merge"`. Supply the actual constraints. Check the latest recovery note and story IDs, using `--stories OPS-03 OPS-08` to replace inferred IDs when needed. Check every expanded range against the issue and product spec. Resolve unknown IDs and malformed ranges before delegation. Include coverage for each proposed new story. Resolve any pause before delegation.

Start a fresh Codex session with `fork_turns="none"` for each ticket. Supply the absolute worktree, branch, base SHA, issue and spec links, dependencies, constraints and recovery notes. Include this instruction explicitly in every new or resumed ticket handoff, replacing ISSUE and BRANCH with their values.

> Invoke `$mattpocock-skills:implement-spec` for ISSUE only. Treat its acceptance criteria and linked story outcomes as the scoped spec and ISSUE as the entire ticket graph. Use the parent and sibling issues for context only. Use the prepared BRANCH as the integration branch. Follow the tracker workflow and update affected stories first.
>
> Delegate implementation and debugging to fresh subagents. Use `$mattpocock-skills:tdd` in the implementer worktree and a merger subagent to integrate the commit into BRANCH. Run focused tests for the changed behavior, including affected browser journeys, migration tests for data changes and privacy tests for access changes. Use `$mattpocock-skills:code-review` on the integrated branch. Review the full diff against the supplied base initially. For a bounded repair use the prior reviewed head as the review fixed point and check the repair diff, original findings and affected behavior on both axes. Apply the review rules below. Notify the coordinator at integration with both full SHAs. Once the review revision is recorded, save the detailed evidence and separate Standards and Spec reports in the revision directory from `reports ISSUE` following docs/testing.md. Return only the two lines from `summary ISSUE` plus at most one short blocker or follow-up line. Leave pushes, PR creation and updates, issue closure and merging to main to the batch coordinator.

If the skill is unavailable, record the blocker and pause the ticket. If fresh workers are unavailable, hand off this checkpoint to a new session before implementation.

## Review and verification

- After recording the base and head, run `python3 scripts/batch.py PARENT reports ISSUE`. Give the worker the private directory for `evidence.json`, `standards.md` and `spec.md`. Both reports start with `pass` or `blocked`, followed on line two by the full base and head separated by one space. Check the revision with `python3 scripts/batch.py PARENT summary ISSUE`. Inspect the relevant evidence and findings on disk before deciding. A summary cannot grant approval. Save a new set after repairs.

- Give both independent reviewers the base and head. For a repair also supply the last reviewed head, both reports and the regression evidence. Use targeted review only when that head is an ancestor, the base is unchanged, both reports exist and the repair stays within the reviewed scope. Otherwise review the full diff. Reviewers must still report separate decisions for the current base and head.
- Bundle blocking findings from both reports into one repair. Record minor suggestions as follow-ups in the checkpoint and PR. They do not block publication or trigger a repair cycle.
- For [documentation-only changes](../../../docs/testing.md#documentation-only-changes), run the normal batch verify command to record the revision. The hooks and CI skip test suites automatically. Keep the story consistency and merge gates.
- Count passing commit-hook checks on the same changes. Fill gaps with the smallest relevant tests. The batch verifier and pre-push share focused checks. Leave full regression suites to GitHub CI unless diagnosing a broader issue. On CI failure immediately pause overlap. Before changing the verifying ticket to implementing, capture `python3 scripts/batch.py PARENT diagnose ISSUE`. Give that prompt to a fresh read-only diagnosis worker with `fork_turns="none"`. Have it verify the live run and failing jobs, wait for logs if necessary, save a redacted diagnosis and return at most three lines. Distinguish an unavailable observation or runner failure from a code failure. Keep logs with the worker. Send the diagnosis path to a fresh repair implementer to reproduce the failure locally, including shared fixtures when relevant, then repair and recheck.

## One ticket

Use `python3 scripts/batch.py PARENT record ISSUE STAGE --compact` with these arguments at each handoff. Repeat the current stage with --note to record findings, decisions, fixes or interruptions. Use full SHAs.

1. Run `python3 scripts/batch.py PARENT prepare ISSUE KIND ABSOLUTE_PATH --compact` with the branch kind (for example feature) and a fresh path. This fetches main, refreshes blockers and open PRs and records the integration worktree. If checklist validation fails, resolve the reported line and retry. After preparation succeeds, launch the ticket session above.
2. Integrate latest main after any earlier merge. Record `review --base BASE --head HEAD` and the independent results separately with `review --standards pass` and `review --spec pass`. Record blockers with blocked and --note, keeping optional suggestions separate. Each decision records the current base and head. Check both before recording. Use a separate review --note for optional suggestions. If older evidence lacks separate decisions on both full SHAs, repeat both reviews. From verifying, return to implementing first. For repairs return to implementing, delegate fixes to a fresh implementer and use the review rules above on the updated revision.
3. Run `python3 scripts/batch.py PARENT verify ISSUE --compact` for local checks. Run this alongside both reviews. A rerun clears previous local verification before starting. The CLI watches the checkpoint, checkout and fetched origin/main and fetches again before crediting success. On cancellation, inspect the reported revision, preserve edits and repeat step 2 and verification on the clean replacement. Only after both reviews and verification pass and publication is authorized, run `python3 scripts/batch.py PARENT publish ISSUE --evidence FILE --compact` from a clean checkout using the [evidence format](../../../docs/testing.md#publication-evidence). Repeat with the same report on interruption. For manual updates, run `python3 scripts/batch.py PARENT compare ISSUE` to inspect the private original, proposed and live files for each body, preserve contributor edits as described in the evidence guide and repeat publish to confirm. A gap leaves the PR without a closing reference. Run `python3 scripts/batch.py PARENT reconcile ISSUE --compact` once a CI job appears to associate the PR and CI run. Watch with `sh scripts/watch-ci.sh RUN --quiet` while starting the next eligible independent worker as described above. Pause later work as soon as any job fails, even while others run. Merge eligibility still requires the successful verify check.
4. Run `python3 scripts/batch.py PARENT eligible ISSUE` immediately before merging. Only with current maintainer permission for this head use `python3 scripts/batch.py PARENT merge ISSUE --authorize-merge --head HEAD --compact`. For legacy manually published PRs use `gh pr merge PR --match-head-commit HEAD --merge` with the same permission. If the response is lost, check remote state before retrying. Re-run reconcile to confirm ancestry and issue closure. From another checkout use `python3 scripts/batch.py PARENT cleanup ISSUE --compact` only for an owned clean worktree. Inspect ignored files before cleanup. Cleanup treats root .venv, .uv-bin, .pytest_cache, .ruff_cache, node_modules, build, dist and wheels directories, cached Python bytecode and the generated story coverage report as disposable. Move any valuable files elsewhere. Other ignored files block removal. Retain the checkpoint.
5. Run `python3 scripts/batch.py PARENT audit` after the final merge. Supply [explicit mappings](../../../docs/testing.md#parent-audit) with `--mapping FILE` for cross-parent journeys and ambiguous matches. Resolve gaps for every child, including earlier merges. Bring the observations and remaining gaps to the maintainer. A REVIEW result leaves checklist edits and closure for a separate decision.
