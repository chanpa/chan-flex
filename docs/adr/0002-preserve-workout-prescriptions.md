# Preserve the prescription when a Workout Session starts

Accepted on 2026-12-13.

A change in training volume can come from adding an Exercise or changing its targets. Showing the current Workout alongside every past attempt would make those changes invisible. The Session Sets keep the number of prescribed sets, but cannot independently establish prior target reps. The saved performance order can also change as a person completes exercises.

Capture the ordered Workout prescription once when a new Workout Session starts. Preserve Exercise identity, position, target sets, target reps and prescribed rest. Resuming the session, reordering during training, logging results and editing or archiving the plan leave this snapshot unchanged. Retain and delete it with its session, following [ADR 0001](0001-preserve-workout-session-history.md).

Compare successive attempts at the same Workout using their original prescriptions. Compare training content, so replacing a prescription row with an identical one does not itself indicate changed training. For older attempts, show changes only where preserved facts establish them, such as a different Exercise or set count. Never backfill missing historical targets from a current plan or infer them from achieved reps.

This duplicates some planning data. It avoids keeping a complete version history of every plan edit and preserves facts that would otherwise be permanently lost after editing a plan.

[ADR 0004](0004-cardio-results.md) extends the snapshot to preserve occurrence type, supported cardio measurements, units and targets. Historical strength-style prescriptions for legacy Cardio Exercises retain their original sets, reps and rest; they supply no evidence of a cardio target.

## Reviewed Exercises

Capture the prescribed name at session start, including every pending alternative. Keep the chosen option’s reviewed details and units when recording work. Use the Exercise ID for records across compatible renames. Older sessions without a captured name can display only the available Exercise label.
