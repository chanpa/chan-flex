# HISTORY-03

## Current browser evidence

`test_session_history_links_summaries_deletion_and_empty_state` starts a second attempt before confirming deletion of the first. The Done row disappears and the former detail returns HTTP 404. The surviving In Progress row opens the second attempt at its distinct URL and logging a set succeeds.

`e2e/test_application_journeys.py::test_filter_session_history_and_return` dismisses the permanent deletion warning and checks the original set note remains visible before returning to the same filtered attempt. Confirmation and former-address rejection are covered by `test_session_history_links_summaries_deletion_and_empty_state`.

## Other evidence and remaining checks

`test_history_totals_keep_saved_cardio_after_replacing_targets_and_archiving` verifies another account cannot delete the Finished Session and owner deletion redirects to history, removes the row and makes the old URL return 404.

`test_manual_supplementary_start_keeps_captured_role` deletes the empty Thursday finish and keeps Wednesday’s start date while removing rest advice. Local checks use SQLite. Live PostgreSQL remains unverified.

`test_interval_across_midnight_and_clock_change` deletes an early finish and checks the previous interval returns. `test_count_sources_partial_and_standalone` deletes the counted effort and checks the deferred suggestion disappears. Both use HTTP.

`test_standalone_progress_across_local_weeks` deletes the final attempt, gets a 404 and sees frequency drop from four to three.
