# SESSION-10

## Current browser evidence

### Review and Finish (#446)

`test_mobile_hold_and_cardio` sees the paused timer warning and the running Right
hold decision without Record duration and finish. Keep training allows returning
to the same overtime clock.

### Hold and Cardio timers (#445)

`test_effort_timer_propagation` checks each Side Plank side has its own
30-second target and reachable Start, Pause, Resume and Stop at both widths
in both themes. `test_confirm_resistance_after_three_holds` opens the
resistance review by keyboard and independently expands unfinished work in
Finish.

`test_mobile_hold_and_cardio` checks the compact two-second target and the idle 00:00 readout, opens preparation from the keyboard and verifies that a negative entry keeps focus for correction.

`test_mobile_hold_and_cardio` checks silent overtime with zero preparation, then opts into cues and saves a five-second default while preserving a one-second override. It verifies two tone starts and two vibration requests across a theme change. Reload restores light mode and the paused left hold. Show hold focuses Resume. The session clock counts two more seconds while the result stays at three seconds. A second tab cannot resume a stale timer. With audio and vibration APIs removed, the right side still shows its five-second preparation across reload and reaches overtime.

After a second tab replaces a stopped hold, `test_mobile_hold_and_cardio` resumes cardio and sees both the clock and the automatic entry change to one second. A manual seven-second entry survives a cardio update. When another hold replaces it, Complete asks before saving the draft. After double-clicking to log eight seconds at 12 kg and correcting the time, the Finished Session shows one nine-second result on the left at 12 kg.

## Other evidence and remaining checks

`test_hold_timer_reviews_each_side` verifies that 8.5 seconds including default preparation gives 5.5 seconds, then nine paused seconds and one resumed second give 6.5 seconds. A stale Stop and an outdated save return conflicts. `test_private_hold_timer_switch` rejects a different user, checks the revision for multiple timed sets and rejects controls from the discarded option.

`test_private_hold_preferences` checks account isolation, defaults, saving, opting out and invalid submissions. `test_hold_preferences_upgrade_preserves_old_writes` checks the SQLite upgrade and older inserts. A local PostgreSQL upgrade from `20261228_program_cover` retained a five-second preference with cues on and defaulted older inserts to three seconds with cues off.

Compared the hold, Workout options and Settings with the prototype in light and dark at 390×844 and 1280×900. The clock uses accent digits, a progress bar and a separate action. Ready shows the target for the countdown. Both sides retain individual overrides and results. Settings and Workout options save timer preferences separately from weight increments to avoid changing other preferences.

Chromium mobile emulation verifies API calls. Hearing and feeling the start and target cues on a supported physical device remains unverified.
