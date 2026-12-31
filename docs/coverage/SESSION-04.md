# SESSION-04

## Current browser evidence

### Review and Finish (#446)

`test_finish_warns_about_draft_correction` keeps the saved 682 kg total, warns
about the unsaved value and returns to a 100 kg draft. `test_review_all_logged`
checks keyboard focus after correction and the same volume in Finish.

### Hold and Cardio timers (#445)

`test_effort_timer_propagation` opens the saved two-minute Rowing result with
500 m and Warmup. A failed correction keeps three minutes and the distance,
focuses Retry changes and accepts Enter. The same values and note survive
reload.

### Session Set controls (#444)

`test_retry_last_result_correction` aborts a dialog edit, checks all
three fields remain editable and presses Enter on focused Retry changes.
After reload the editor shows 70 kg, 9 reps and Slow descent.
`test_active_workout_logs_set_and_finishes_session` covers both an abort
and HTTP 500 inline, keeping 65 kg × 9 and Slow descent, then 67 kg × 8
and Paused through keyboard retry.

`test_review_all_logged` minimizes and resumes from Dashboard, checks the same saved result and Undo, then opens the correction. `test_undo_reopens_final_set_and_keeps_sibling_draft` undoes the last set after reload. `test_separate_plank_correction` checks the saved side after reload. That test and `test_mobile_mixed_session_records_repeated_cardio_and_strength` verify a correction still cancels Undo on the next visit.

`test_undo_rejects_late_rating_after_logging_again` holds a rating request until after Undo and a replacement set, then verifies that a reload keeps the new result clear of the stale rating.

`test_review_waits_for_prior_sets` delays a log or an edit on either side of the write. The review waits for the 1,682 kg total and offers Undo only if the last accepted write was a new log.

`test_review_rating_keyboard_and_retry` clears an unsaved draft, reopens with Escape and Enter, changes the rating with arrow keys and retries after a failed rating without repeating the accepted result edit. `test_finished_session_replaces_stale_correction` checks the draft rating warning and the read-only report when Finish wins in another tab.

`test_undo_reopens_final_set_and_keeps_sibling_draft` undoes a 14-rep set, logs it again and finds the 11-rep draft intact. Undo from the review reopens the last set without a rest countdown. After reload the first set remains complete.

`test_mobile_mixed_session_records_repeated_cardio_and_strength` corrects a 12-minute result to ten minutes and checks the 10:00 min/km pace after reload. In a Cardio-only Session it undoes a nine-minute result, logs the restored duration again, corrects the result to 9:30 and checks the updated summary after reload.

`test_correct_selected_set` selects the second set, logs it, returns through its completed button and checks the correction to 13 reps after reload.

`test_active_workout_logs_set_and_finishes_session` keeps typed weight, reps and notes through a connection failure and HTTP 500. Each time Retry receives focus and Enter saves the correction. After Finish in another tab the stale editor reports the conflict, restores 68 kg, 7 reps and the final note, disables all fields and hides the action.

`test_mobile_hold_and_cardio` corrects a saved side from 8 to 9 seconds and reloads with the original rest countdown still in progress.

## Other evidence and remaining checks

`test_edit_preserves_completion_time_and_survives_log_retry` repeats the
original 42.5 kg × 8 submission after a correction. The HTTP response
keeps both corrected zeros, Corrected and the original completion time.

The [rollback rehearsal](../night-shift/rollback.md#recovery-after-388) checks legacy and replacement sets across the schema change with both SQLite and PostgreSQL. Only a new log qualifies for Undo.

`test_undo_prevents_a_late_rating_from_replacing_the_new_cardio_rating` checks that a delayed rating for an undone Cardio selection cannot overwrite the rating after re-logging.

`test_undo_reopens_only_the_latest_set_and_rejects_delayed_retries` logs two sets at the same instant, accepts Undo only for the second and rejects retries against the old set. `test_undo_expires_after_any_correction` and `test_finish_prevents_undo_of_a_fresh_log` check that a correction or Finish blocks a stale Undo. `test_undo_cardio_restores_order_and_expires_the_old_selection` checks the restored position and rejects stale Cardio requests. `test_concurrent_cardio_edit_prevents_stale_undo` checks the edit wins.

`test_undo_keeps_rating_only_while_an_effort_remains` checks whole sets and separate sides. `test_undo_cardio_clears_only_the_undone_occurrences_rating` removes the second rating and preserves the first at 0/10. `test_undo_upgrade_leaves_existing_sessions_ineligible` checks existing SQLite sessions start without an undoable result and a repeated upgrade retains a new one.

Strength and cardio integration tests check original completion time, delayed Log retries after correction, and both commit orders against Finish.

`test_choose_from_original_options_after_start_and_finish_without_choosing` submits an obsolete switch and gets 409, then switches back and receives 404 for the original set URL. The delayed requests are simulated over HTTP.

`test_separate_hold_prescription` corrects 25 to 33 seconds with the same completion time and retries the original log without undoing the edit. Chromium’s `test_separate_plank_correction` checks the 30-second Side Plank editor, left correction to 32 seconds after reload and the missing right side at 390 and 1280 px. Live PostgreSQL and physical phones remain unverified.

`test_private_cardio_rating` checks correction from 10 through a cleared value to zero, rejects invalid ratings and blocks changes after finish. Clearing has ASGI coverage only.

`test_cardio_duplicate_save_and_delayed_retry_preserve_correction` checks that the original save cannot overwrite a correction in either a Program or Library session.
