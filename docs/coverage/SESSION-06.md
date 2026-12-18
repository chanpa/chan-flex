# SESSION-06

## Current browser evidence

`test_set_suggestions_validation_finish_and_abandon_paths` confirms Abandon from a separate Active Session, then starts another Workout successfully.

## Other evidence and remaining checks

Session correction tests cover the race with Finish.

`test_remembered_occurrence_survives_moves_skips_and_abandonment_until_reset` logs a different option, abandons it and verifies the next start remembers the earlier finished occurrence. The abandon sequence uses HTTP only.
