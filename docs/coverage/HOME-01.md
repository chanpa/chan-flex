# HOME-01

## Current browser evidence

### Integrated verification (#447)

`test_session_row_propagation` follows the same 682 kg attempt from
Recent Sessions and the day dialog. The changed title and shadow revert
while View all keeps its destination and appearance.

### Session history and reports (#440)

`test_session_row_propagation` checks the same attempt URL and 682 kg
total under Recent Sessions and inside Today. Both reflect temporary row
markup and styling edits while View all keeps its label, address and style.
Escape returns focus to Today.

### Schedules and visits (#439)

From Dashboard, `test_schedule_propagation` assigns Lift to Friday and
opens the matching local day. Its link opens the Regular placement.
Current shows Lift on Friday. Escape returns focus to that day.
Both views show the due, upcoming and on-demand placements, including
the Program name and reminder actions. Today opens the completed session
with its local finish time. Its photo width and row gap follow the same
source changes as Recent Sessions. Escape restores focus to Today.

### Dashboard and Current (#438)

`test_training_propagation` checks three Programs, one standalone Workout and
two private Exercises, then all three Create destinations from Dashboard and
Current. The separate empty account keeps Create Program. The populated
account checks a scheduled lead alongside a different Next Workout, a paused
Program and a resumable attempt. `test_dashboard_visit` finds both paired
finishes in Recent sessions and in the same four-session day.
`test_create_stays_open_when_training_script_arrives` opens Create on both
views before the script loads, checks that New Program remains visible in
the dialog and verifies that Escape returns focus to Create.

### Site shell and account controls (#428)

`test_account_keyboard_and_saved_values` edits the Dashboard account
sheet at 390 and 1280 px. After dismissal and a rejected goal of eight,
reopening shows four. The test changes the submission in transit to the
real server. Reopening immediately and after reload shows the committed
six sessions, 1.25 kg step, ten seconds and enabled cues.
`test_weekly_goal_and_day_links` saves from the goal ring and checks focus
returns there. `test_account_preferences_keep_settings_context` preserves
an unsaved time zone during a rejected save and successful retry.
`test_settings_announces_native_save` delays each native increment and timer
POST and checks that the submitting form disables its button and announces
“Saving…”. During training, `test_adjust_strength_and_rest` and
`test_mobile_hold_and_cardio` check “Increment saved” and “Timer settings
saved” respectively.

`test_dashboard_trains_across_two_programs` checks that the Start icon appears at 431 px and the compact 430 px layout keeps the button label visible.

`test_dashboard_visit` checks the Upcoming disclosure icon before expanding the reminders.

At 390 and 1280 px, `test_dashboard_shortcuts_and_empty_state` checks the ordered counts `[1, 0, 0]` for Programs, Workouts and Exercises and their respective links to `/programs/mine`, `/workouts` and `/exercises`. The seeded Workout placement and shared Exercises do not count toward the personal collections.

The same journey checks the local date, Program name, ticking clock, zero saved efforts and a progress bar with a maximum of three. Resume workout and the Program’s Resume session open the same attempt. Two finished attempts appear in Recent sessions and the first opens its summary. The test checks the New Program link and the empty account’s Go to Library link.

`test_tendon_health` checks that the featured start action stays in the viewport above the supplementary Program at both widths. It checks the same Next Workout and rest advice before following and after a Wall Sit finish. It expands Upcoming to check the three-day return and the other routine’s unchanged first date.

`test_dashboard_visit` starts Lift directly with two reminders due, then uses Pair workouts to place Practice before Lift and omit the other copy. After finishing Lift, Completed today links to that attempt and the next Workout has a Preview link.

`test_featured_workout_and_current_schedule` checks three sets, an estimate of about three minutes and the featured Preview destination. Opening Program options reveals management controls below Preview. In Current, the test assigns Monday, checks its color changes, clears the draft and saves a fresh assignment. Reopening Monday restores keyboard focus and the assigned color. Clear schedule removes the saved assignment. `test_ui_screenshots_training` compares the Dashboard with a fixed Session clock in both themes at 390 and 1280 px.

`test_dashboard_trains_across_two_programs` checks that matching scheduled and next Workouts share one start action, other Workouts remain available and an Active Session precedes the Program cards. It exercises manual starts, wrapping, rest dates and early starts across two Programs. `test_pause_resume_current_programs` checks the dashed paused card, rounded corners and restored suggestion after Resume.

`test_contextual_progress_shortcuts_and_return_navigation` checks Current streak, eight weekly bars and the Activity link to `/progress?range=1y`. `test_cardio_only_finish_updates_dashboard_and_overview` follows that link, verifies the local day count on the annual calendar and opens the recorded walk.

`e2e/test_weekly_goal.py::test_weekly_goal_and_day_links` saves a one-session goal, weight increment, countdown and cues together from the Dashboard ring. It checks feedback, focus return and today’s completion check. The day dialog shows the completed count, cover and time, and links to the scheduled Workout with its Program name. Opening a Session and going Back restores the dialog. Going Back again restores focus to the day. The test also checks populated and empty trend links in Chromium at 390 and 1280 px in both themes. `test_account_links_without_javascript` follows the ring to the full Settings page and saves a goal there.

