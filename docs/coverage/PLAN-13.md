# PLAN-13

## Current browser evidence

### Hold and Cardio timers (#445)

`test_tendon_health` logs a 31-second Wall Sit, reopens the completed set and
finishes Knee early at both widths. The separate-side control path uses
synthetic Side Plank in `test_effort_timer_propagation` and
`test_separate_plank_correction`, which checks the corrected left duration
after reload with the right still missing.

### Schedules and visits (#439)

At 390 and 1280 px, `test_tendon_health` checks the combined routine’s
independent date, then finishes Knee and verifies both reminder dates,
the Regular suggestion and the same recommended return day. The
Supplementary-only Program still has On demand and no Next Workout.

### Previews and bookmarks (#430)

`test_tendon_discovery` opens Knee, Achilles, Shoulder, Elbow and Forearm,
Upper Body and Lower Body from the filtered Workout results, checks the
Bodyweight fit and three 30-second holds, then starts each independently
at 390 and 1280 px.

Manual Chromium checks on December 20, 2026 used a fresh install at 390 pixels and an upgrade at 1280 pixels. Following with Bodyweight, Achilles and Upper Body allowed changing the combined interval from six days to five while keeping December 28. Switching to Single-Leg Calf Raise Hold and timing 30 seconds on the left showed the missing right side in history. After restart the Achilles reminder still showed December 23 and regular rest advice still showed Wednesday. Deleting the hold restored December 20.

`test_tendon_health` finishes a strength Workout, selects Knee and Upper Body with Bodyweight, edits the combined interval on the copy and checks the Supplementary-only card for on-demand training and no Next Workout. On a fresh install at 390 px and an upgrade at 1280 px, it saves a 31-second Wall Sit, finishes Knee and verifies both reminder dates, the lifting suggestion and the unchanged recovery day (#378, #403).

`test_tendon_discovery` filters Discover for Bodyweight, opens each of the six previews and starts each independently in Chromium at 390 and 1280 pixels.

## Other evidence and remaining checks

### Previews and bookmarks (#430)

`test_tendon_workouts` and `test_tendon_program_preview` check the six
standalone destinations and the Program prescription.

`test_tendon_workouts` checks the ordered groups in all focused and combined routines, three 30-second holds, sides, 60 seconds of rest, equipment, progression, optional timing, bookmarks and independent starts. `test_tendon_placement` reopens a standalone finish after training a scheduled copy and verifies that another account cannot read the result. These checks use SQLite. PostgreSQL remains unverified locally.

`test_tendon_follow` restores the archived Program and checks the retained hold, private schedules and dates from the individual Workout previews.

Local Tendon Health checks use SQLite. Browser checks use Chromium at 390 and 1280 pixels. PostgreSQL remains unverified locally.

`test_retirement_requires_coordinated_official_alternatives` verifies Tendon Health and both affected Workout listings require a replacement. `test_retirement_keeps_training_but_blocks_distribution` starts a retained Library copy after retirement. The latter uses a rep-based Workout and leaves timed routines untested. Retirement-specific checks use service and HTTP tests only.
