# PROGRESS-12

## Current browser evidence

### Progress charts and attempts (#442)

`test_confirm_resistance_after_three_holds` follows Review load from the eligible
history and checks Keep load preserves 4 kg.

`test_confirm_resistance_after_three_holds` checks the compact Review control at 390 px and its full label at 1280 px. Both expose the same accessible name and confirmation fields.

`test_confirm_resistance_after_three_holds` checks the pencil beside Review load and follows it to the relevant Workout placement with the matching exercise open in Next targets.

`e2e/test_hold_progress.py::test_confirm_resistance_after_three_holds` checks the review at 390 and 1280 px. The next active hold retains the 4 kg suggestion after three successes. Confirming 5 kg fills an empty field only after the comfort check. Reloading restores the unchanged suggestion.

`test_confirm_resistance_after_three_holds` also opens the correct placement’s next-target review from Exercise Progress, returns and chooses Keep load. The active effort still suggests 4 kg.

## Other evidence and remaining checks

`test_resistance_review` checks partial sides and worsening discomfort suppress
the offer. `test_review_only_applies_confirmed_current_targets` checks that
preview and stale proposals cannot overwrite the prescription.

`tests/test_hold_progress.py::test_review_future_hold_against_original_prescription` verifies the separate-side result, captured target status, discomfort rating and optional resistance guidance after three successes. A partial hold removes the guidance. `tests/test_next_targets.py::test_review_only_applies_confirmed_current_targets` checks unchanged values after preview, rejection of altered proposals and stale retries, and persistence after explicit confirmation.

`test_resistance_review` contrasts two successes with three, a partial attempt, worsening ratings across an omitted rating, improvement and a skipped attempt. Worsening and skipped attempts have ASGI coverage only. Live PostgreSQL and physical phones remain unverified.
