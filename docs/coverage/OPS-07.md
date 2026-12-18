# OPS-07

## Current browser evidence

[Recorded result](../story-coverage.md#isolated-release-evidence). [Tag push rehearsal](../updates.md#rehearse-a-tag-push-ops-07) checks the published digest, commit and successful rollout. [Chromium](../../rehearsals/test_tag_journey.py) verifies styled dashboard access (ACCESS-01), a single Active Session with 42.5 kg × 7 (SESSION-01), both history links (HISTORY-01) and unchanged 50 kg × 8 and 400 kg total (HISTORY-02) before and after deployment.

## Other evidence and remaining checks

The [cleanup scenarios](../../rehearsals/test_cleanup.py) interrupt registry setup and fail an assertion after Compose startup. They verify the run’s resources are removed and an unrelated registry survives. Live Google sign-in and hosted publication remain manual.