## Other evidence and remaining checks

### Site shell and account controls (#428)

`test_training_preferences_are_atomic` checks the server returns the
committed values and rejects invalid changes without modifying the
previously saved account settings.

`test_short_sessions_keep_elapsed_time_and_fractional_loads_until_display` checks that the weekly goal adds two 45-second sessions and their 0.125 kg loads before displaying 2 min and 0.25 kg.

`test_calendar_reads_only_qualifying_finishes_in_the_local_year` checks eight Monday-based trend counts, including empty weeks and two finishes in one week. `test_dashboard_orders_by_session_activity_and_finish_order` checks Program order by training activity, name and ID, then confirms unchanged order and Next Workout on Dashboard and Current after a Standalone start and finish.

`test_mixed_workload_counts_one_choice_and_estimates_both_sides` checks five sets, 15 minutes of Cardio and a 22-minute estimate for a mixed Workout. `test_cardio_without_duration_does_not_invent_an_estimate` omits an estimate for a distance-only target. `test_published_workload_only_shows_totals_common_to_all_choices` checks how differing alternatives affect the displayed workload while estimates keep the first option’s duration, unless an effort is missing a duration.

`test_rest_counts_full_local_days_in_this_run` checks a late Sunday UTC finish counts as Monday in Helsinki, Wednesday advice expires Thursday and a restored Run starts fresh. `test_schedule_recurs_on_local_weekdays_without_catch_up` covers Helsinki Monday and Thursday with no Tuesday carryover.

`test_restore_keeps_settings_saved_before_archive` finishes a Workout on Monday after restore and checks the Today’s workout label and the recommended return date against the last accepted settings in each commit order. `test_dashboard_bookmark_keeps_active_session_and_next_workout` checks one redirect from `/u/dash` to `/` and the same Next Workout on both paths. Its Resume session link points to the active Workout and names it even when a different Workout is suggested. `test_landing_page_and_protected_routes` checks Discover and New Program links on both paths with no training history. Bookmark coverage uses HTTP tests.

`test_dashboard_suggests_the_next_trainable_workout` checks Dashboard and Current suggest Workout D after C, wrap to the first Workout after D and suggest D again after deleting that finish. `tests/test_progress_shortcuts.py::test_dashboard_activity_matches_progress_qualifying_local_dates` compares the same local day count on Dashboard and Overview. `test_dashboard_leaves_old_sets_and_cardio_results_unloaded` checks that a recent swim beats an older best while the Dashboard skips an unrelated older mixed Session’s sets and Cardio details. `test_dashboard_counts_records_from_a_single_completed_side` verifies that the Dashboard and Sessions agree on a new record after finishing only one side, with zero complete sets. `test_restart_keeps_yesterdays_activity_but_resets_next_workout` checks that yesterday’s finish still counts and orders the restarted Program ahead of an untrained one while Next Workout resets to the first trainable Workout.

`test_run_controls_across_dashboard_program_and_saved_workout` compares Ready, provisional and established weeks, Pause and Resume, and Start links after each reload. `test_empty_and_archived_workouts_have_no_start_across_views` checks that the Dashboard omits empty and archived starts and removes archived Programs. These comparisons use HTTP. The existing Chromium journeys cover compact layout.

`test_manual_supplementary_start_keeps_captured_role` keeps Next lift and the Sunday return date after Friday’s optional finish. `test_optional_run_activity_and_access` shows no Next Workout in a Supplementary-only Run. Local checks use SQLite. Live PostgreSQL remains unverified.

`test_oldest_first_manual_archive_and_no_invented_history` compares due dates and verifies one start per placement. `test_manage_supplementary_reminder` expands Upcoming and disables a deferred reminder. Overdue ordering is covered through HTTP.

`test_same_name_reminders_credit_selected_day` checks links and Start labels omit day numbers for two same-name copies due together. Finishing Day 3 leaves Day 2 due. This case uses HTTP.

`test_standalone_progress_across_local_weeks` checks two of three saved efforts on Dashboard and the same Resume destination and elapsed timer on Current. Monday’s independent training leaves Wednesday’s suggested return date intact. `test_dashboard_visit` leaves Lift next and both Supplementary copies due after independent training.

`test_catalog_session_survives_withdrawal` finds the active independent attempt on the dashboard after the author withdraws the listing. Local catalog checks use SQLite. PostgreSQL remains unverified locally.

Local Tendon Health checks use SQLite. Browser checks use Chromium at 390 and 1280 pixels. PostgreSQL remains unverified locally.

[Before Night Shift](../night-shift/README.md) records the passing access and Dashboard journeys and both themes at 390 and 1280 px. The comparison checklist tracks pending redesign checks by issue.

`tests/test_weekly_goal.py` checks the default of four, account isolation, saving seven, rejecting invalid values and upgrading SQLite with older inserts. A disposable PostgreSQL 17 upgrade from `20261225_weight_step` also gave an existing user and a later legacy insert four and preserved a saved six on a repeat upgrade. Keep the extra column during application rollback to retain preferences.
