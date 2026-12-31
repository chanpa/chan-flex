# PLAN-06

## Current browser evidence

### Workout details and next targets (#437)

`test_archive_conflict_and_independent_restore_preserve_history` checks that
an archived Workout has no start action, stays archived after Program restore
and leaves history available. `test_workout_propagation` checks the last
Session summary on a current Workout.

### Program details and Runs (#436)

`test_past_programs` checks the previous Run date, count and Progress
selection on restart. Both Keep and Adopt announce saving and block
resubmission. `test_program_propagation` compares the fetched archived
placement to the expanded list and checks collapse and reopen.

Library collections (#363) — `test_all_library_views_keep_search_and_fit` checks the Program and Workout archive destinations on a short phone.

`test_archive_conflict_and_independent_restore_preserve_history` follows Programs and Archived to restore a Program while its independently archived Workout remains archived.

`test_past_programs` opens Run 1 from the cover, cancels and then confirms Complete run. It checks the completion actions sit below the message and Run again preserves the completed Run in the list beneath Run 2, at phone and desktop widths. `test_community_revision_withdraw_and_republish_on_phone_and_desktop` checks cancellation, keeping private edits on Run again, then confirmed adoption on restoration. `test_past_programs` exercises all completion choices and reopens prior history after restoration. Archive browser journeys browse and restore Programs and Workouts; `test_archive_conflict_and_independent_restore_preserve_history` verifies a separately archived Workout stays archived after its Program is restored. `test_community_revision_withdraw_and_republish_on_phone_and_desktop` shows the saved name and Workout note as private edits on restart and Monday · Day One after Cancel.

For #373, `test_past_programs` restores the edited copy, opens the earlier Run in Progress and restarts a completed Program after explicit adoption. `test_restore_one_recommendation` checks the retained and reset reminders independently.

## Other evidence and remaining checks

### Workout details and next targets (#437)

`test_library_workout_is_private_and_restores_with_edits` checks the archived
return path, restored name and notes, lack of a start action on an empty
Workout and cross-account denial. The Chromium comparison does not restore an
archived Workout with history.

`test_program_restore_keeps_independent_workout_archive` checks restoration leaves a separately retired Workout archived.

`test_program_restore_keeps_independent_workout_archive` checks the archived placement links back to the Program’s Archived Workouts.

`test_program_restore_keeps_independent_workout_archive` checks the old Archived Workouts link redirects to the Program’s /workouts/archived path and an independently archived Workout remains listed there after restoring the Program.

`test_followed_revision_comparison_survives_skipped_updates_and_withdrawal` checks additions, removals, stale review and withdrawal. `tests/test_run_outcomes.py` covers the 14-day boundary, indefinite continuation, paused endings and repeated restarts.

`test_old_catalog_preview_cannot_restore_a_later_run` submits the original Official and Community restore forms after another archive with the publication unchanged. Both return 409 and leave the copy archived until a fresh preview restores it. `test_restart_review_cannot_apply_to_a_later_run` rejects both earlier actions and an earlier Adopt token while revision 2 stays published. `test_review_rechecks_schedule_before_adoption` changes only the schedule on another connection and checks that the same Run needs a new review showing both replacement days. `test_failed_adoption_preserves_plan_and_allows_exact_retry` checks that an unavailable Exercise leaves both original Workout IDs, assignments, revision and sole ended Run intact on a separate SQLite connection. `test_restart_preserves_a_closed_run_without_an_end_date` covers a legacy archive. `test_preview_restores_the_selected_archived_copy` checks that the older of two Official or Community copies retains its own notes, Monday assignment and readable Finished Session after repeated restoration. `test_preview_restore_requires_a_personal_copy_of_the_visible_listing` checks another account and another listing are excluded and rejected. Withdrawal blocks preview actions but leaves the copy restorable from the Programs archive. These rejection paths have HTTP coverage only. Upgrade preservation of archived Programs awaits migration fixture coverage. `test_missing_revision_keeps_adoption_comparison_available` checks both screens mark missing history and restart still compares the current plan with the latest publication. `test_partial_revision_distinguishes_empty_workouts_from_missing_goals` checks a known empty sequence permits additions while absent goals and rest days stay unknown. `test_partial_revision_distinguishes_blank_and_missing_plan_values` checks both screens keep a saved blank description and mark missing rest days unavailable even when the new recommendation is blank. `test_partial_revision_uses_saved_plan_details` checks restart leaves unchanged details out of private edits and both reviews leave the saved history intact. These history gaps have HTTP coverage only. `test_cardio_choices_match_across_previews_and_follow` compares the revision and restart lines for three removed options, including the Swimming alternative with no saved distance unit. `test_editing_followed_walk_adds_only_new_target_units` checks the restart comparison matches the published changes after adding targets to Outdoor Walking. `test_review_rechecks_schedule_before_adoption` runs normal request cleanup after the rendered 409 and checks the same closed Run and revised schedule. `test_failed_adoption_preserves_plan_and_allows_exact_retry` checks both an exception during replacement and failure at commit. `test_unavailable_adoption_leaves_personal_restart_eligible` confirms a failed Keep preserves the archive and a lost redirect leaves one open Run. These fresh reads use SQLite only.

`test_old_stop_cannot_end_next_run` reloads the form after two archive/restore cycles for both originals and Official copies and two stop/follow cycles for originals. It checks each new Run has its own completion URL and submitting the previous Stop returns 409 without changing that URL. `test_concurrent_completion_blocks_start` and `test_concurrent_start_blocks_completion` race independent connections in both commit orders. The losing write returns 409. These stale forms and races have HTTP coverage only.

`test_program_restore_keeps_independent_workout_archive` reloads both Workout lists after a blocked archive, Finish, retry and restore. The previously available Workout returns to planning. The independently archived Workout still rejects starts until explicitly restored.

`test_official_upgrade_review_preserves_history` verifies separate published and private changes, the Monday warning, retention on Keep, removal on adoption, and rejection after either a publication or private plan edit. SQLite HTTP coverage includes preview restore and direct restart. At 390 and 1280 px, `test_past_programs` restores a revision 1 Official copy with Keep my plan, checks its edited name and earlier Session, then restarts another copy after the replacement warning and verifies adoption restores the published name.

`test_restart_and_adoption_keep_reviewed_alternatives_and_records` exercises both sources. A change to an alternative’s Exercise type rejects adoption and preserves the original Workout. After adoption a 45 kg set beats the prior 40 kg best while history keeps the earlier name. `test_finished_session_keeps_name_and_progress_after_rename` checks the previous label in history and the performance under the new label in Progress.

`test_review_shows_changed_alternative_requirements` checks that the preview, restart review and adoption comparison show an alternative changing from unknown requirements to an adjustable bench even when its Exercise revision stays the same. It also checks a description-only edit appears in the review.

`test_library_workout_is_private_and_restores_with_edits` restores the edited name and notes. `test_saved_workout_restores_equipment_and_refuses_foreign_copy` restores the original equipment and denies another account access to copy, save, review and adoption.

`test_official_timed_plank_and_two_sides` compares the old 20-second prescription with 45 seconds, Left and 5 kg on restore. This case has local SQLite coverage. Live PostgreSQL remains unverified.

`test_optional_run_activity_and_access` restores an optional plan without a Next Workout. `test_follow_and_adopt_preserve_repeated_exercise_and_alternative` shows the role change during review and applies it on adoption. Local checks use SQLite. Live PostgreSQL remains unverified.

`test_restart_review_identifies_supplementary_workouts` checks that the Community preview, published changes and personal adoption comparison label added, removed and renamed Supplementary Workouts. After adoption it reloads the copy to verify the new name appears under Supplementary Workouts and the removed name is gone. These labels have SQLite HTTP coverage only.

`test_fixed_dates_actions_and_restart` restores a snoozed placement and checks its preferred placement. `test_review_supplementary_defaults` checks old and new rules and both adoption choices on a second account. These comparisons use HTTP.

`test_manual_placement_preview_and_review` compares Before and After for a manual recommendation. `test_review_supplementary_defaults` follows a pre-schedule Barbell Bench Press with a dumbbell alternative, verifies retaining or resetting a private date when copying reorders both equipment lists, and prevents transfer to ambiguous duplicates. Both use HTTP.

`test_restore_one_of_two_placements` rejects an unreviewed choice and stale revision, retries after a failed commit with both private rules intact, then resets only one date. `test_restore_one_recommendation` reopens both placements after confirming on a phone and checks their intervals and first dates. These checks use SQLite. PostgreSQL remains unverified locally.

For #369, `test_recovered_history_requires_fresh_adoption_review` restores missing history between review and confirmation. HTTP 409 shows the recovered comparison and the copy stays archived. `test_adoption_retries_preserve_finished_session_and_old_workout` checks a stale schedule and preserved history after retry. These request checks used SQLite.
