# SESSION-06

## Current browser evidence

### Review and Finish (#446)

`test_discard_waits_for_saved_count` holds the server response after logging
set 1 of 2 or undoing it. Discard workout stays disabled in Workout options
until the response arrives. The warning then shows two saved results after
Log or one after Undo, including the previous Exercise.

`test_training_review_propagation` checks one saved result in the warning. Keep
training restores focus to Workout options. Finish still shows 80 kg and Steady
tempo. Only the subsequent explicit discard navigates away.

`test_dashboard_visit` discards Practice at placement 4 after resuming, retries it at a different session URL and sees one placement move to Upcoming after a qualifying finish.

`test_set_suggestions_validation_finish_and_abandon_paths` opens Workout options, chooses Discard workout, confirms and returns to Sessions before starting a different Workout. At 390 and 1280 px, `test_dashboard_trains_across_two_programs` checks Dashboard has no active attempt and still suggests the previous Next Workout.

## Other evidence and remaining checks

`test_abandon_waiting_for_finish_preserves_finished_history` checks that a delayed discard returns HTTP 409 after Finish and leaves the original set and Session notes readable.

`test_remembered_occurrence_survives_moves_skips_and_abandonment_until_reset` logs a different option, abandons it and verifies the next start remembers the earlier finished occurrence. The abandon sequence uses HTTP only.

`test_mixed_order_retains_completed_positions_and_abandon_discards_results` discards a Library attempt and sees no previous Cardio result on restart.
