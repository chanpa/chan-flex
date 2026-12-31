# PROGRESS-02

## Current browser evidence

### Integrated verification (#447)

`test_settings_and_publication_feedback` submits an invalid time zone,
checks the 422 response retains the saved choice and follows the shared
underline through rejection and restoration.

### Progress filters and calendar (#441)

`test_calendar_returns_to_chosen_finish` puts both qualifying finishes on
one local day. Enter opens the chosen report. Back focuses that same
link and preserves the selected local date, count and one-week streak.
`test_local_sign_in_sign_out_navigation_and_theme` saves the time zone,
opens the daily table from Progress and dismisses it by keyboard.

### Editor field spacing (#454)

`test_shared_field_spacing` measures 10 → 22 → 10 px on Time zone and the
other three Settings selects with unchanged Save time zone padding and
corners. `test_shared_form_controls` rejects a bad zone, checks keyboard focus
and saves Asia/Tokyo.

`e2e/test_access_and_dashboard.py::test_local_sign_in_sign_out_navigation_and_theme` verifies the prepopulated timezone dropdown starts on Europe/Helsinki, saves another selectable IANA zone, and reloads with the saved choice selected.

## Other evidence and remaining checks

`tests/test_timezone_preferences.py::test_person_can_save_valid_timezone_and_invalid_value_keeps_previous` verifies authenticated save, reload, server-side IANA validation and retention of the previous choice after invalid input. `test_timezone_preferences_are_private` verifies separate account settings. `test_finished_session_dates_use_personal_timezone` verifies local date conversion before and after the spring DST transition without changing the saved instant. `tests/test_progress.py::test_overview_buckets_finished_at_in_the_persons_local_date` checks frequency grouping. `test_current_streak_survives_an_empty_ongoing_week` checks an empty unfinished week does not end a streak; `test_overview_includes_rolling_year_daily_activity_and_streaks` checks a streak crossing New Year and the average weekly count. A legacy user row upgraded from `20261209_session_exercise_order` was manually verified to receive `Europe/Helsinki`. `test_cardio_sessions_count_once_on_local_finish_dates_and_disappear_on_delete` compares calendar and Overview counts in Helsinki and UTC across a Sunday UTC finish that falls on local Monday. `test_calendar_reads_only_qualifying_finishes_in_the_local_year` checks both midnight cutoffs down to the microsecond when the first day starts at UTC+2 and the last day ends at UTC+3.

`test_manual_supplementary_start_keeps_captured_role` verifies the earlier Sunday effort remains on its local finish day before the Wednesday start. Local checks use SQLite. Live PostgreSQL remains unverified.

`test_standalone_progress_across_local_weeks` splits four Sunday UTC finishes across Sunday and Monday in Helsinki and shows two weeks for both streaks.

`test_partial_month_lists_only_contributing_sessions` limits a March bar to March 9–15 in Helsinki while the year calendar remains independent of the range in `test_daily_activity_drilldown_ignores_the_selected_frequency_range`.

`test_dashboard_training_week_matches_overview` switches from Helsinki to UTC and checks the same Monday count changes from two to one on both pages. In Chromium at 390 and 1280 px in both themes, compared finishes a second before and exactly at local Monday midnight and then moved both to Sunday. The two Dashboard bars and linked Overview lists agreed at one and one, then two and zero.
