# Copy Workouts into Programs

Design decision, pending implementation. A Workout can exist independently of a Program. Adding one to a Program creates an editable copy with its own role and schedule. Live links could let one library edit change several training plans unexpectedly, so keep the source and offer explicit review and adoption of updates, following [ADR 0005](0005-copy-programs-when-following.md).

Official and Community Workouts can be bookmarked, copied, performed directly or added to a Program. A bookmark follows the listing. Publication captures a reviewed snapshot, credits the source of a variation and keeps personal training data private. Withdrawal preserves copies and history.

A Standalone Session has no Program Run. Preserve its prescription, history and exercise progress under the same [session rules](0001-preserve-workout-session-history.md) as other training. It never advances a Program sequence or counts as a Regular Workout toward a Supplementary schedule.

Existing Program Workouts stay in their Programs. Save to Library explicitly creates a reusable personal copy. This keeps the Library free of duplicates when someone follows several Programs with similar Workouts.

When a catalog Workout matches scheduled placements, show the matching Programs and offer to start a specific scheduled copy or train independently. A shared origin alone cannot identify which schedule should receive credit. A Standalone Session never resets any placement's schedule.
