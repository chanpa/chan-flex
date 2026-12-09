# Testing

Run the unit and ASGI integration tests with:

```sh
uv run pytest
```

`make test` also rebuilds the generated stylesheet before running checks. CI
separately verifies that the committed stylesheet matches its source, so local
rebuilds do not weaken the pull request check.

Start the app for local development and manual testing with:

```sh
make dev
```

This installs dependencies, applies local database migrations, seeds the
exercise library, builds the stylesheet, and starts the app at
<http://127.0.0.1:8001>. It uses `chanflex.db` in the project directory unless
`DATABASE_URL` is set. Local sign-in uses a fixed `Local Developer` account and
does not need Google credentials. To test Google sign-in locally, set
`AUTH_PROVIDER=google` and provide `GOOGLE_CLIENT_ID` and
`GOOGLE_CLIENT_SECRET`, then run `make dev`. Production defaults to Google
sign-in and rejects the local provider.

Run the Playwright browser tests with:

```sh
make test-e2e
```

The first browser test run installs Playwright's Chromium build. The browser
tests create a temporary SQLite database and start a local test server; they do
not use `chanflex.db` or call Google's OAuth service.

## Regression test patterns

- **Custom HTTP handlers.** Exercise the factory-built app over HTTP. Check
  the status, rendered response, and relevant framework headers, such as
  `Allow` on a 405. If the handler resolves identity, exercise supported
  database dependency overrides and verify the original error still renders
  when lookup fails. See [HTTP error tests](../tests/test_http_errors.py).
- **Controls that move after an action.** Use Playwright to verify the new
  order and where keyboard focus lands. Also cover the case where the person
  moves focus elsewhere while the action is pending. See
  [Active Session browser tests](../e2e/test_application_journeys.py) and [isolated Active Session JavaScript checks](../e2e/test_active_session_js.py).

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
