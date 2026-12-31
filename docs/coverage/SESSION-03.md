# SESSION-03

## Current browser evidence

### Integrated verification (#447)

`test_set_control_propagation` follows shared changes into live fields
and cloned corrections, then verifies restoration with Order unchanged.

### Review and Finish (#446)

`test_review_waits_for_prior_sets` holds a Log request or correction across the
last save. Finish stays disabled until all three results contribute 1,682 kg.

### Hold and Cardio timers (#445)

`test_mobile_hold_and_cardio` stops the left side at three seconds, checks
rest stays hidden until logging, then saves 8 seconds with 12 kg. Reload
keeps the side partial and rest active.

### Session Set controls (#444)

`test_active_workout_logs_set_and_finishes_session` holds an accepted
Log, clicks both disabled Log and its delegated action and observes one
POST with Saving still visible. Dropping the reply and typing 70 kg before
Retry restores 62 kg × 11 and Working set. The next Exercise has focus.
`test_adjust_strength_and_rest` verifies that +30s and Skip survive reload.
`test_set_suggestions_validation_finish_and_abandon_paths` rejects −5 kg,
accepts 50 kg on retry and keeps zero distinct from omitted results.

`test_review_all_logged` logs three sets across two Exercises at 390 px. The review shows three sets and hides the editor and queue. Reopening Back Squat allows a correction and returns focus to its Review button. `test_session_history_links_summaries_deletion_and_empty_state` finishes directly from the review after a single set.

`test_late_log_preserves_focus` delays a set save while focus moves to Finish Workout at 1280 px or another Exercise link in Order at 390 px. Enter cannot open Finish until the write completes. The selected control retains focus.

`test_focused_training` checks collapsed notes and one visible editor. `test_retry_after_rejected_log` rejects a log, retries from the primary button and reaches the next Exercise. `test_phone_keeps_next_set_reachable` checks focus and tap area after advancing.

`test_adjust_strength_and_rest` saves the 1.25 kg increment in Training preferences, reloads at 390 px, logs Bench Press and sees Back Squat in the viewport. Extending the rest countdown by 30 seconds and skipping it each survive reload in the same tab.

`test_mobile_hold_and_cardio` reviews stopped seconds before any rest appears, enters 8 seconds and 12 kg, double-clicks the logging action and sees rest, saved values and partial completion after reload.

`test_choice_and_completion_while_drag_and_first_set_replies_wait` runs in desktop Chromium. The final set locks the Exercise immediately while the first set reply waits. Both Edit actions are available after delivery.

`test_set_suggestions_validation_finish_and_abandon_paths` verifies zero remains distinct from omitted values and recovers from rejected negative weight. `test_mobile_mixed_session_records_repeated_cardio_and_strength` saves weight and reps alongside separate Cardio results.

In two tabs, `test_mobile_hold_and_cardio` sees refresh guidance for a stale Complete, reloads without starting rest, dismisses a conflicting seven-second draft and saves eight seconds.

`test_active_workout_logs_set_and_finishes_session` holds the accepted Log response. Repeating Log and its delegated row action leaves Saving visible with one POST. After the response drops, changing 62 kg to 70 and pressing Enter on Retry restores 62 kg, 11 reps and the original note.

`e2e/test_hold_progress.py::test_confirm_resistance_after_three_holds` checks the review at 390 and 1280 px. Logging a hold and saving a zero rating displays 0/10 on finish.

## Other evidence and remaining checks

`test_private_weight_step` checks the 2.5 kg default, invalid input, persistence and account isolation. `test_weight_step_upgrade_preserves_old_writes` checks pre-existing SQLite users, an edit and an insert omitting the new field. On a disposable PostgreSQL 17 database, upgrading a populated schema defaulted the previous user to 2500 grams. Repeating the upgrade preserved a 500 gram edit and a legacy insert received 2500 grams.

`test_choose_from_original_options_after_start_and_finish_without_choosing` switches twice before logging and rejects another switch after the first of three sets. The HTTP check also verifies a discarded set cannot be logged.

`test_separate_hold_prescription` rejects zero, decimal seconds and reps on a hold, then saves the left side independently. Chromium’s `test_separate_plank_correction` checks the 30-second Side Plank editor, left correction to 32 seconds after reload and the missing right side at 390 and 1280 px. Live PostgreSQL and physical phones remain unverified.

`test_private_standalone_resume_and_archived_workout_history` retries a 35 kg set with 50 kg and gets the saved result.
