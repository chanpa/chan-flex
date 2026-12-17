# Issue tracker

Use the `gh` CLI to read, create, label, comment on, and close issues in `chanpa/chan-flex`. Publish feature proposals as GitHub issues. The [product specification](../product-spec.md) lives in the repository. Identify affected story IDs during issue planning and update their outcomes first on the feature branch. Add every new product story ID to the [coverage table](../story-coverage.md) in the same PR. During implementation, update affected rows with specific test evidence and remaining gaps. Include their IDs and validation evidence in the PR. Resolve ticket references with `gh issue view`.

When auditing acceptance criteria or opening a PR, start with the linked issue
and the relevant rows in the [story coverage table](../story-coverage.md). Match
each criterion to the implementation and specific test assertions, then run the
relevant checks and record the results. Update the issue body to check off each
criterion that is met. Leave unmet or unverified criteria unchecked and record
any remaining gaps in the PR.

Use native GitHub sub-issues for parent-child relationships and native issue dependencies for blockers. For Wayfinder, use a `wayfinder:map` issue and link its tickets as sub-issues. Use open blockers and assignee status to identify the next available ticket.

**PRs as a request surface: no.**

## Pull requests for issues and specs

Name branches from the canonical GitHub issue, using
`<kind>/<issue-number>-<short-title-slug>`. For example, use
`feature/32-session-set-suggestions` for issue #32. For an integration branch,
use the parent issue number and title. Derive the slug from the issue title,
not wording in the request; resolve likely typos against the issue before
creating the branch.

- **Standalone issue or spec** — Branch from `main`, open the PR against
  `main`, and include `Closes #<number>` in its body.
- **Parent issue with independently mergeable subtickets (default)** — Treat
  the parent as a tracking issue; it does not need an integration branch or a
  parent PR. Each subticket gets a branch from `main` and its own PR against
  `main`, with `Closes #<subticket-number>` in the body. Review and merge each
  child PR independently. A dependent child waits until its blocker has merged
  into `main`, then branches from the updated `main`. Close the parent after
  all children are complete and the parent acceptance criteria are satisfied.
- **GitHub Stacks** — Use a stack when a change needs code from an open
  prerequisite PR, work can continue during review, and each step can land
  safely in order. A large ticket can also split into separately testable
  steps this way. Keep independent siblings on separate branches. Where
  several dependencies converge, wait until all but one are on `main`
  before stacking on the remaining prerequisite. Keep non-code blockers
  in force.
- **Parent integration PR (exception)** — Use an integration branch when
  the combined change must land atomically. Create the integration
  branch from `main` and open a draft parent PR against `main` after its first
  change. Branch subtickets from the integration branch and target it with
  their child PRs. Reference each child with `#<number>` and keep it open until
  the parent PR merges into `main`.

GitHub interprets closing keywords only when a PR targets the repository's
default branch. A child PR targeting an integration branch cannot close its
subticket; in that workflow, the parent PR closes the parent and all subtickets
after the combined change merges to `main`. See [GitHub's linking rules](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/linking-a-pull-request-to-an-issue).

### Delegated ticket work

Record the original checkout’s branch, status, diffs and untracked file hashes
before delegation. Give each worker its absolute worktree root, branch and
immediate base. Verify the root and branch before editing, set the working
directory for every command and use absolute patch paths inside the worktree.
Compare the original checkout with the baseline before handoff. Preserve
concurrent edits and report unexplained differences.

### Working with GitHub Stacks

1. Create a feature integration branch from `main` for the complete feature,
   using the parent issue number and title. Use `gh stack init --base
   <integration-branch> <bottom-branch> <next-branch>` in dependency order.
   The stack root targets the integration branch, so each PR can merge there
   one at a time and the completed feature remains on one branch for a later
   PR to `main`. Name ticket branches from their canonical issues, adding a
   short step suffix when splitting one ticket. If native stacks are
   unavailable, wait for the prerequisite to merge and use the independent
   workflow.
2. Test each step against its immediate base. Before publishing, inspect
   `gh stack view` and confirm every included branch is in scope.
   `gh stack submit` publishes the whole stack. Verify each PR's base and
   incremental diff. After submission, sync or retargeting, compare
   `gh stack view` with the expected ticket order and recheck each open
   PR’s base and diff. Check draft status separately. Then add its issue reference and validation evidence.
3. After a prerequisite changes, use `gh stack sync` and `gh stack rebase`
   as needed. Retest affected steps and verify their diffs before resubmitting.
4. Merge bottom up when authorized, then sync and retarget each next PR to the
   integration branch. An upper PR includes unmerged steps below it. Once all
   steps have merged, open or update a PR from the integration branch to
   `main`. Put the ticket closing references on that final PR, since GitHub
   only closes issues from PRs targeting the default branch. Verify ticket
   closure after it lands. Keep the tracking parent open until every child
   and parent validation is complete.

## Implement a spec

1. List open issues with numbers, titles, labels, and assignees to identify
   candidates. Fetch the native sub-issue and blocker links for the selected
   work.
2. Save each selected spec and ticket body once in a session directory shared
   with subagents. In the first handoff, give implementers the file paths and
   dependency links for their work. Reuse those files during review.
3. Add a **User story validation**
   section to its body. Group stories by spec and state each expected outcome
   in enough detail to review it from the PR. Pair each outcome with a
   specific test and what it verified, or with short manual check steps and
   the expected result. Group related stories when the same evidence covers
   them. Mark any story that still needs verification as pending.
4. Apply the workflow rules above to each dependency chain. Independent
   PRs and stacks can coexist under one tracking issue.
5. In the integration workflow, mark the parent PR ready only after
   every child PR has merged and combined validation passes; include a
   separate `Closes #<number>` line for the parent and every subticket in that
   parent PR.

## Keep concurrent work separate

Before editing, compare `git status -sb` and the current branch's issue with
the requested change. For unrelated work, use a separate worktree so existing
edits stay with their issue. Choose the base using the dependency rules above.

```sh
git worktree add -b "$branch" "../chan-flex-$issue" "$base"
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
