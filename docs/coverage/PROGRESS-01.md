# PROGRESS-01

## Current browser evidence

### Integrated verification (#447)

`test_progress_propagation` verifies one request per range change, one
rendered view and matching URLs on Overview. A custom interval has an empty
heading in the response and DOM, then 4W clears both.

### Progress charts and attempts (#442)

`test_metric_propagation` checks 1,162 kg across the selected range and 682 kg in
the latest week, including its table link. It repeats after both period changes in
light and dark themes at 390 and 1280 px.

`test_conditional_metric_propagation` checks 10 min, 1.25 km and 85 kcal on
Overview and matches the distance to the chart, frequency table and period
link. An empty custom range retains four read-only zero totals through Day,
Week and Month.

### Progress filters and calendar (#441)

`test_progress_steps_through_chart_and_calendar_dates` moves from a
qualifying day to an empty date and checks zero sessions and available
steps. `test_calendar_returns_to_chosen_finish` opens the two links for one
day and checks the selected tile still announces two sessions after Back.

### Session history and reports (#440)

`test_session_row_propagation` checks the 682 kg attempt link in Overview
and Program period selections, Workout and Exercise point details, and
all three Session history sheets after two chart measure replacements per
tab. Each partial response contains the same URL and expected row title.

### Dashboard and Current (#438)

`test_dashboard_visit` opens an empty date, checks for no report links and
returns focus with Escape. The populated date shows four completions and four
links, including both attempts from the paired visit. The weekly Progress
table counts four as well.

### Collection headings (#455)

At 390 and 1280 px in both themes `test_collection_heading_propagation`
checks one primary Progress title and current breadcrumb across Overview,
Programs, Workouts and Exercises. On each tab 4W then 6M returns two
partials without a collection heading. The URL follows each response and
the outer heading image stays identical after each swap.
`test_progress_header_matches_library_and_discover` checks the period
controls remain in view at six widths.

`test_progress_record_dialog` keeps the record star beside each recent record, hides it inside the full list at 390 px and shows it at 1280 px. Escape returns focus to the record count.

At 320 and 781 px, `test_frequency_chart_fits_sixteen_weeks` checks each bar’s center targets that same week, opens the last one and verifies the clipped end date and 682 kg session.

`test_frequency_chart_fits_sixteen_weeks` checks the entire chart fits its panel at 320 and 781 px and each tick is visible and equally spaced in value. `test_overview_metric_cards_and_custom_dates` switches to Day immediately after a metric change and checks that both selections take effect.

`test_overview_metric_cards_and_custom_dates` checks four metric icons at 390 and 1280 px and four visible sparklines on desktop. It selects Training time, changes the weekly chart to Volume, switches to Day and checks the contributing Session link for a one-day range. `test_progress_controls_and_scoped_records` selects 4W and Month. `test_personal_records_agree_across_exercise_overview_and_finished_session` checks that Bench Press appears in Recent records.

`test_progress_visuals` checks seven single-line titles on the Dashboard week and compares the dates through today with the 365-day Overview calendar. It checks four distinct legend colors and one outlined day on hover in both themes. `test_overview_selection_survives_session_visit` distinguishes Today, Completed and Selected on a phone and opens an empty week without a matching table row.

`test_local_sign_in_sign_out_navigation_and_theme` opens the Activity by day table from Training calendar. `test_cardio_only_finish_updates_dashboard_and_overview` follows Activity from Dashboard and checks the calendar count, 15 minutes of Cardio, 1.25 km and 0 kcal before opening the contributing Session.

## Other evidence and remaining checks

### Dashboard and Current (#438)

The HTTP check
`test_dashboard_activity_matches_progress_qualifying_local_dates` compares two
qualifying finishes and one incomplete effort with Progress. After saving a
goal of one, the ring caps at 100 percent and still announces two sessions.

`test_progress_percentages_use_one_decimal_and_trim_trailing_zero` verifies that positive and negative 6.25% changes display as +6.3% and −6.3%, and that whole percentages keep grouping without a decimal suffix.

`test_progress_without_training_history` checks the Dashboard link on an empty all-time Overview and the Choose a workout link on each empty detail tab. `test_overview_announces_a_cardio_duration_decrease_once` checks a change from 20:30 to 20:00 reads −0:30 once.

`test_progress_scales_keep_intervals_even_and_labels_readable` checks four, five and eleven sessions, a fractional distance, and short labels up to 120k.

`test_large_fractional_volume_and_compact_cardio_totals` checks that Overview shows 100,600.5 kg, 1,339 kcal and 1h 37m. The Workout and Program summaries retain the same weight and calorie totals.

`test_current_streak_survives_an_empty_ongoing_week` verifies two Training weeks with and without a paused Run.

`test_calendar_reads_only_qualifying_finishes_in_the_local_year` captures the calendar’s returned rows and compares every day with Overview. Only the owner’s qualifying timestamps load, with cardio-only and mixed finishes counting separately and incomplete attempts excluded. Read coverage uses SQLite and does not measure latency. `tests/test_progress.py::test_overview_includes_rolling_year_daily_activity_and_streaks` verifies 365 local dates, multiple sessions on a day, year boundary weeks, archived plan history and recalculation after deletion. `test_daily_activity_uses_local_midnight_boundaries` verifies dates use the saved time zone. `tests/test_progress.py::test_cardio_sessions_count_once_on_local_finish_dates_and_disappear_on_delete` checks a cardio-only and mixed session on the same local date, archived plan, active exclusion, streaks and deletion.

`test_optional_run_activity_and_access` logs two partial efforts on Sunday and observes two sessions on the dashboard and in Program Progress. Local checks use SQLite. Live PostgreSQL remains unverified.

`test_daily_overview_measures_preserve_recorded_zeros_and_gaps` checks three local days with one, two and zero sessions. It distinguishes 0 kcal from missing calories and checks the gap for unmeasured volume in the sparkline. `test_standalone_progress_across_local_weeks` counts four qualifying finishes including two independent attempts on Monday.

`test_dashboard_training_week_matches_overview` checks that the Dashboard counts the Monday cardio-only and mixed finishes once each, displays 150 kg, links only those sessions and resets to zero the next Monday. `test_weekly_goal_and_day_links` follows a populated and an empty trend bar to their respective Overview lists.
