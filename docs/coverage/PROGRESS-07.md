# PROGRESS-07

## Current browser evidence

### Progress charts and attempts (#442)

`test_personal_records_agree_across_exercise_overview_and_finished_session`
follows the 62 kg result, previous 60 kg and 2 kg improvement.

### Session history and reports (#440)

`test_filter_session_history_and_return` checks a positive personal record
count on the matching Records row. `test_saved_result_propagation` checks
the Fastest 100 m text in the report, chart point name and tooltip before,
during and after editing the shared record summary.

`test_progress_visuals` checks the record star and tooltip with #865000 in light mode and #ffcc72 in dark mode. `test_ui_screenshots` compares four crowded stars at 390 and 1280 pixels in each theme. The reviewed Linux images reflect the wider frame, Barlow and the new palette.

Browser checks in `test_progress_visuals.py` and `e2e/test_cardio_exercise_progress.py` verify single-line tooltips and stars replacing dots on strength and cardio records. `e2e/test_progress_workout_journey.py::test_personal_records_agree_across_exercise_overview_and_finished_session` verifies a recent record on Overview, a gold accessible Exercise chart marker and matching Finished Session badges. `e2e/test_application_journeys.py::test_overview_statistics_compare_custom_period_with_previous_week` verifies Overview counts records earned in the selected local range. See PROGRESS-11 for the equivalent cardio journey.

`test_progress_visuals` follows a strength record star to the 62 kg row in both themes and opens its original session. `test_ui_screenshots` checks the crowded four-star chart at both widths against the existing Linux images.

## Other evidence and remaining checks

The HTTP cases `test_epley_tie_with_a_single_does_not_earn_a_record` and
`test_personal_records_compare_lifetime_baselines_before_filters_and_recalculate_on_delete`
cover ties and earlier results outside the applied filter.

`test_fractional_load_in_exercise_chart_and_record` checks the same fractional values and gains in Exercise and Overview records and the Finished Session report, including 12.0625 kg and the 0.0625 kg gain.

`tests/test_exercise_progress.py::test_personal_records_compare_lifetime_baselines_before_filters_and_recalculate_on_delete` checks all four strength metrics against lifetime history outside the displayed range, rejects ties and recalculates after deleting the former best. `test_missing_metric_does_not_establish_a_record_baseline` checks that zero establishes weight and volume baselines while missing weight establishes neither. `test_bodyweight_exercise_has_reps_without_estimated_one_rep_max` checks bodyweight records omit estimated 1RM. `tests/test_progress.py::test_overview_compares_selected_range_statistics_to_previous_equivalent_period` confirms Overview shows lifetime values and previous bests with the selected period’s record count. `test_repeated_exercise_records_agree_with_overview_after_deleting_baseline` verifies all four chart records match Overview despite filtering out the earlier Program, Workout and date. Deleting that baseline removes the records from both views while preserving the chart values. The deletion check uses the HTTP endpoint and reloads the service views. The same owner-scoped query ignores another account's best. See PROGRESS-11 for cardio filtering and deletion.

`test_remember_partial_hold_across_target_edits` checks increasing hold loads from 12 to 20 kg earn hold records against the original 16 seconds and 12 kg baseline and no estimated 1RM appears. This case has local SQLite coverage. Live PostgreSQL remains unverified.

`test_hold_records` checks a baseline, tie, partial improvement and deletion. `test_hold_period_and_record_recalculation` checks the heavy short result on Overview and the retained records after deletion. Hold record markers have no dedicated browser check.

`test_standalone_progress_across_local_weeks` shows the 35 kg record in Overview and on the winning Standalone Session.
