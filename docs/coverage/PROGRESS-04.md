# PROGRESS-04

## Current browser evidence

### Progress charts and attempts (#442)

`test_metric_propagation` compares the selected 62 kg card, latest chart point,
matching table row and Finished Session destination across all three ranges.

`test_conditional_metric_propagation` matches a 35-second hold, 5.5 kg of
added weight and a 1.25 km walk to their selected cards, points, table rows
and Finished Session links before, during and after the shared label edit.

At 390 px, `test_exercise_progress_search_filters_metrics_and_drills_into_history` switches from Heaviest weight to Most reps. It checks the Most reps chart, the metric in the URL and the Bench Press chart title. It switches to light mode, checks that the theme action now offers dark mode and closes the menu with Escape to see the Exercise heading. See PROGRESS-10 for cardio metric selection and pace units.

`test_confirm_resistance_after_three_holds` checks the five hold metrics in the selector, excluding rep volume and estimated 1RM. `test_progress_visuals` checks the focused weight marker displays 62.0 kg.

## Other evidence and remaining checks

`test_fractional_load_in_exercise_chart_and_record` checks the same load
formatting in the chart, Overview and report through four decimal places.

`tests/test_exercise_progress.py::test_exercise_progress_combines_repeated_occurrences_per_session` checks 1, 2, 5, 10 and 11 reps, positive-load Epley eligibility, independent max reps and summed kg × reps. `test_exercise_progress_keeps_zero_distinct_from_missing_and_filters_owner` verifies zero versus unknown values and excludes another account’s session. `test_bodyweight_exercise_has_reps_without_estimated_one_rep_max` checks the reps default, added weight and volume records, and no estimated 1RM. `test_epley_tie_with_a_single_does_not_earn_a_record` compares a 110 kg single with 100 kg for three reps and rejects an estimate for eleven reps. `test_repeated_exercise_records_agree_with_overview_after_deleting_baseline` verifies a 120 kg estimate and 1,010 kg volume while ignoring an incomplete 200 kg set. Keyboard-only operation remains pending. Pending manual visual check: switch among weight, reps, estimated 1RM and volume and confirm the left axis shows readable scale values with the selected unit, while point locations and hover values remain aligned with the data. `e2e/test_exercise_alternatives.py` checks the performed dumbbell load. `test_completed_strength_set_does_not_add_skipped_cardio_to_search` checks that logging one set in a mixed Workout only makes that strength Exercise searchable.

`test_mixed_hold_keeps_rep_volume_estimate_and_cardio_minutes` checks a loaded hold leaves 150 kg of volume, five reps, a 35 kg estimate and ten minutes of Cardio, while adding a completed set. This case has local SQLite coverage. Live PostgreSQL remains unverified.

`test_hold_records` adds 33 seconds from a partial set without increasing completed sets. `test_remember_partial_hold_across_target_edits` verifies no volume or rep totals. These checks use ASGI and service tests.

`test_standalone_progress_across_local_weeks` checks a 35 kg record for the lift in a mixed Standalone Session.
