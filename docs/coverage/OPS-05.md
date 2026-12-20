# OPS-05

## Current browser evidence

—

## Other evidence and remaining checks

[Rollout drills](../../rehearsals/test_rollout.py) cover failed tag suppression, deliberate retry, migration and readiness rollback to the healthy previous digest, partial SQLite DDL, a persistent hold and separate restore. Recovery on the home host remains manual.

`test_failed_migration_rolls_back_exercises_and_allows_retry` blocks the last reserved ID on SQLite and PostgreSQL. Migration exits unsuccessfully with the key and ID, leaves no new Exercises or muscle links and installs the complete catalog after the conflict is resolved.
