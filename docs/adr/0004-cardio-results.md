# Record cardio results independently of strength sets

Accepted on 2026-12-14.

Representing a cardio effort as a numbered set would inflate set counts and make strength totals misleading. Each occurrence of a Cardio Exercise in a Workout Session can have one Cardio result. A saved positive duration completes that occurrence regardless of target achievement. A running timer alone does not establish completion.

## Session history

Extend [ADR 0002](0002-preserve-workout-prescriptions.md) to preserve each occurrence’s type, applicable measurements and prescribed targets with their units at session start. Compare original targets across attempts, including changes to incline or distance. Keep unknown historical values unknown. Apply [ADR 0001](0001-preserve-workout-session-history.md) to cardio saves, retries, corrections, finishing and retention. Editing an active result preserves its completion time and order.

## Progress

A Finished Session qualifies for frequency and streaks with either a completed strength set or a Cardio result. A mixed session counts once. Keep elapsed session time independent of summed cardio durations. Only strength sets contribute to set counts, reps and training volume.

Aggregate repeated occurrences for session charts while retaining individual results for records. Two separate 15-minute walks give a 30-minute point on the duration chart without establishing a 30-minute continuous effort.
