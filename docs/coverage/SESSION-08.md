# SESSION-08

## Current browser evidence

### Hold and Cardio timers (#445)

`test_effort_timer_propagation` rejects a zero duration, saves two minutes
and 500 m, opens More details in both entry and correction, retries a failed
correction and checks the live and reloaded three-minute result with the
original note. A temporary suffix appears on every measurement after Save
effort, correction and reload. Restoring the template removes the suffix.

`test_use_last_preserves_cardio_timer_and_validates_metres` checks the prior date in New York, hours, minutes, seconds, metres, power, zero calories and notes at 320 px. It retries an invalid minute value and a distance that cannot be recorded exactly. The report shows the new note and 3:06 min/500m. `test_cardio_only_finish_updates_dashboard_and_overview` checks exact rounding ties in live pace and speed.

`test_mobile_mixed_session_records_repeated_cardio_and_strength` checks blank actuals, targets, conditional fields, missed targets, zero calories, average pace (12:00 min/km) and speed (5.0 km/h), repeated efforts and the previous result on a fresh attempt. It reloads and adjusts a stopped duration. In a Cardio-only attempt, Undo restores the manually entered nine minutes. Logging it again clears the running timer and the Finished Session shows nine minutes.

The same test delays the first Cardio reply through a strength save and a second Cardio completion. Focus stays on the first unfinished Exercise when the reply arrives. Both Cardio occurrences keep their accepted positions after a correction and reload.

## Other evidence and remaining checks

`test_cardio_results.py` covers validation, pace and speed, duplicate and delayed saves, Finish races, account isolation and occurrence-specific prior results across skipped attempts. Stopping alone creates no result. `test_manual_completion_clears_only_its_timer_and_invalidates_finish` checks the other timer stays paused, an outdated Finish returns a conflict and the manual 30-second result survives a retry. `e2e/test_exercise_alternatives.py` records only the chosen cardio effort after changing the plan.

`test_mixed_session_cards_keep_each_occurrence_after_choice_and_reorder` checks that the 8 km Cardio target has its own recording form, separate from the pending choice and both strength occurrences. This HTTP test leaves timer interaction to the browser journeys.

`test_progress_tracks_performed_alternatives_across_plan_edits` rejects a late Cardio log after switching, rejects switching after a saved result and preselects the performed Cardio occurrence on the next start. Late requests use HTTP only.

`test_progress_tracks_performed_alternatives_across_plan_edits` switches from Cycling to Walking and back. The discarded Cycling form cannot save or edit the new result. A correction from the resumed selection appears in history. This replay uses HTTP only.

`test_previous_cardio_result_is_per_occurrence_and_skips_empty_attempts` checks separate earlier results after a skipped attempt from Library and from a Program.
