# Preserve workout session history

Accepted on 2026-12-08.

A Workout is a reusable plan, and a Workout Session records a person's attempt to perform it. Chan Flex will allow one active session per person, make finished sessions read-only, and archive plans independently of their session history. These rules prevent duplicate starts and retries from changing the training record, preserve deliberate corrections made during a session, and let people retire plans while keeping past sessions readable.

## Starting and resuming

- Allow at most one new active session per person across all programs, including when start requests arrive concurrently.
- Starting the workout that already has an active session reopens that session. Starting a different workout while a session is active shows the active workout and offers to resume it. The person must explicitly finish or abandon it before starting another.
- People who already have multiple active sessions can resume, finish, or abandon each of them. Preserve those sessions and block new starts until they have resolved all of them.

## Recording and finishing

- Retrying an accepted Log or Finish submission returns its saved result without reapplying it. A delayed Log retry leaves any subsequent correction in place. Retrying Finish preserves the original notes and finish timestamp.
- An explicit edit can correct a logged set during an active session. Preserve the set's original completion time.
- Undo applies only to the most recently logged result in an active session. Store its identifier on the session. A later log replaces it, and an edit, Undo or Finish clears it. Give the reopened set or Cardio occurrence a new result identifier so a delayed retry cannot restore the removed result. Remove a private discomfort rating when the Exercise no longer has a recorded effort.
- If an edit saves before Finish, include it in the finished session. If Finish saves first, reject the edit and show the saved result. Finished sessions are read-only and can still be explicitly deleted from history.

## Archiving and restoring plans

- Archive removes a Workout or Program from active plans and prevents new starts for the affected workouts. Finished sessions remain readable, including the workout name and logged sets. Session deletion is a separate action.
- If an affected workout has an active session, keep the plan in place until the person finishes or abandons that session. Finishing retains it in history and abandoning discards it.
- Archive and restore a workout independently of its program. Archiving a program makes all of its workouts unavailable for starting. Restoring the program makes its previously active workouts available again. A workout that was independently archived stays archived until separately restored.
