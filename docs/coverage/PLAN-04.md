# PLAN-04

## Current browser evidence

`test_plans_two_walks_around_a_lift` reloads the mixed Workout and verifies ordered targets, units, notes and the strength prescription. `test_contextual_progress_shortcuts_and_return_navigation` opens the selected Workout's Progress view and returns to its detail. The mixed-session journey reopens the Workout and checks the last cardio results.

## Other evidence and remaining checks

`test_plan_cardio_occurrence_with_duration_distance_and_incline` covers simultaneous duration and distance. `test_previous_cardio_result_is_per_occurrence_and_skips_empty_attempts` verifies latest and preceding cardio results are occurrence-specific and skip attempts with no result. `e2e/test_exercise_alternatives.py` checks one card per position with internal “or” dividers, the muscle map above Start, and Start above the cards on phone and desktop. `test_missing_session_order_keeps_captured_positions_through_reorder_and_removal` confirms only the strength Exercise remains in Workout detail while the resumed session retains its original 10-minute walk.
