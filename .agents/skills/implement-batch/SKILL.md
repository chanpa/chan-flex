---
name: implement-batch
description: Implement or resume an explicitly requested ordered batch of chan-flex GitHub issues with a fresh worker per ticket and optional overlap during CI.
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

## Ticket session

Start a fresh Codex session with `fork_turns="none"` for each ticket. Supply the absolute worktree, branch, base SHA, issue and spec links, dependencies, constraints and recovery notes. Include this instruction explicitly in every new or resumed ticket handoff, replacing ISSUE and BRANCH with their values.

> Invoke `$mattpocock-skills:implement-spec` for ISSUE only. Treat its acceptance criteria and linked story outcomes as the scoped spec and ISSUE as the entire ticket graph. Use the parent and sibling issues for context only. Use the prepared BRANCH as the integration branch. Follow the tracker workflow and update affected stories first.
>
> Delegate implementation and debugging to fresh subagents. Use `$mattpocock-skills:tdd` in the implementer worktree and a merger subagent to integrate the commit into BRANCH. Run `$mattpocock-skills:code-review` against the supplied base on the integrated branch. Return the base and head SHAs, test evidence and separate Standards and Spec reports. Leave pushes, PR creation and updates, issue closure and merging to main to the batch coordinator.

If the skill is unavailable, record the blocker and pause the ticket. If fresh workers are unavailable, hand off this checkpoint to a new session before implementation.

## One ticket

Use `python3 scripts/batch.py PARENT record ISSUE STAGE` with these arguments at each handoff. Repeat the current stage with --note to record findings, decisions, fixes or interruptions. Use full SHAs.

1. Prepare a clean worktree off latest origin/main. Record `implementing --branch BRANCH --worktree ABSOLUTE_PATH --base BASE --head HEAD`. Launch the ticket session above.
2. After any earlier merge, have the ticket session integrate latest main and repeat review if the diff or base changed. Record `review --base BASE --head HEAD`. Use the session's independent reports for that exact base and head. Record each result with `review --standards pass` or `review --spec blocked --note "finding"`. Record optional suggestions separately. For blockers, integration changes or failed CI return to implementing, have the ticket session delegate fixes to a fresh implementer, record the fix and repeat both reviews on the updated head.
3. After both pass, push the reviewed branch from a clean checkout. Open or update the PR with validation evidence. Find the CI run via `gh run list --event pull_request --commit HEAD`. Record `verifying --pr PR --run RUN`. Watch with `sh scripts/watch-ci.sh RUN`. Apply the tracker overlap rule. Pause any later worker before fixing this ticket.
4. Confirm the run matches the PR head, all required checks passed, reviews are resolved and latest origin/main is an ancestor. With merge permission, use `gh pr merge PR --match-head-commit HEAD` with the repository's merge method. Confirm the merge commit is on fetched origin/main and verify issue closure. Record `merged --merge SHA`. Retain the checkpoint for resume. Clean up only owned, clean worktrees after verifying the merge. Check parent acceptance criteria after the final child.
