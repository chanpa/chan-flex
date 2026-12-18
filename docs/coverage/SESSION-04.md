# SESSION-04

## Current browser evidence

Existing strength journeys exercise edit, retry and stale edit; the mixed mobile session corrects a cardio result and reloads.

## Other evidence and remaining checks

Strength and cardio integration tests check original completion time, delayed Log retries after correction, and both commit orders against Finish.

`test_choose_from_original_options_after_start_and_finish_without_choosing` submits an obsolete switch and gets 409, then switches back and receives 404 for the original set URL. The delayed requests are simulated over HTTP.
