# Issue tracker

Use the `gh` CLI to read, create, label, comment on, and close issues in `chanpa/chan-flex`. Publish specs as GitHub issues. Resolve ticket references with `gh issue view`.

Use native GitHub sub-issues for parent-child relationships and native issue dependencies for blockers. For Wayfinder, use a `wayfinder:map` issue and link its tickets as sub-issues. Use open blockers and assignee status to identify the next available ticket.

**PRs as a request surface: no.**

## Pull requests for issues and specs

Every issue or spec gets its own PR.

- **Standalone issue or spec** — Branch from `main`, open the PR against
  `main`, and include `Closes #<number>` in its body.
- **Parent issue or spec** — Create its integration branch from `main`. Open
  a draft PR against `main` as soon as the branch contains a change.
- **Subticket** — Branch from the parent’s integration branch and target that
  branch with the subticket’s PR. Reference the subticket with `#<number>`.
  Review and merge each child PR independently. Keep the subticket open until
  the parent PR merges into `main`.

Independent subtickets can proceed in parallel. For a dependent subticket,
wait until its blocker’s PR has merged, then branch from the updated parent
branch.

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
4. Mark the parent PR ready only after every child PR has merged and the
   combined change passes the spec’s validation.
5. Give each completed spec and ticket its own `Closes #<number>` line in the
   integration PR body so GitHub closes them when the PR merges.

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
