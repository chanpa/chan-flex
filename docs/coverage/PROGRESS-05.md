# PROGRESS-05

## Current browser evidence

`test_progress_controls_and_scoped_records` opens the Workout picker, checks empty search results, restores keyboard focus after Escape, switches chart measure and verifies a recent record opens the qualifying attempt’s URL.

#383 covers PROGRESS-05, PROGRESS-08 and PROGRESS-09. `test_cardio_workout_and_program_progress_filters_and_drills_into_session` checks the recorded 17:00 and zero calories, opens a Finished Session, uses Show all to verify the recorded 1.25 km and returns to the same selected attempt, range and measure at 390 and 1280 pixels.

`e2e/test_progress_workout_journey.py` checks strength metric switching and legacy prescription changes. `e2e/test_cardio_plan_progress.py` switches to Cardio duration on mobile, checks elapsed time and a missing value in the table, and opens the Finished Session from its chart point (also PROGRESS-08–09).

## Other evidence and remaining checks

`test_progress_distinguishes_repeated_placements` verifies separate position numbers for identically named Workouts. The prescription checks below continue to use original attempts.

`tests/test_workout_progress.py` checks strength metric gaps, identical replacements, archived selection and unknown legacy targets. `tests/test_cardio_plan_progress.py` checks mixed and cardio-only attempts, omitted series, normalized distance, zero calories, and repeated targets compared with an earlier attempt outside the period and after occurrence removal. `test_progress_compares_original_cardio_targets` verifies comparisons after prescriptions have been removed from the live plan. `tests/test_alternative_progress.py` compares changed prescriptions and cardio totals.

`test_official_upgrade_review_preserves_history` compares the original session prescription before and after each restart choice. `test_progress_tracks_performed_alternatives_across_plan_edits` checks prescription changes across switches. The chart after an Official upgrade has no dedicated browser check.

`test_progress_tracks_performed_alternatives_across_plan_edits` inserts an untouched Finish between performed attempts and checks exactly two Exercise changes, the expected target changes and recorded durations. This comparison uses HTTP only.

`test_review_adopts_alternative_in_one_program_with_schedule_choice_and_history` reopens a finished attempt after a rename and alternative edit, verifies the original notes and absence of the new name, then starts the same remembered choice with updated sets.

`test_remember_partial_hold_across_target_edits` checks two qualifying attempts, a target change, no reps or volume and completed set counts of zero and one. This case has local SQLite coverage. Live PostgreSQL remains unverified.

`test_hold_workload` selects total hold time on Workout progress and checks 52 seconds for a two-sided attempt. This series has ASGI coverage only.

`test_private_standalone_resume_and_archived_workout_history` opens the archived Library Workout’s progress and finds the finished attempt.

`test_catalog_session_survives_withdrawal` selects the independent catalog revision in Workout progress, finds the retained attempt and verifies its private prescription cannot be opened or started through Library URLs. Local catalog checks use SQLite. PostgreSQL remains unverified locally.
