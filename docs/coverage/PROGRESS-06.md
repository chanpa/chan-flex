# PROGRESS-06

## Current browser evidence

### Progress charts and attempts (#442)

`test_metric_propagation` compares the 682 kg Program week and its session URL
with the table through two range changes.
`test_cardio_workout_and_program_progress_filters_and_drills_into_session` follows
the week reporting 1.25 km and one session.

`test_frequency_chart_fits_sixteen_weeks` checks each bar’s pointer target and the linked session for the last partial week. `test_program_progress_shows_weekly_chart_table_and_session_drilldown` also verifies the date heading, session count and 480 kg total from the table.

`test_cardio_workout_and_program_progress_filters_and_drills_into_session` drills into an empty week and returns to a week with training. The selected Run and metric constrain the sessions available from the Program. `test_progress_session_history_dialog` checks keyboard focus and the selected date range when opening Sessions after switching measures.

`test_progress_all_history_preserves_subject` keeps the selected Program when leaving an empty date range.

`test_frequency_chart_fits_sixteen_weeks` checks the Program volume chart at 320 and 781 px. Sixteen weekly bars fit with evenly spaced values and fully visible axis labels. `test_past_programs` checks the Run link from Program runs selects the corresponding attempt in Progress.

`test_progress_controls_and_scoped_records` switches Program chart measures and checks the adjacent records panel on desktop and Run disclosure on mobile. `test_cardio_workout_and_program_progress_filters_and_drills_into_session` expands Filter on phones before comparing Runs.

`test_cardio_workout_and_program_progress_filters_and_drills_into_session` distinguishes same-day Runs on an archived Program, including an empty Run. It checks 1.25 km in Recorded totals and the table for a custom range, opens the week’s Session and returns to the paused Run. Show table restores the selected row. Tapping an empty week at 390 px or pressing Enter at 1280 px leaves no matching row. Changing Program clears the Run filter.

`test_program_progress_shows_weekly_chart_table_and_session_drilldown` checks 682 kg in the compact history, opens Show table and inspects the week with 480 kg. Switching to Sessions reveals two weeks with one qualifying Session each. `test_progress_visuals` checks long-range date spacing.

## Other evidence and remaining checks

`test_same_day_runs_share_a_local_week_until_filtered` verifies the contributing sessions and weekly aggregate when two Runs overlap the same local week.

`test_short_sessions_keep_elapsed_time_and_fractional_loads_until_display` checks the Program chart and table both show 0:45. Two equal days show no change and together display 2 min and 0.25 kg.

`test_progress_picker_shows_active_program_week` checks Week 2 of 12 after a seven-day pause. `test_large_fractional_volume_and_compact_cardio_totals` checks 100,600.5 kg for the same sessions in Program, Workout and Overview summaries.

`test_plan_progress_without_history` checks the creation prompt with no plans and the first choice by name with two unused plans.

`test_plan_progress_opens_on_my_latest_qualifying_session` opens Programs with no filters and finds the chart and three Qualifying Sessions for the most recently trained Program. An Active Session, an incomplete set and another person’s finish have no effect. An explicit link still opens an unused Program. `test_program_progress_prefers_a_followed_unpaused_program` keeps a paused, unfollowed or archived Program available after the current one.

`test_failed_adoption_preserves_plan_and_allows_exact_retry` verifies that two concurrent confirmations add one unstarted Run and the Finished Session still belongs to the original Run and Workout. `test_adoption_retries_preserve_finished_session_and_old_workout` verifies one session and 320 kg across both Runs. `test_same_day_runs_share_a_local_week_until_filtered` compares the weekly chart and table destinations after a legacy Programs link. Both keep the Program, Run, volume measure, custom dates, focused week and Program return link. It verifies 100 kg and 150 kg combine to 250 kg on a Helsinki Monday and deletion leaves the first start intact and 150 kg remaining. `tests/test_program_progress.py` checks archived Programs, multiple Workouts, local Monday grouping, inactive weeks, strength totals and owner isolation. `tests/test_cardio_plan_progress.py` checks weekly cardio duration, normalized distance, missing measurements, recorded zero calories, elapsed time, and counting a mixed session once. A full keyboard-only tour remains pending.

`test_finish_retry_and_last_session_deletion_retain_established_run_date` reloads Program Progress after deleting the only Finished Session and checks that the Run selector displays the second attempt’s local start date. The full abandon, retry and deletion sequence has HTTP coverage only.

`test_swim_efforts_after_plan_change_keep_original_units_across_progress` reloads an archived Workout after the Exercise changes to cycling. Weekly totals include 150 m, 0.1 km and 100 m as 0.35 km. All 440 seconds count, including 50 seconds without a known distance unit. This historical data case has service coverage only.

`test_remember_partial_hold_across_target_edits` checks one qualifying Program session for a single saved side. Supplementary schedules are outside this issue. This case has local SQLite coverage. Live PostgreSQL remains unverified.

`test_hold_workload` checks 52 seconds for the contributing week on Program progress. This series has ASGI coverage only.

`test_manual_supplementary_start_keeps_captured_role` retains the qualifying pre-start session in weekly totals. `test_optional_run_activity_and_access` verifies a Sunday Run start and denies another account access to the Finished Session. Local checks use SQLite. Live PostgreSQL remains unverified.

`test_standalone_progress_across_local_weeks` counts only one Program attempt alongside three independent finishes.
