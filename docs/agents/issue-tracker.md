# Issue tracker

Use the `gh` CLI to read, create, label, comment on, and close issues in `chanpa/chan-flex`. Publish specs as GitHub issues. Resolve ticket references with `gh issue view`.

Use native GitHub sub-issues for parent-child relationships and native issue dependencies for blockers. For Wayfinder, use a `wayfinder:map` issue and link its tickets as sub-issues. Use open blockers and assignee status to identify the next available ticket.

**PRs as a request surface: no.**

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
