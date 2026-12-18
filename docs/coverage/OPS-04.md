# OPS-04

## Current browser evidence

—

## Other evidence and remaining checks

[Docker rollout rehearsal](../../rehearsals/test_rollout.py) checks failed pull, changed database, rejection of an empty current schema during migration and readiness, failed backups, recovery before migration, installed image and saved record after upgrade and separate restore on SQLite and PostgreSQL. Real schema changes need a separate rehearsal.
