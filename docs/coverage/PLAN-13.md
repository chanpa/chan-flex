# PLAN-13

## Current browser evidence

`test_tendon_health` selects Knee and Upper Body with Bodyweight, edits the combined interval on the copy, logs a 31-second Wall Sit and verifies both reminder dates.

`test_tendon_discovery` filters Discover for Bodyweight, opens each of the six previews and starts each independently in Chromium at 390 and 1280 pixels.

## Other evidence and remaining checks

`test_tendon_workouts` checks the ordered groups in all focused and combined routines, three 30-second holds, sides, 60 seconds of rest, equipment, progression, optional timing, bookmarks and independent starts. `test_tendon_placement` reopens a standalone finish after training a scheduled copy and verifies that another account cannot read the result. These checks use SQLite. PostgreSQL remains unverified locally.

`test_tendon_follow` restores the archived Program and checks the retained hold, private schedules and dates from the individual Workout previews.

Local Tendon Health checks use SQLite. Browser checks use Chromium at 390 and 1280 pixels. PostgreSQL remains unverified locally.
