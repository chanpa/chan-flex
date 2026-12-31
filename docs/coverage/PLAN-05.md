# PLAN-05

## Current browser evidence

### Workout details and next targets (#437)

`test_edit_independent_draft` checks an Active Session prevents a draft save.
`test_archive_conflict_and_independent_restore_preserve_history` resumes a
blocking Session and reopens a 62 kg result after archive and restoration.
`test_workout_propagation` checks the archive control beside placement removal
and on the Library source.

### Program details and Runs (#436)

`test_past_programs` cancels archive, stop and completion with focus
return, confirms each, checks separate archive groups and reopens the
historical Session. `test_archive_conflict_and_independent_restore_preserve_history`
covers a conflicting Active Session and a separately archived Workout.

`test_active_program_offers_resume_before_changing_availability` checks every conflicting action on Program and Workout details, including the two actions inside Program runs. No change is submitted. The same test checks Pause on Dashboard and Current at 320, 390 and 1280 px.

`test_archive_conflict_and_independent_restore_preserve_history` follows Resume workout from the availability dialog to the exact Active Session. After finishing it confirms Archive workout separately. `test_remove_supplementary_workout` confirms Remove from program and verifies the standalone copy in Library.

Library collections (#363) — `test_all_library_views_keep_search_and_fit` verifies legacy archive URLs keep the search term.

`test_supplementary_workout_settings` verifies that Remove from Program and Archive Workout both appear below the Exercise editor at 390px and 1280px, away from Start.

On a phone, `test_remove_supplementary_workout` accepts the removal prompt,
waits for the empty Program to load, checks that the Workout is absent and
finds its link in Library.

`test_official_program_discovery_from_programs` checks Programs stays active when Archived opens `/programs/archived` on phone and desktop.

`test_past_programs` cancels Archive program and Stop following, checks focus returns to the initiating control, then confirms each. It checks the archive explanation, original and catalog groups, known outcomes and legacy Archived at 390 and 1280 px. `test_pause_resume_current_programs` checks retained follow identity and absence from Saved and the Programs archive. `test_archive_conflict_and_independent_restore_preserve_history` starts a Workout, confirms Program archiving is blocked, finishes the Session, archives the Program and verifies the Finished Session remains readable.

For #373, `test_remove_supplementary_workout` removes the unnumbered placement and finds it in Library. `test_past_programs` checks the archive explanation, stop and completion outcomes and retained session.

## Other evidence and remaining checks

For #373, `test_remove_to_library` rejects removal during an Active Session, then keeps history after removal. `test_start_and_archive_respect_commit_order` checks both sides of the archive race. `test_visible_workout_numbers_and_roles` checks consecutive numbers around archive and restore.

`test_workout_archive_keeps_finished_session_readable` checks that retiring a Workout preserves its historical results.

`test_pause_guards_only_affected_training_and_keeps_rotation` checks through HTTP that an Active Session blocks pausing its own Program but allows pausing another Program.

`test_restore_keeps_settings_saved_before_archive` races each edit against archive in both orders with separate SQLite sessions. Edits saved first survive restore. Archive first blocks edits, including invalid submissions, with 404. PostgreSQL races remain untested. `test_dashboard_skips_archives_and_resets_the_suggestion_on_restore` verifies skipping archived positions, starting a restored Run at the first trainable Workout, and retaining old history. Plan archive tests cover archive/start races and Workout archive conflicts. `test_history_totals_keep_saved_cardio_after_replacing_targets_and_archiving` replaces a target and archives the Workout, then verifies original targets, units, actuals and totals. Upgrade preservation of archive flags and privacy awaits migration fixture coverage. `test_archive_conflict_and_failed_commit_keep_run_open` checks both archive targets after an Active Session conflict and an interrupted commit. Fresh SQLite reads after lost redirects show only Program archive closes the Run. PostgreSQL failure injection remains untested.

`test_old_stop_cannot_end_next_run` checks through HTTP that an Official copy rejects the original-only Stop endpoint, moves to the Programs archive on archive and returns to Current on restore. Old forms return 409 and leave the current completion URL unchanged for both origins. `test_program_restore_keeps_independent_workout_archive` checks that an Active Session blocks archive, Current still shows the Program, and finishing allows the retry.

`test_library_workout_is_private_and_restores_with_edits` checks archive filtering and the breadcrumb back to archived Workouts. `test_save_and_copy_workout_preserves_order_targets_and_private_edits` verifies an archived source cannot be copied and existing placements keep their prescriptions.

`test_optional_run_activity_and_access` rejects starts and role edits after archive and preserves the Finished Session. Local checks use SQLite. Live PostgreSQL remains unverified.

`test_oldest_first_manual_archive_and_no_invented_history` and `test_fixed_dates_actions_and_restart` verify hidden reminders and rejected edits on archived Workouts and Programs through HTTP. Browser checks cover active reminders only.

`test_private_standalone_resume_and_archived_workout_history` blocks Library archival during training, preserves the finished record and rejects another start after archival. `test_count_sources_partial_and_standalone` checks an archived Library Workout offers Restore and hides both independent and Supplementary copy starts.

`test_remove_to_library` verifies that removal blocks an active session, clears weekday scheduling, keeps the prescription in Library and the completed session in history and Program progress, and leaves the Program archive empty. `test_remove_scheduled_supplementary` checks that the reminder and role are cleared without archiving.
