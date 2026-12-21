# SESSION-05

## Current browser evidence

`test_review_all_logged` completes both Exercises and opens the session notes from Review and finish. The current Exercise stays available for corrections.

`test_dashboard_visit` finishes Practice and sees Lift offered with no Active Session until explicitly starting it. Ending a later visit leaves no Active Session.

`test_mobile_hold_and_cardio` identifies the running right side at Finish, hides direct recording, returns to training and later discards the timer with one corrected left result.

`test_set_suggestions_validation_finish_and_abandon_paths` finishes with one skipped set. `test_mobile_mixed_session_records_repeated_cardio_and_strength` chooses Keep training and reloads to a running timer with blank duration and no result. Discard shows Skipped and excludes that walk from totals. A separate attempt records the running duration.

## Other evidence and remaining checks

`test_record_and_finish_requires_one_second_and_preserves_the_result_on_retry` checks that 999 ms returns a conflict with the timer still running and no result, then 1,000 ms and a retry produce one one-second result. `test_finish_timer_choice_targets_the_reviewed_effort_and_retries` rejects the wrong occurrence and preserves the reviewed record or discard and original notes. Integration tests cover both timer-start/Finish commit orders and preservation of finish time. The exact timing boundary is tested over HTTP.

`test_progress_tracks_performed_alternatives_across_plan_edits` finishes with both remembered forms untouched and finds neither Exercise nor a Skipped label in detail. This empty Finish check uses HTTP only.

`test_stale_timer_controls_and_finish_review_after_reselection` starts a new Cycling timer in another tab after switching away and back. Finish in the original tab asks for review of Cycling and accepts Discard timer and finish on the next attempt.

`test_finish_refresh_after_another_tab_times_a_different_option` leaves Outdoor Walking running in another tab. Trying to discard Cycling in the original tab keeps a draft duration visible and warns that refreshing will discard unsaved entries. After choosing Refresh session, the user can review Outdoor Walking and discard its timer to finish.

`test_setup_defaults_resume_switch_and_remember_only_compatible_work` finishes an untouched Barbell default and finds no skipped work. The previous Curl remains remembered. Covered over HTTP.

`test_remember_partial_hold_across_target_edits` counts a right-only result once on finish. Skipping the next remembered option omits it from history and keeps it for the next start. This case has local SQLite coverage. Live PostgreSQL remains unverified.

`test_private_standalone_resume_and_archived_workout_history` finishes with one skipped set and keeps the original private notes through a second Finish.

Night Shift #374. `test_review_unfinished_exercises_before_finishing` checks that the confirmation names two remaining Back Squat efforts, explains retention and allows cancellation. `test_active_workout_logs_set_and_finishes_session` checks the note on the result page. `test_mobile_mixed_session_records_repeated_cardio_and_strength` checks timer review, returning to training, discard and record branches.
