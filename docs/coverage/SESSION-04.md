# SESSION-04

## Current browser evidence

`test_correct_selected_set` selects the second set, logs it, returns through its completed button and checks the correction to 13 reps after reload.

`test_rendered_set_row_saves_retries_and_shows_finish_winner` verifies failed corrections keep typed weight, reps and notes through retry. When Finish wins, the last saved values replace the stale correction and editing ends.

`test_mobile_hold_and_cardio` corrects a saved side from 8 to 9 seconds and reloads with the original rest countdown still in progress.

Existing strength journeys exercise edit, retry and stale edit; the mixed mobile session corrects a cardio result and reloads.

## Other evidence and remaining checks

Strength and cardio integration tests check original completion time, delayed Log retries after correction, and both commit orders against Finish.

`test_choose_from_original_options_after_start_and_finish_without_choosing` submits an obsolete switch and gets 409, then switches back and receives 404 for the original set URL. The delayed requests are simulated over HTTP.

`test_separate_hold_prescription` corrects 25 to 33 seconds with the same completion time and retries the original log without undoing the edit. Chromium’s `test_separate_plank_correction` checks the 30-second Side Plank editor, left correction to 32 seconds after reload and the missing right side at 390 and 1280 px. Live PostgreSQL and physical phones remain unverified.

`test_private_cardio_rating` checks correction from 10 through a cleared value to zero, rejects invalid ratings and blocks changes after finish. Clearing has ASGI coverage only.

`test_cardio_duplicate_save_and_delayed_retry_preserve_correction` checks that the original save cannot overwrite a correction in either a Program or Library session.
