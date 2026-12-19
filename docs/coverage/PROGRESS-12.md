# PROGRESS-12

## Current browser evidence

`e2e/test_hold_progress.py::test_confirm_resistance_after_three_holds` checks the review at 390 and 1280 px. The next active hold retains the 4 kg suggestion after three successes. Confirming 5 kg fills an empty field only after the comfort check. Reloading restores the unchanged suggestion.

## Other evidence and remaining checks

`test_resistance_review` contrasts two successes with three, a partial attempt, worsening ratings across an omitted rating, improvement and a skipped attempt. Worsening and skipped attempts have ASGI coverage only. Live PostgreSQL and physical phones remain unverified.
