# HOME-01

## Current browser evidence

`test_dashboard_shortcuts_and_empty_state` checks the local date, effort totals, Program label, ticking elapsed time, personal counts and destinations, recent attempt links, Create menu and Progress trend at 390 and 1280 px. Training precedes recent attempts and the trend moves alongside them on desktop.

`test_tendon_health` checks the same Next Workout and rest advice before following and after a Wall Sit finish. It expands Upcoming to check the three-day return and the other routine’s unchanged first date.

`test_dashboard_visit` checks the link to today’s qualifying finish and the next rotation preview. It starts Lift directly with two reminders due, then expands the visit controls to put Day 4 first and omit Day 3.

`test_dashboard_shortcuts_and_empty_state` checks the dashboard links to New Program, Browse Exercises and Go to Library (/programs) for an empty account.

`test_dashboard_trains_across_two_programs` checks the compact Program header, return calendar and early start guidance, matching reasons share one button and different suggestions stay available. `test_pause_resume_current_programs` checks the dashed paused card border and rounded lower corners and that dashboard suggestions disappear and the same suggestion returns at both widths. `test_dashboard_trains_across_two_programs` checks the Active Session above all Followed Programs, quick starts, independent Next Workout suggestions, manual skip-ahead, wrapping, abandonment, recency after training and after adding a Workout, and Discover at 390px and 1280px. `test_dashboard_shortcuts_and_empty_state` checks counts, planning links, resume, and recent history. `test_contextual_progress_shortcuts_and_return_navigation` and `test_cardio_only_finish_updates_dashboard_and_overview` check calendar navigation and counts.

`e2e/test_weekly_goal.py::test_weekly_goal_and_day_links` saves a one-session goal, weight increment, countdown and cues together from the Dashboard ring, checks feedback, focus return and today’s completion check and schedule, opens the matching Session and restores the dialog and keyboard focus with Back. It checks populated and empty trend links in Chromium at 390 and 1280 px in both themes. Compared the week, day and Settings with Night Shift at both sizes in both themes. `test_account_links_without_javascript` follows the ring to the full Settings page and saves a goal there. The page keeps individual saves for time zone, goal, weight step and timer settings. The day dialog shows the local completion time and uses a labeled Close button. A dot marks scheduled dates and an outline marks selection.

## Other evidence and remaining checks

`test_calendar_reads_only_qualifying_finishes_in_the_local_year` checks eight Monday-based trend counts, including empty weeks and two finishes in one week. `test_dashboard_orders_by_session_activity_and_finish_order` confirms unchanged order and Next Workout on Dashboard and Current after a Standalone start and finish. `test_optional_run_activity_and_access` checks both pages omit a regular suggestion for a Supplementary-only Program.

Compared Dashboard (Resume, next Workout and new account) and Current with Night Shift at 390 × 844 and 1280 × 900 in both themes. The featured Workout uses its cover or the Program fallback, with workload, estimated minutes and Preview before plan management. Other Workouts remain available through a disclosure. The annual calendar shares the Activity panel. Recent rows keep status alongside the thumbnail and results. The four Linux Dashboard baselines use a frozen Session clock.

`test_rest_counts_full_local_days_in_this_run` checks a late Sunday UTC finish counts as Monday in Helsinki, Wednesday advice expires Thursday and a restored Run starts fresh. `test_schedule_recurs_on_local_weekdays_without_catch_up` covers Helsinki Monday and Thursday with no Tuesday carryover.

`test_restore_keeps_settings_saved_before_archive` finishes a Workout on Monday after restore and checks Scheduled today and the recommended return date against the last accepted settings in each commit order. `test_dashboard_bookmark_keeps_active_session_and_next_workout` checks one redirect from `/u/dash` to `/` and the same Next Workout on both paths. `test_landing_page_and_protected_routes` checks Discover and New Program links on both paths with no training history. Bookmark coverage uses HTTP tests. `tests/test_dashboard_suggestions.py` checks finish order, deletion fallback, trainable versus empty Workouts, name and identity tie-breakers, and ordering by activity independently of Program edit timestamps. `tests/test_progress_shortcuts.py::test_dashboard_activity_matches_progress_qualifying_local_dates` compares rendered counts. `test_dashboard_leaves_old_sets_and_cardio_results_unloaded` observes that Dashboard loads neither detail from a mixed session outside the calendar and recent history. `test_restart_keeps_yesterdays_activity_but_resets_next_workout` checks that yesterday’s finish still counts and orders the restarted Program ahead of an untrained one while Next Workout resets to the first trainable Workout. Browser coverage uses Chromium.

`test_run_controls_across_dashboard_program_and_saved_workout` compares Ready, provisional and established weeks, Pause and Resume, and Start links after each reload. `test_empty_and_archived_workouts_have_no_start_across_views` checks that the Dashboard omits empty and archived starts and removes archived Programs. These comparisons use HTTP. The existing Chromium journeys cover compact layout.

`test_manual_supplementary_start_keeps_captured_role` keeps Next lift and the Sunday return date after Friday’s optional finish. `test_optional_run_activity_and_access` shows no Next Workout in a Supplementary-only Run. Local checks use SQLite. Live PostgreSQL remains unverified.

`test_oldest_first_manual_archive_and_no_invented_history` compares due dates and verifies one start per placement. `test_manage_supplementary_reminder` expands Upcoming and disables a deferred reminder. Overdue ordering is covered through HTTP.

`test_same_name_reminders_credit_selected_day` checks links and Start labels omit day numbers for two same-name copies due together. Finishing Day 3 leaves Day 2 due. This case uses HTTP.

`test_standalone_progress_across_local_weeks` checks the Sunday dashboard count and Wednesday rest advice after Monday independent training. Chromium’s `test_dashboard_visit` leaves Lift next and both Supplementary copies due.

`test_catalog_session_survives_withdrawal` finds the active independent attempt on the dashboard after the author withdraws the listing. Local catalog checks use SQLite. PostgreSQL remains unverified locally.

Local Tendon Health checks use SQLite. Browser checks use Chromium at 390 and 1280 pixels. PostgreSQL remains unverified locally.

[Before Night Shift](../night-shift/README.md) records the passing access and Dashboard journeys and both themes at 390 and 1280 px. The comparison checklist tracks pending redesign checks by issue.

`tests/test_weekly_goal.py` checks the default of four, account isolation, saving seven, rejecting invalid values and upgrading SQLite with older inserts. A disposable PostgreSQL 17 upgrade from `20261225_weight_step` also gave an existing user and a later legacy insert four and preserved a saved six on a repeat upgrade. Keep the extra column during application rollback to retain preferences.
