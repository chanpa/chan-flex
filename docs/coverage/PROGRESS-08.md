# PROGRESS-08

## Current browser evidence

### Progress charts and attempts (#442)

`test_progress_steps_through_filtered_attempts` checks keyboard movement, disabled
limits, restore on reload and Back, and return focus on close.
`test_attempt_without_javascript` uses Enter on Workout and Exercise points to
reach the table row, open its report and return.
`test_retry_exercise_metric_with_attempt_selected` retries the same failed volume
change from a selected weight point.

### Progress filters and calendar (#441)

`test_progress_native_dates` submits a custom range on all four tabs with
JavaScript disabled. At 390 px Programs and Exercises expose their native
scope selects and hide Filter. `test_custom_range_retry` holds a request open, checks
the disabled busy action and verifies 503 recovery with the original
four-week selection before retrying. `test_progress_propagation` reopens
the applied dates after replacement and checks Escape returns focus.

`test_retry_chart_measure_after_failed_response` interrupts the first Volume request with HTTP 503. A second click selects the measure and loads the weekly chart.

`test_progress_steps_through_filtered_attempts` checks that the keyboard tooltip stays above the focused chart column. Enter moves focus to the results and highlights the selected point and its date.

`test_progress_back_restores_selection_and_keeps_account_controls` changes the measure to reps and navigates Back to a selected volume point on both Exercises and Workouts. It opens Training preferences, goes Back through the account dialog and checks the selection, focus and absence of an HTMX page snapshot in local storage. After Back, the next four-week request must still send the Volume selection. Firefox, WebKit and Chromium passed at phone widths.

`test_progress_steps_through_filtered_attempts` moves between filtered Exercise and Workout attempts, selects a point again through compact history, steps between 480 kg and 682 kg, reloads the selection, returns from its linked session and reopens Session history with focus restoration.

`test_progress_session_history_dialog` opens Sessions after a metric change on Exercises, Workouts and Programs at 390 and 1280 px. It verifies the one-day filter, 682 kg result, session link, Back and focus. `test_progress_steps_through_chart_and_calendar_dates` selects a bar and calendar day, navigates to a date without results and back, and checks totals, selection and date boundaries.

`test_progress_all_history_preserves_subject` follows All history from an empty custom range at 390 and 1280 px on every tab. The selected subject or weekly bucket and return address survive, and both custom dates clear.

`test_progress_controls_and_scoped_records` uses 4W and Month, checks inline chart measures and verifies record destinations and the desktop chart and records layout. `test_overview_metric_cards_and_custom_dates` selects Volume per day, moves between bars with the arrow keys, checks the 682 kg tooltip and applies a one-day custom range. Enter opens its contributing Session link. Close selection retains the date and measure.

`test_overview_selection_survives_session_visit` taps today and an empty week, opens the last week with Enter, switches between chart and table, follows the selected row to a contributing session and goes Back to the same selection.

`test_progress_chart_and_table_keep_the_return_path` compares Overview chart and table destinations for the same week and reopens both addresses with the four-week range and contributing Session intact. `test_progress_visuals` checks single-line SVG titles on all Progress tabs and non-overlapping dates on year-long Overview and Program charts. `test_clustered_chart_dates` checks clustered months, repeated days and daily bars, including the latest date. `test_ui_screenshots` compares clustered record markers in both themes and widths.

`test_overview_statistics_compare_custom_period_with_previous_week` checks four summary cards, including 682 kg and a 202 kg increase, 60 minutes and three records. `test_cardio_only_finish_updates_dashboard_and_overview` checks Cardio duration, distance and recorded zero calories before opening the contributing Session.

`test_progress_visuals` checks Enter selects the strength row and Back from the session restores that row in view. `test_cardio_exercise_chart_selection_and_drilldown` repeats the return for a swim, preserving the pace filter.

## Other evidence and remaining checks

`test_short_sessions_keep_elapsed_time_and_fractional_loads_until_display` selects a day with 0.125 kg and checks that the summary, chart tooltip and data table agree in Overview, Workouts and Programs.

`test_overview_month_navigation_uses_calendar_months` checks moving across leap February within a custom range that starts and ends partway through a month.

`test_progress_legacy_and_canonical_tabs_preserve_only_origin_on_switch` verifies that fragments and full pages vary by HX-Request so browser history restores a complete page.

`test_overview_day_links_keep_custom_range_and_frequency` compares daily chart and table destinations on full and partial loads with custom dates, monthly frequency and a Program return path. `tests/test_progress.py::test_overview_compares_selected_range_statistics_to_previous_equivalent_period` verifies session count, measured volume, training time and record changes against the prior week, including account isolation and a zero comparison baseline. `test_overview_omits_all_history_comparison_and_preserves_unknown_volume` verifies all-history has no comparison and missing measurements remain unavailable. `tests/test_progress.py::test_progress_charts_reveal_each_period_value_on_pointer_hover` verifies rendered SVG point titles expose period/value on weekly and monthly Overview, Program, and Workout charts. `tests/test_progress.py::test_overview_compares_cardio_totals_without_changing_strength_volume` covers period comparison, metre-to-kilometre normalization, elapsed time, missing versus zero calories and a zero comparison baseline. Cardio period deltas still need a browser check.

`test_daily_overview_measures_preserve_recorded_zeros_and_gaps` compares daily sessions, volume, distance and calories. `test_exercise_progress_search_filters_archived_program_and_date_range` checks the Exercise range and set details. Check short-range label spacing and automatic scrolling when opening a saved date link directly.

`test_hold_period_and_record_recalculation` excludes the recorded 12 kg hold from a custom date range. This filter has ASGI coverage only for holds.

`test_standalone_progress_across_local_weeks` checks four qualifying sessions on Overview and three after deleting the latest independent attempt.

`test_partial_month_lists_only_contributing_sessions` checks that the two sessions in the chosen range match the monthly bar even with another finish outside that range.
