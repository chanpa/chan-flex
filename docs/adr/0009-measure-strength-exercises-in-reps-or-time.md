# Measure each Strength Exercise in reps or time

Design decision, pending implementation. This extends [ADR 0003](0003-exercise-types.md) to cover strength holds.

A Dumbbell Curl and a Dumbbell Curl Hold have distinct Exercise identities because their results answer different progress questions. Letting each Workout choose the unit for the same Exercise would mix incompatible histories. A hold remains a numbered strength set with optional weight, unlike the single effort recorded for a Cardio Exercise in [ADR 0004](0004-cardio-results.md).

## Consequences

Preserve the measurement, target per set and side prescription with the original [Workout prescription](0002-preserve-workout-prescriptions.md). Keep past rep records in their original units. A timer measures actual effort, including overtime, and each separately trained side has its own result.

Plank and Side Plank move to timed measurement for new prescriptions. Existing plans need an explicit target review because a rep count supplies no evidence of intended seconds. Historical results retain their original meaning.

Timed sets contribute to set counts and training frequency. Track longest hold, total hold time, heaviest hold and heaviest hold meeting its prescribed duration separately from rep records, estimated one-rep max and rep-based training volume.

Completing one prescribed side leaves the set visibly partial. That effort is sufficient for a Qualifying Session on finish, even if the other side is missing.
