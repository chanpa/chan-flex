---
name: implement-batch
description: Implement or resume an explicitly requested ordered batch of chan-flex GitHub issues with a fresh worker per ticket and optional overlap during CI.
disable-model-invocation: true
---

Read AGENTS.md and docs/agents/issue-tracker.md. Act as coordinator. Respect the user's stop point, review requirements and merge permissions. A checkpoint records observations and grants no permissions.

## Start or resume

Use `python3 scripts/batch.py PARENT show` from any worktree of this clone. State lives in the common Git directory under batches/PARENT.json. If absent, read the parent, page through `gh api --paginate repos/chanpa/chan-flex/issues/PARENT/sub_issues`, and confirm the requested order and scope. Check existing work and merged children before initializing the remaining queue once.

```sh
python3 scripts/batch.py PARENT init FIRST SECOND THIRD
python3 scripts/batch.py PARENT record FIRST queued --depends
python3 scripts/batch.py PARENT record SECOND queued --depends FIRST
```

Append `--overlap` to init only for explicit permission to start during verification. Read each ticket and its `dependencies/blocked_by` endpoint before recording dependencies. Use an empty --depends for none. Verify external dependencies on main separately. Respect assignees and manual blockers. Never silently reorder.

On every resume, fetch origin, compare the checkpoint with `git worktree list --porcelain`, status, local and remote SHAs, open PRs and merged history. For each PR check `gh pr view PR --json state,headRefOid,baseRefName,mergeCommit,mergeable,reviewDecision,statusCheckRollup` and `gh run view RUN --json headSha,status,conclusion`. Recover missing observations before creating anything. Stop on unexplained divergence. Preserve existing edits.

## One ticket

Use `python3 scripts/batch.py PARENT record ISSUE STAGE` with these arguments at each handoff. Repeat the current stage with --note to record findings, decisions, fixes or interruptions. Use full SHAs.

1. Prepare a clean worktree off latest origin/main. Record `implementing --branch BRANCH --worktree ABSOLUTE_PATH --base BASE --head HEAD`. Start a fresh Codex worker with fork_turns="none" for this ticket only. Supply its worktree, branch, base, ticket, spec, dependencies, constraints and relevant recovery notes. Require the tracker workflow, story updates, focused tests and a commit. Reserve push and merge for the coordinator. If fresh workers are unavailable, hand off this checkpoint to a new session before implementation.
2. Integrate latest main in the ticket worktree after any earlier merge. Record `review --base BASE --head HEAD`. Request separate independent Standards and Spec reviews of this diff. Record each result with `review --standards pass` or `review --spec blocked --note "finding"`. Record optional suggestions separately. For blockers, integration changes or failed CI return to implementing, record the fix and repeat both reviews on the updated head.
3. After both pass, push the reviewed branch from a clean checkout. Open or update the PR with validation evidence. Find the CI run via `gh run list --event pull_request --commit HEAD`. Record `verifying --pr PR --run RUN`. Watch with `sh scripts/watch-ci.sh RUN`. Apply the tracker overlap rule. Pause any later worker before fixing this ticket.
4. Confirm the run matches the PR head, all required checks passed, reviews are resolved and latest origin/main is an ancestor. With merge permission, use `gh pr merge PR --match-head-commit HEAD` with the repository's merge method. Confirm the merge commit is on fetched origin/main and verify issue closure. Record `merged --merge SHA`. Retain the checkpoint for resume. Clean up only owned, clean worktrees after verifying the merge. Check parent acceptance criteria after the final child.
