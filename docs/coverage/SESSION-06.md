# SESSION-06

## Current browser evidence

`test_dashboard_visit` abandons Day 4 after resuming, retries it at a different session URL and sees only Day 4 move to Upcoming after a qualifying finish.

`test_set_suggestions_validation_finish_and_abandon_paths` confirms Abandon from a separate Active Session, then starts another Workout successfully.

## Other evidence and remaining checks

Session correction tests cover the race with Finish.

`test_remembered_occurrence_survives_moves_skips_and_abandonment_until_reset` logs a different option, abandons it and verifies the next start remembers the earlier finished occurrence. The abandon sequence uses HTTP only.

`test_mixed_order_retains_completed_positions_and_abandon_discards_results` abandons a Library attempt and sees no previous Cardio result on restart.

Night Shift #374. `test_dashboard_trains_across_two_programs` confirms Abandon, checks the Sessions return URL and verifies Dashboard has no active attempt and the previous next Workout is still offered at both widths. `test_set_suggestions_validation_finish_and_abandon_paths` checks a new start after discarding.
