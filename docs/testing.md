# Testing

Run the unit and ASGI integration tests with:

```sh
uv run pytest
```

Run the Playwright browser tests with:

```sh
make test-e2e
```

The first browser test run installs Playwright's Chromium build. The browser
tests create a temporary SQLite database and start a local test server; they do
not use `chanflex.db` or call Google's OAuth service.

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
