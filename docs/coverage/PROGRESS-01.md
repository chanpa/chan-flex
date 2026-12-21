# PROGRESS-01

## Current browser evidence

`test_overview_selection_survives_session_visit` taps the completed local date marked Today and checks its separate Selected label. An empty week opens without an invented row. `test_progress_visuals` checks the four legend swatches and a single hovered cell in both themes.

`test_progress_visuals` checks matching single-line calendar titles on Dashboard and Overview. `e2e/test_access_and_dashboard.py::test_local_sign_in_sign_out_navigation_and_theme` opens Progress from desktop navigation, verifies the daily heatmap and labelled intensity scale, expands its equivalent table, and follows Progress from the phone navigation bar. `e2e/test_cardio_overview.py::test_cardio_only_finish_updates_dashboard_and_overview` follows a cardio day from the heatmap to a Finished Session.

## Other evidence and remaining checks

`test_current_streak_survives_an_empty_ongoing_week` verifies two Training weeks with and without a paused Run.

`test_calendar_reads_only_qualifying_finishes_in_the_local_year` captures the calendar’s returned rows and compares every day with Overview. Only the owner’s qualifying timestamps load, with cardio-only and mixed finishes counting separately and incomplete attempts excluded. Read coverage uses SQLite and does not measure latency. `tests/test_progress.py::test_overview_includes_rolling_year_daily_activity_and_streaks` verifies 365 local dates, multiple sessions on a day, year boundary weeks, archived plan history and recalculation after deletion. `test_daily_activity_uses_local_midnight_boundaries` verifies dates use the saved time zone. The table lists only dates with qualifying sessions, while the heatmap cells link to date-specific sessions. Pending manual visual check: in light and dark themes, verify every activity legend level has a visible swatch and only a hovered or focused date cell gets an outline; hovering the dashboard calendar link should not outline all cells. `tests/test_progress.py::test_cardio_sessions_count_once_on_local_finish_dates_and_disappear_on_delete` checks a cardio-only and mixed session on the same local date, archived plan, active exclusion, streaks and deletion.

`test_optional_run_activity_and_access` logs two partial efforts on Sunday and observes two sessions on the dashboard and in Program Progress. Local checks use SQLite. Live PostgreSQL remains unverified.

`test_standalone_progress_across_local_weeks` counts four qualifying finishes including two independent attempts on Monday.

`test_dashboard_training_week_matches_overview` checks that the Dashboard counts the Monday cardio-only and mixed finishes once each, displays 150 kg, links only those sessions and resets to zero the next Monday. `test_weekly_goal_and_day_links` follows a populated and an empty trend bar to their respective Overview lists.
