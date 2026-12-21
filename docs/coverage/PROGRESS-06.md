# PROGRESS-06

## Current browser evidence

`test_progress_controls_and_scoped_records` switches Program chart measures and checks the adjacent records panel on desktop and Run disclosure on mobile. `test_cardio_workout_and_program_progress_filters_and_drills_into_session` expands Filter on phones before comparing Runs.

#383 covers PROGRESS-06, PROGRESS-08 and PROGRESS-09. `test_cardio_workout_and_program_progress_filters_and_drills_into_session` verifies the paused Run and selected week on both chart and table after Back. It selects a week without sessions by touch at 390 pixels and Enter at 1280 pixels, checks the empty detail and no matching row, then changes Program. `test_progress_visuals` checks long-range date spacing. Phone and desktop comparisons in both themes retained explicit Run and date selectors and full history tables alongside recorded totals. Exercise records remain covered separately by PROGRESS-07, PROGRESS-10 and PROGRESS-11.

`e2e/test_cardio_plan_progress.py` checks distinct same-day Runs on an archived Program, an empty Run, 1.25 km and scoped chart and table links at 390 and 1280 pixels. `test_program_progress_shows_weekly_chart_table_and_session_drilldown` checks strength volume and session count on mobile. `e2e/test_cardio_plan_progress.py` switches a custom range to Cardio distance, checks the chart and table, opens a week and verifies its session list scrolls into view, and follows a Finished Session link (also PROGRESS-08–09).

## Other evidence and remaining checks

`test_failed_adoption_preserves_plan_and_allows_exact_retry` verifies that two concurrent confirmations add one unstarted Run and the Finished Session still belongs to the original Run and Workout. `test_adoption_retries_preserve_finished_session_and_old_workout` verifies one session and 320 kg across both Runs. `test_same_day_runs_share_a_local_week_until_filtered` compares the weekly chart and table destinations after a legacy Programs link. Both keep the Program, Run, volume measure, custom dates, focused week and Program return link. It verifies 100 kg and 150 kg combine to 250 kg on a Helsinki Monday and deletion leaves the first start intact and 150 kg remaining. `tests/test_program_progress.py` checks archived Programs, multiple Workouts, local Monday grouping, inactive weeks, strength totals and owner isolation. `tests/test_cardio_plan_progress.py` checks weekly cardio duration, normalized distance, missing measurements, recorded zero calories, elapsed time, and counting a mixed session once. A full keyboard-only tour remains pending.

`test_finish_retry_and_last_session_deletion_retain_established_run_date` reloads Program Progress after deleting the only Finished Session and checks that the Run selector displays the second attempt’s local start date. The full abandon, retry and deletion sequence has HTTP coverage only.

`test_swim_efforts_after_plan_change_keep_original_units_across_progress` reloads an archived Workout after the Exercise changes to cycling. Weekly totals include 150 m, 0.1 km and 100 m as 0.35 km. All 440 seconds count, including 50 seconds without a known distance unit. This historical data case has service coverage only.

`test_remember_partial_hold_across_target_edits` checks one qualifying Program session for a single saved side. Supplementary schedules are outside this issue. This case has local SQLite coverage. Live PostgreSQL remains unverified.

`test_hold_workload` checks 52 seconds for the contributing week on Program progress. This series has ASGI coverage only.

`test_manual_supplementary_start_keeps_captured_role` retains the qualifying pre-start session in weekly totals. `test_optional_run_activity_and_access` verifies a Sunday Run start and denies another account access to the Finished Session. Local checks use SQLite. Live PostgreSQL remains unverified.

`test_standalone_progress_across_local_weeks` counts only one Program attempt alongside three independent finishes.
