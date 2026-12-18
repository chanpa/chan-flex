# SESSION-09

## Current browser evidence

The mixed mobile session switches between repeated timers, reloads while running, navigates away while paused, then resumes and stops to review the duration.

## Other evidence and remaining checks

`test_switching_timers_rejects_a_delayed_stop_and_excludes_paused_time` checks that a pre-switch revision returns a conflict with the first timer frozen at 2.5 seconds and only the second running. Resuming the first excludes eight paused seconds and records four seconds only after fresh review. HTTP tests also verify reopening, concurrent starts, stale retries and rejection after Finish. Browser coverage uses Chromium mobile emulation.

`test_follow_choose_resume_and_switch_options` cancels a switch with Pause timer still available, then switches away and back to a fresh Start timer at both widths. `test_progress_tracks_performed_alternatives_across_plan_edits` checks stale timer revisions over HTTP.

`test_progress_tracks_performed_alternatives_across_plan_edits` starts Cycling twice around a switch to Walking. The first timer’s Pause, switch and confirmed Finish requests all return 409 even at the same timer revision. Finish still requires review of the running timer. These stale requests use HTTP only.
