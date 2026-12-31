# HISTORY-01

## Current browser evidence

### Integrated verification (#447)

`test_session_row_propagation` follows the shared title and shadow
through Sessions, Dashboard and Progress while the Active Session retains Resume.

### Review and Finish (#446)

`test_dashboard_visit` checks the Sessions breadcrumb on the reloaded Practice
report and links to both completed attempts from Recent Sessions and the selected
training day.

### Session history and reports (#440)

`test_session_filters_and_later_record` combines Independent with a Program
query (no rows) and the standalone name (one matching attempt). In
`test_filter_session_history_and_return`, Records shows a positive count.
Clear filters selects All, clears search and returns keyboard focus there.
`test_session_history_shows_more_with_program_search` checks the restored
Finished selection, Program query, 20 matches, last-row focus and scroll
position within three pixels of the original.

### Collection headings (#455)

`test_collection_heading_keyboard` tabs to Progress with visible focus
and presses Enter to reach /progress on phone and desktop at 150% text.
`test_filter_session_history_and_return` checks the history return path.
`test_session_history_shows_more_with_program_search` restores search,
expanded rows and the selected attempt after Back to Sessions.

`test_session_filters_and_later_record` checks the Programs, Independent, Cardio and Active filters against a mixed history. It checks that 1 hour, 11 minutes and 50 seconds appears as 1h 12m on the matching row.

`test_session_history_shows_more_with_program_search` filters by Program name and Finished at 390 px. The first 16 rows include a month with 18 matches. Show more reports four remaining sessions, reveals all 20 matches and focuses the first new row. Back to Sessions restores the search, expanded results and focus on the last attempt. Changing the search resets the limit.

`test_detail_headers_match_their_collections` opens a Finished Session from filtered history at 320, 390, 781 and 1280 px. It checks `/ Sessions / Browser Test Workout` above the Sessions title and follows the Sessions breadcrumb to an empty search with All selected.

`test_dashboard_visit` reloads the first Finished Session in a paired visit and checks that `/ Sessions / Practice` precedes the remaining Workout guidance. In Chromium at 320 px, the Back link also returned to Dashboard, the original Library Workout and the selected Progress date.

`test_session_history_links_summaries_deletion_and_empty_state` resumes training from In Progress and reopens the summary from Done. On a separate account it checks search, Records and No sessions yet, then follows Go to Library to `/programs` and verifies Current is selected. `test_cardio_workout_and_program_progress_filters_and_drills_into_session` opens a selected archived Run’s contributing session on phone and desktop.

`e2e/test_application_journeys.py::test_filter_session_history_and_return` checks Records filtering and the single matching month count, Finished filtering, case-insensitive Exercise, set note, Workout, local date, no matches and Back restoring search, results and focus on a phone.

## Other evidence and remaining checks

Very large account performance remains unmeasured.

`test_adoption_retries_preserve_finished_session_and_old_workout` checks the same Program retains two Runs, one earlier session, the original prescription and 320 kg volume after duplicate confirmation.

`test_history_totals_keep_saved_cardio_after_replacing_targets_and_archiving` checks owner-only history and access. Existing simultaneous Active Sessions remain individually addressable. `tests/test_exercise_types.py::test_migration_preserves_existing_programs_and_sessions_on_repeated_upgrade` verifies exact owner/archive/session/prescription/strength-and-cardio-result preservation against the same fixture after each of two upgrades, one initial Run per Program with history, and no duplicates/orphans. Browser upgrade and untrained-Program migration coverage remain pending.

`test_private_standalone_resume_and_archived_workout_history` finds the attempt in Sessions after Library archival and hides it from another account.

HTTP test `test_history_keeps_older_attempts_searchable` checks that the first of 21 attempts remains available by link and note.
