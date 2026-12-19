# Issue tracker

Use the `gh` CLI to read, create, label, comment on, and close issues in `chanpa/chan-flex`. Publish feature proposals as GitHub issues. The [product specification](../product-spec.md) lives in the repository. Identify affected story IDs during issue planning and update their outcomes first on the feature branch. Add a [coverage file](../coverage/) for every new product story ID in the same PR. During implementation, update affected files with specific test evidence and remaining gaps. Include their IDs and validation evidence in the PR. Resolve ticket references with `gh issue view`.

When auditing acceptance criteria or opening a PR, start with the linked issue
and the relevant [story coverage files](../coverage/). Match
each criterion to the implementation and specific test assertions, then run the
relevant checks and record the results. Update the issue body to check off each
criterion that is met. Leave unmet or unverified criteria unchecked and record
any remaining gaps in the PR.

Use native GitHub sub-issues for parent-child relationships and native issue dependencies for blockers. For Wayfinder, use a `wayfinder:map` issue and link its tickets as sub-issues. Use open blockers and assignee status to identify the next available ticket.

**PRs as a request surface: no.**

## Pull requests for issues and specs

Target every PR at `main`. By default, keep one implementation PR active at a time,
including drafts and work awaiting review. Check `gh pr list --state open`
and the current checkout before starting another feature.

1. Choose the highest-priority unblocked issue. Respect assignees and
   non-code blockers. Leave other unblocked tickets queued.
2. Fetch `origin` and branch from the latest `origin/main`. Name the branch
   `<kind>/<issue-number>-<short-title-slug>` using the canonical issue title,
   for example `feature/32-session-set-suggestions`. Resolve likely typos
   against the issue before branching.
3. Keep each change safe to release. Split large features into independently
   safe increments. Combine inseparable changes in one PR. Use a feature flag
   only when unfinished behavior needs to stay hidden. Merging to `main`
   runs verification. Publishing requires a protected version tag.
4. Open the PR with validation evidence and a separate `Closes #<number>`
   for each issue it fully resolves. Reference unfinished issues without
   closing them. Keep parent issues for tracking. Close a parent only after
   all children have landed and its acceptance criteria are verified.
5. Wait for review, passing checks and merge authorization. After merge,
   verify issue closure and refresh `origin/main` before starting the next
   issue. A dependent issue waits for all prerequisites to land on `main`.

Research and review can run in parallel. Implement separate features
concurrently only when the user explicitly requests it. Before splitting
implementation work, compare expected edits, including shared templates,
generated CSS, migrations, the product spec and story coverage. Sequence
overlapping edits and keep each worker's scope clear.

### Explicit batch exception

Use the [implement-batch skill](../../.agents/skills/implement-batch/SKILL.md)
for ordered batches. Give each ticket a fresh session. When the user authorizes overlap, start the next independent ticket as
soon as the preceding PR has a CI run. Check live dependencies and shared
files first. Keep the requested order. Keep at most one worker implementing and one PR
verifying. Pause the worker if the preceding PR needs repairs. A dependency
must land on main before work starts. Keep shared or conflicting edits serial.

Use [private worker reports and phase handoffs](../testing.md#worker-reports-and-phase-handoffs)
for long batches. Keep the coordinator conversation to decisions, short
outcomes and report paths. Delegate CI diagnosis to a fresh read-only worker.
Use a fresh coordinator at each agreed phase boundary and recheck the
checkpoint against live state. Preserve the requested order across parents.

Merge the preceding PR as soon as checks, review and permission allow.
Before publishing the next ticket, fetch and integrate the latest origin/main,
resolve conflicts and run both reviews and focused verification on that tree.
Review the complete diff initially and whenever the base changes. For a
bounded repair on the same base with both prior reports, have both reviewers
check the diff since the reviewed ancestor, the findings and affected behavior.
Record fresh decisions for the exact revision. Treat minor suggestions as
follow-ups. Hosted CI runs the full regression suites for code and mixed changes.
[Documentation-only changes](../testing.md#documentation-only-changes)
still require a successful `verify` result.
Before each merge confirm the current PR head includes latest main, both
Standards and Spec reviews have no blockers, and all required checks are green
for that head. Reintegrate and repeat if either ref moves. Batch permission
alone does not authorize merges.

### Delegated ticket work

Record the original checkout’s branch, status, diffs and untracked file hashes
before delegation. Give each worker its absolute worktree root, branch and
base commit on `main`. Verify the root and branch before editing, set the working
directory for every command and use absolute patch paths inside the worktree.
Compare the original checkout with the baseline before handoff. Preserve
concurrent edits and report unexplained differences.

## Implement a spec

For delegated work, share the selected spec, ticket and dependency links
with implementers and reviewers. Add a **User story validation** section to
the PR body. Group stories by spec and pair each expected outcome with a
specific test and what it verified, or with short manual check steps and
the expected result. Mark unverified outcomes as pending.

## Protect unrelated edits

Before editing, compare `git status -sb` and the current branch's issue with
the requested change. For unrelated work, use a separate worktree so existing
edits stay with their issue. Fetch `origin` first.

```sh
git worktree add -b "$branch" "../chan-flex-$issue" origin/main
```

Check the branch and `git diff --cached --stat` before committing. Keep
each commit scoped to the issue being validated.

## Publish a batch of sub-issues

1. Save each approved issue body to its own file. Create issues in dependency
   order with `gh issue create --body-file` and the agreed label.
2. Record each issue URL and number as soon as creation succeeds. Get its
   numeric database ID with
   `gh api repos/chanpa/chan-flex/issues/<number> --jq .id`.
3. Link the child to its parent with
   `gh api --method POST repos/chanpa/chan-flex/issues/<parent>/sub_issues -F sub_issue_id=<child-id>`.
   Link a blocked issue to its blocker with
   `gh api --method POST repos/chanpa/chan-flex/issues/<blocked>/dependencies/blocked_by -F issue_id=<blocker-id>`.
   Use issue numbers in endpoint paths and database IDs in request fields.
4. Read back `sub_issues` and `dependencies/blocked_by` with `gh api` and verify
   every intended relationship. If publishing stops partway through, use the
   recorded issues and read back their links before retrying. Check for an
   existing issue with the intended title and body if creation returned no URL.
