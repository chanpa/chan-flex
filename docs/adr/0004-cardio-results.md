# Record cardio results independently of strength sets

Accepted on 2026-12-14.

Representing a cardio effort as a numbered set would inflate set counts and make strength totals misleading. Each occurrence of a Cardio Exercise in a Workout Session can have one Cardio result. A saved positive duration completes that occurrence regardless of target achievement. A running timer alone does not establish completion.

## Session history

Extend [ADR 0002](0002-preserve-workout-prescriptions.md) to preserve each occurrence’s type, applicable measurements and prescribed targets with their units at session start. Compare original targets across attempts, including changes to incline or distance. Keep unknown historical values unknown. Apply [ADR 0001](0001-preserve-workout-session-history.md) to cardio saves, retries, corrections, finishing and retention. Editing an active result preserves its completion time and order.

The ordered session prescription uses the Workout Exercise ID as the occurrence key. The start operation saves `exercise_type`, `activity_type`, `supported_measurements`, `measurement_units`, `targets` and `notes` alongside Exercise identity, position and the existing strength targets. `targets` is a mapping from measurement name to number: duration is stored in integer seconds and distance in the captured unit (`km` or `m`). The duration unit label `hh:mm:ss` describes its display. Missing targets stay absent; null activity or measurement metadata indicates unavailable information.

### Snapshot handoff for session logging and progress

- Read the started session’s `prescription` rather than the current Workout or catalog for its original targets, units, supported measurements and notes.
- Key results and timers by `workout_exercise_id`, not `exercise_id`. The same Exercise can appear multiple times. `exercise_order` can change during training; prescription order remains the starting order.
- New cardio occurrences have a `targets` mapping and no Session Sets. Legacy rows may have `exercise_type: cardio` with null `targets`, original strength-style prescriptions and Session Sets. Older snapshots may lack these keys or be null entirely. Never reinterpret legacy sets as cardio results or infer unknown measurements.
- Removal archives a Workout Exercise referenced by a session so history can still resolve its occurrence ID. Session logging/review and cardio totals follow in #103–#109.

## Progress

A Finished Session qualifies for frequency and streaks with either a completed strength set or a Cardio result. A mixed session counts once. Keep elapsed session time independent of summed cardio durations. Only strength sets contribute to set counts, reps and training volume.

Aggregate repeated occurrences for session charts while retaining individual results for records. Two separate 15-minute walks give a 30-minute point on the duration chart without establishing a 30-minute continuous effort.
