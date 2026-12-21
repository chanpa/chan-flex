# HISTORY-01

## Current browser evidence

`e2e/test_cardio_plan_progress.py` opens a selected archived Run’s contributing session on phone and desktop. `test_session_history_links_summaries_deletion_and_empty_state` opens an Active Session and a Finished Session from history and follows the empty-history link as a user with no Sessions.

`e2e/test_application_journeys.py::test_filter_session_history_and_return` checks Records filtering and the single matching month count, Finished filtering, case-insensitive Exercise, set note, Workout, local date, no matches and Back restoring search, results and focus on a phone. Chromium comparisons at 390 and 1280 px in both themes show the monthly list and compact cover rows. Status filters include Active and Finished for real unfinished attempts. The study has only finished data. Very large account performance remains unmeasured.

## Other evidence and remaining checks

`test_adoption_retries_preserve_finished_session_and_old_workout` checks the same Program retains two Runs, one earlier session, the original prescription and 320 kg volume after duplicate confirmation.

`test_history_totals_keep_saved_cardio_after_replacing_targets_and_archiving` checks owner-only history and access. Existing simultaneous Active Sessions remain individually addressable. `tests/test_exercise_types.py::test_migration_preserves_existing_programs_and_sessions_on_repeated_upgrade` verifies exact owner/archive/session/prescription/strength-and-cardio-result preservation against the same fixture after each of two upgrades, one initial Run per Program with history, and no duplicates/orphans. Browser upgrade and untrained-Program migration coverage remain pending.

`test_private_standalone_resume_and_archived_workout_history` finds the attempt in Sessions after Library archival and hides it from another account.

HTTP test `test_history_keeps_older_attempts_searchable` checks that the first of 21 attempts remains available by link and note.
