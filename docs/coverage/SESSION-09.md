# SESSION-09

## Current browser evidence

The mixed mobile session switches between repeated timers, reloads while running, navigates away while paused, then resumes and stops to review the duration.

## Other evidence and remaining checks

`test_switching_timers_rejects_a_delayed_stop_and_excludes_paused_time` checks that a pre-switch revision returns a conflict with the first timer frozen at 2.5 seconds and only the second running. Resuming the first excludes eight paused seconds and records four seconds only after fresh review. HTTP tests also verify reopening, concurrent starts, stale retries and rejection after Finish. Browser coverage uses Chromium mobile emulation.
