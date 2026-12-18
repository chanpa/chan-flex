# OPS-02

## Current browser evidence

—

## Other evidence and remaining checks

`tests/test_server_setup.py` verifies refusal before shutdown and during transfer for both databases, their `-wal`, `-shm` and `-journal` files and the account marker, preservation of late files and recovery bytes on retry, no Compose startup with an active writer or missing accounts, and an independent recovery copy including committed WAL data. The [cutover rehearsal](../../scripts/rehearse-cutover.sh) covers missing and empty storage, rollback, a competing marker after preflight, recovery checksum on retry, SQLite and PostgreSQL migration, production Host and Google redirect. Local disposable SQLite checks for #160 passed account verification and HTTP checks for an Active Session at 42.5 kg × 7 and a Finished Session totaling 400 kg. The full Compose rehearsal and real systemd checks remain pending for this change. Operator confirmation on #94 (2026-12-14) closed checkout fallback on all supported hosts. See [recovery guidance](../deployment.md), [manual upgrades](../rollout.md) and Compose logs.
