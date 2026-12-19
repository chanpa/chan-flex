# Keep supplementary training independent of regular progression

Design decision, pending implementation. This amends the start rule in [ADR 0006](0006-preserve-program-runs.md).

Finishing a Supplementary Workout before a planned training block could otherwise consume part of its first week. In a Program with Regular Workouts, only a Regular Workout establishes the Program start date, advances the Workout sequence or sets the recommended return date. A Program consisting entirely of Supplementary Workouts uses its first Finished Session to establish the start date so it can still have a Program Run.

The establishing session's start date remains provisional until finish and stays fixed even if that session is deleted. Earlier supplementary activity remains in training history.

## Scheduling consequences

An empty Finished Session can establish a date under the rule above, but only a Qualifying Session counts toward training frequency or a completion-based schedule. This keeps a partial effort meaningful and prevents an empty log from postponing a suggestion.

Elapsed intervals run from actual completion, including early or late completion. Pausing hides suggestions while calendar time continues to pass. Missed intervals never accumulate. Fixed weekdays retain their calendar position. Snoozing or skipping a suggestion creates no session.

## History and ownership

Existing Workouts start as Regular Workouts. Preserve each session's classification as it was when training began. Changing a Workout's classification affects future sessions only. Otherwise a planning edit could retroactively change rest advice and cross-Program counts.

A Supplementary schedule belongs to the Workout placement across Program Runs. Starting another Run retains counts, intervals, skipped occurrences, snoozes and preferred placement unless explicitly reset. A fresh personal copy starts with fresh state. Deleting a session recalculates suggestions from retained qualifying history without moving an established Program start date.

Following a publication copies its recommended rule and placement. Keep personal links, dates, overrides and history private. When adopting a revision, preserve custom schedules for corresponding Workouts by default and offer an explicit return to published recommendations. This extends [ADR 0005](0005-copy-programs-when-following.md) and leaves regular weekday assignments subject to their existing review.

Match Supplementary placements by publication key even when several share a Library source. For older copies without keys, require a unique match across the copied, personal and incoming plans. Review each matched override against its new recommendation. Validate the selected keys and the reviewed revision again before replacing the plan in one transaction. Only selected overrides restart from the recommendation. An unchanged non-custom rule keeps its state, while a change from optional-only to mixed training also changes the default count scope.
