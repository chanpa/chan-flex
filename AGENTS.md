## Agent skills

### Issue tracker

The [product specification](docs/product-spec.md) records current user journeys. Update affected stories first on branches that change user-visible behavior. Issues and feature proposals are tracked in GitHub Issues for `chanpa/chan-flex`. When implementing a spec, default to the independent-subticket workflow: use the parent as a tracking issue and send each child PR to `main`. Reserve a parent integration PR for work that needs unpublished dependencies or one atomic integration gate. Follow `docs/agents/issue-tracker.md` for branch names, PR bases, and issue closure.

### Triage labels

Use the five default triage labels. See `docs/agents/triage-labels.md`.

### Domain docs

This repo uses a single-context domain layout. See `docs/agents/domain.md`.
