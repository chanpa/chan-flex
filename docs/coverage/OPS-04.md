# OPS-04

## Current browser evidence

—

## Other evidence and remaining checks

[Docker rollout rehearsal](../../rehearsals/test_rollout.py) checks failed pull, changed database, rejection of an empty current schema during migration and readiness, failed backups, recovery before migration, installed image and saved record after upgrade and separate restore on SQLite and PostgreSQL. Real schema changes need a separate rehearsal.

`test_upgrade_preserves_bindings_and_allows_corrected_retry` migrates from the prior revision on SQLite and PostgreSQL. Ambiguous aliases, unsupported measurements and a creator at a reserved ID stop the upgrade with diagnostics. The old revision and name survive failure. Correcting the data allows retry, preserves the bookmark and enforces unique keys.

`test_upgrade_reserves_original_plank_ids` verifies on SQLite and PostgreSQL that Push-Up occupying either original rep ID stops the upgrade at the prior revision. The diagnostic identifies the ID, both movements and what to verify before retry. Restoring the archived rep row and replacement link allows the upgrade.

`test_runtime_provisions_official_exercises` removes one installed Exercise at the current revision, then runs production migration twice on SQLite and PostgreSQL. Both runs yield the original complete key and ID list.

`test_catalog_preview_matches_mixed_release` runs the production CLI on SQLite and PostgreSQL. Preview identifies a retired reference by permanent key despite an earlier display name. After correcting that publication, preview preserves users, Exercises, muscle assignments, schema revision and the account marker. Migration matches preview for an addition, update, retirement, restoration and unchanged rows. Retry counts every installed key as unchanged. `test_migration_corrects_discover_in_place` verifies one update for multiple changes to one key. Image rollout remains a separate rehearsal.
