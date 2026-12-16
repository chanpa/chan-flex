# Community publishing retrospective

These are proposed follow-ups from the second deliverable of #111, covering
#118, #119, #120 and #130. They are listed in priority order.

## 1. Protect the main checkout during delegated work

Five draft files for #130 and a story coverage edit landed in the main
checkout even though the ticket had its own worktree.

- Update the shared `implement-spec` skill to capture the original checkout's
  status and existing changes before dispatching work.
- Give each agent its absolute worktree path and expected branch. Before
  editing, compare both with `git rev-parse --show-toplevel` and
  `git branch --show-current`. Set the working directory for each command
  and use absolute paths for patches.
- Compare the original checkout with the baseline before reporting completion.
  Flag unexpected changes and preserve concurrent user edits.

## 2. Verify native GitHub Stacks

The PRs had dependent bases, but the initial handoff missed the native stack.
Add a completion check to the implementation workflow using the existing
[issue tracker workflow](../agents/issue-tracker.md#working-with-github-stacks).

- Confirm membership and order with `gh stack view`. Check draft status separately.
- Verify the bottom PR targets the integration branch and each subsequent PR
  targets its immediate prerequisite. Inspect each incremental diff.
- Repeat after syncing or retargeting. Once the tickets are integrated,
  verify the final PR to the default branch closes each delivered ticket.

## 3. Check Jinja template formatting automatically

PRs #139 and #140 passed checks with hard-to-read, single-line templates.
The repo already has Prettier and its Jinja plugin.

- Move the four-space setting from the Makefile into `.prettierrc`.
  Use the quoted glob `"app/frontend/templates/**/*.html"` for both writing
  and checking so Prettier handles nested directories consistently.
- Establish a formatting baseline in a dedicated PR. Review rendered output
  for whitespace changes before enabling enforcement.
- Add a phony `check-html` target running
  `npx prettier --check "app/frontend/templates/**/*.html"` and call it from
  `make test` after dependency installation. This covers pre-commit and CI.
  Confirm a deliberately unformatted nested template fails the check.

## 4. Synchronize browser journeys with the rendered chart

In PR #144, CI showed Duration selected while the Average pace chart was
still visible. Commit `028de5a` added a wait for the Duration chart in the
affected journey.

- Extract a Playwright helper that selects a metric, waits for the expected
  chart by accessible name, then waits for HTMX to settle before the next
  interaction. A missing settling class alone can precede the response.
- Use it across similar metric changes. Keep milestone assertions in the
  journeys and verify both phone and desktop behavior.

## 5. Avoid duplicate checks and oversized logs

The full browser suite ran twice locally for the same change because the
pre-push hook repeated the manual run.

- Have the implementation agent inspect `git config --get core.hooksPath`,
  the active hooks and [testing guidance](../testing.md) before planning checks.
  Run focused checks during development and let enabled hooks run their
  full suites. Run missing checks explicitly when hooks are inactive.
- Filter failed CI logs to the failing test, assertion and relevant browser
  snapshot first. Expand to the full log when needed.
