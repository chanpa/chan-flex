# PROGRESS-05

## Current browser evidence

### Progress charts and attempts (#442)

`test_metric_propagation` matches a 682 kg Workout point to the anchored row and
its report while the summary includes the earlier 480 kg.
`test_phone_workout_chart_with_eleven_attempts` checks tick placement and keyboard
focus at 320 px and in both themes at 390 and 1280 px.

`test_phone_workout_chart_with_eleven_attempts` checks an eleven-attempt plot at 320 px. Every scale label fits beside its grid line, visible dates fit inside the chart and selecting the last measure with Enter keeps the chart in view and focus on that button. The Program filter retains its accessible name in the compact layout.

`test_progress_steps_through_filtered_attempts` checks both ends of a custom range and the link to the exact Finished Session at 390 and 1280 px. Keyboard selection, reload, Close selection and browser Back preserve the filtered history.

`test_progress_all_history_preserves_subject` keeps the selected Workout when leaving an empty date range.

`test_progress_controls_and_scoped_records` opens the Workout picker, checks empty search results, restores keyboard focus after Escape, switches chart measure and checks the recent record’s link to a qualifying attempt.

`test_cardio_workout_and_program_progress_filters_and_drills_into_session` checks 17 minutes and 0 kcal in Recorded totals. Show table distinguishes the 17-minute effort from the 60-minute Session and an unknown value. The chart opens a Finished Session with 1.25 km visible after Show all. Back restores the selected attempt, range and measure at 390 and 1280 px.

`test_workout_progress_switches_metric_and_links_finished_attempts` opens a 682 kg history entry, checks the table, Session link and changed prescription notice, then switches to Sets and opens Show table to verify three sets.

## Other evidence and remaining checks

`test_short_sessions_keep_elapsed_time_and_fractional_loads_until_display` checks the Workout chart and table both show 0:45. Two equal days show no change and together display 2 min and 0.25 kg.

`test_plan_progress_without_history` checks the creation prompt with no plans and the first choice by name with two unused plans.

`test_plan_progress_opens_on_my_latest_qualifying_session` opens Workouts with no filters and finds the chart for an archived Workout with three qualifying attempts. The picker puts the older Workout second and the unused one last. An Active Session, an incomplete set and another person’s finish have no effect. An explicit link still opens the unused Workout.

`test_progress_distinguishes_repeated_placements` verifies separate position numbers for identically named Workouts. The prescription checks below continue to use original attempts.

`tests/test_workout_progress.py` checks strength metric gaps, identical replacements, archived selection and unknown legacy targets. `tests/test_cardio_plan_progress.py` checks mixed and cardio-only attempts, omitted series, normalized distance, zero calories, and repeated targets compared with an earlier attempt outside the period and after occurrence removal. `test_progress_compares_original_cardio_targets` verifies comparisons after prescriptions have been removed from the live plan. `tests/test_alternative_progress.py` compares changed prescriptions and cardio totals.

`test_official_upgrade_review_preserves_history` compares the original session prescription before and after each restart choice. `test_progress_tracks_performed_alternatives_across_plan_edits` checks prescription changes across switches. The chart after an Official upgrade has no dedicated browser check.

`test_progress_tracks_performed_alternatives_across_plan_edits` inserts an untouched Finish between performed attempts and checks exactly two Exercise changes, the expected target changes and recorded durations. This comparison uses HTTP only.

`test_review_adopts_alternative_in_one_program_with_schedule_choice_and_history` reopens a finished attempt after a rename and alternative edit, verifies the original notes and absence of the new name, then starts the same remembered choice with updated sets.

`test_remember_partial_hold_across_target_edits` checks two qualifying attempts, a target change, no reps or volume and completed set counts of zero and one. This case has local SQLite coverage. Live PostgreSQL remains unverified.

`test_hold_workload` selects total hold time on Workout progress and checks 52 seconds for a two-sided attempt. This series has ASGI coverage only.

`test_private_standalone_resume_and_archived_workout_history` opens the archived Library Workout’s progress and finds the finished attempt.

`test_catalog_session_survives_withdrawal` selects the independent catalog revision in Workout progress, finds the retained attempt and verifies its private prescription cannot be opened or started through Library URLs. Local catalog checks use SQLite. PostgreSQL remains unverified locally.
