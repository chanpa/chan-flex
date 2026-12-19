# SESSION-10

## Current browser evidence

`test_mobile_hold_and_cardio` changes the default three-second preparation to one second and observes preparation, target countdown and overtime. It checks two tone starts and two vibration requests, reloads a paused hold with unchanged time, observes the independent session clock and retries a stale Resume from another tab.

After a second tab replaces a stopped hold, `test_mobile_hold_and_cardio` resumes cardio and sees both the clock and the automatic entry change to one second. A manual seven-second entry survives a cardio update. When another hold replaces it, Complete asks before saving the draft.

## Other evidence and remaining checks

`test_hold_timer_reviews_each_side` verifies that 8.5 seconds including default preparation gives 5.5 seconds, then nine paused seconds and one resumed second give 6.5 seconds. A stale Stop and an outdated save return conflicts. `test_private_hold_timer_switch` rejects a different user, checks the revision for multiple timed sets and rejects controls from the discarded option.

Chromium mobile emulation verifies API calls. Hearing and feeling the start and target cues on a supported physical device remains unverified.
