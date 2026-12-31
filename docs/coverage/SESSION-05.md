# SESSION-05

## Current browser evidence

### Integrated verification (#447)

`test_training_review_propagation` follows shared labels and counts into
early Finish, completed Finish and discard, preserving focus on dismissal.

### Review and Finish (#446)

`test_training_review_propagation` enters Workout notes, changes them in Finish
early, cancels and logs 10 kg × 8. Review and Finish show 80 kg and the draft
survives both cancellations. Focus returns to the header or dock as appropriate.
`test_review_unfinished_exercises_before_finishing` reveals two unfinished
Exercises by keyboard.

### Hold and Cardio timers (#445)

`test_effort_timer_propagation` checks keyboard focus on Keep training,
interrupts Discard timer and finish and returns to stop the same Cardio
timer. `test_mobile_hold_and_cardio` identifies the right side in Finish and
hides Record duration and finish for a hold.

### Session Set controls (#444)

`test_active_workout_logs_set_and_finishes_session` submits a stale
correction after the other tab finishes. The disabled fields show the
final 68 kg × 7 and Final effort. Save and Edit disappear.
`test_finished_session_replaces_stale_correction` shows the report with
6 reps instead of the stale dialog’s 99 and removes the editor.

### Session history and reports (#440)

`test_ui_screenshots_finish` compares the completion report and checks
35:17 elapsed in both themes and widths. After finishing,
`test_mobile_mixed_session_records_repeated_cardio_and_strength` expands
the skipped and recorded results and checks the saved note, 16:00 Cardio
duration, 1.5 km, 0 kcal and 297.5 kg. `test_finished_report` checks
Show all after reopening a report from history.

`test_discover_and_train_with_setup` and `test_tendon_health` choose Finish workout in the dialog and check the Finished Session report. The equipment and strength Workouts show “No results logged”. Knee shows “Finished early” after the saved Wall Sit.

`test_review_waits_for_prior_sets` holds the Log response, the correction response or the correction request. In each case Finish stays disabled until the earlier save resolves, then the review counts three saved results. `test_undo_reopens_final_set_and_keeps_sibling_draft` checks the same guard during Undo.

`test_finish_warns_about_draft_correction` checks the unsaved value warning and that Keep training preserves 100 kg in the editor. `test_review_all_logged` checks the same saved volume in the review and confirmation, three saved results, optional Session notes and no warning. At 320 × 620 it checks the Finish workout label fits on one line and Keep training sits above Finish workout in the dialog.

`test_review_unfinished_exercises_before_finishing` opens Finish early and checks for two unfinished Exercises and the weekly goal warning on an empty session. It expands the list from the keyboard, sees the two remaining Back Squat efforts and returns to training. After a correction and reload, `test_correct_selected_set` checks the single saved result and the warning about skipped work. `test_active_workout_logs_set_and_finishes_session` checks the saved note on the result page.

`test_dashboard_visit` finishes Practice and sees Lift offered with no Active Session until explicitly starting it. Ending a later visit leaves no Active Session.

`test_mobile_hold_and_cardio` checks the paused timer warning and keeps the frozen duration after returning to training and reloading. The running-timer review identifies the right side and hides direct recording. Before discarding that timer, the confirmation shows nine seconds for the corrected left hold.

`test_set_suggestions_validation_finish_and_abandon_paths` finishes with one skipped set. `test_mobile_mixed_session_records_repeated_cardio_and_strength` checks one set, 297.5 kg, 16 minutes of Cardio, 1.5 km and 0 kcal in the confirmation. Keep training preserves a running timer across reload with no recorded duration. Discarding it marks that walk Skipped. A separate attempt records the running duration.

## Other evidence and remaining checks

`test_record_and_finish_requires_one_second_and_preserves_the_result_on_retry` checks that 999 ms returns a conflict with the timer still running and no result, then 1,000 ms and a retry produce one one-second result. `test_finish_timer_choice_targets_the_reviewed_effort_and_retries` rejects the wrong occurrence and preserves the reviewed record or discard and original notes. Integration tests cover both timer-start/Finish commit orders and preservation of finish time. The exact timing boundary is tested over HTTP.

`test_progress_tracks_performed_alternatives_across_plan_edits` finishes with both remembered forms untouched and finds neither Exercise nor a Skipped label in detail. This empty Finish check uses HTTP only.

`test_stale_timer_controls_and_finish_review_after_reselection` starts a new Cycling timer in another tab after switching away and back. Finish in the original tab asks for review of Cycling and accepts Discard timer and finish on the next attempt.

`test_finish_refresh_after_another_tab_times_a_different_option` leaves Outdoor Walking running in another tab. Trying to discard Cycling in the original tab keeps a draft duration visible and warns that refreshing will discard unsaved entries. After choosing Refresh session, the user can review Outdoor Walking and discard its timer to finish.

`test_setup_defaults_resume_switch_and_remember_only_compatible_work` finishes an untouched Barbell default and finds no skipped work. The previous Curl remains remembered. Covered over HTTP.

`test_remember_partial_hold_across_target_edits` counts a right-only result once on finish. Skipping the next remembered option omits it from history and keeps it for the next start. This case has local SQLite coverage. Live PostgreSQL remains unverified.

`test_private_standalone_resume_and_archived_workout_history` finishes with one skipped set and keeps the original private notes through a second Finish.

`test_finish_retry_keeps_the_original_notes_and_finish_time` checks a second Finish preserves the first notes and timestamp.
