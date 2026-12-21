# SESSION-08

## Current browser evidence

`test_mobile_mixed_session_records_repeated_cardio_and_strength` checks blank actuals, targets, conditional fields, missed targets, zero calories, average pace (12:00 min/km) and speed (5.0 km/h), repeated efforts and the previous result on a fresh attempt. It reloads and adjusts a stopped duration. A separate cardio-only attempt completes manually while timing, reloads without a running timer and totals the entered nine minutes.

## Other evidence and remaining checks

`test_cardio_results.py` covers validation, pace and speed, duplicate and delayed saves, Finish races, account isolation and occurrence-specific prior results across skipped attempts. Stopping alone creates no result. `test_manual_completion_clears_only_its_timer_and_invalidates_finish` checks the other timer stays paused, an outdated Finish returns a conflict and the manual 30-second result survives a retry. `e2e/test_exercise_alternatives.py` records only the chosen cardio effort after changing the plan.

`test_mixed_session_cards_keep_each_occurrence_after_choice_and_reorder` checks that the 8 km Cardio target has its own recording form, separate from the pending choice and both strength occurrences. This HTTP test leaves timer interaction to the browser journeys.

`test_mobile_mixed_session_records_repeated_cardio_and_strength` holds the first Cardio reply through a strength save and a second Cardio completion. The second Edit result button retains focus. Both Cardio occurrences keep their accepted positions after the late reply, a correction and reload. The delayed drag with a choice is covered separately on desktop in SESSION-07.

`test_progress_tracks_performed_alternatives_across_plan_edits` rejects a late Cardio log after switching, rejects switching after a saved result and preselects the performed Cardio occurrence on the next start. Late requests use HTTP only.

`test_progress_tracks_performed_alternatives_across_plan_edits` switches from Cycling to Walking and back. The discarded Cycling form cannot save or edit the new result. A correction from the resumed selection appears in history. This replay uses HTTP only.

`test_previous_cardio_result_is_per_occurrence_and_skips_empty_attempts` checks separate earlier results after a skipped attempt from Library and from a Program.
