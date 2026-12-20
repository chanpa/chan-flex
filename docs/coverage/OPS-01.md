# OPS-01

## Current browser evidence

—

## Other evidence and remaining checks

`test_production_auth_defaults_to_google` checks the callback, Secure cookie and host restriction. `test_health_checks_use_each_apps_database` checks distinct disposable SQLite files. `test_invalid_production_config_aborts_before_init` checks refusal before storage creation with no secrets in output. `tests/test_server_setup.py::test_clean_install_still_refuses_existing_database` checks that clean setup leaves existing bytes intact without invoking Docker. `tests/test_runtime.py` checks configuration, missing storage and explicit initialization. `scripts/smoke-docker.sh` checks non-root Compose startup, database readiness, Google redirect, CSS and a saved user after replacement and restart. See the [isolated daemon restart](../story-coverage.md#isolated-release-evidence) and [host rehearsal](../docker.md). Live Google callback and physical host reboot remain manual.

`test_runtime_provisions_official_exercises` runs production initialization on fresh SQLite and PostgreSQL databases, checks committed catalog output and that every active key appears once with no personal Programs, then checks startup, readiness and health leave a missing Exercise absent. The image smoke test checks the packaged catalog before following. Docker execution remains a CI check.
