# PLAN-13

## Current browser evidence

`test_tendon_discovery` filters Discover for Bodyweight, opens each of the six previews and starts each independently in Chromium at 390 and 1280 pixels.

## Other evidence and remaining checks

`test_tendon_workouts` checks the ordered groups in all focused and combined routines, three 30-second holds, sides, 60 seconds of rest, equipment, progression, optional timing, bookmarks and independent starts. `test_tendon_placement` reopens a standalone finish after training a scheduled copy and verifies that another account cannot read the result. These checks use SQLite. PostgreSQL remains unverified locally.
