# PROGRESS-09

## Current browser evidence

### Progress charts and attempts (#442)

`test_cardio_exercise_chart_selection_and_drilldown` checks the selected pace,
filters, marker and two saved notes after Back. `test_progress_filter_history`
checks that browser storage omits session identifiers and training content.

### Progress filters and calendar (#441)

`test_progress_subject_picker_updates_results` selects a different Program
and Workout, checks the URL, empty results and keyboard focus, then
returns to populated history. `test_progress_filter_history` starts from a
saved address, counts one HTMX request per change and compares weekly
and monthly URLs, controls and charts through Back and Forward. The
account menu stays closed. Browser storage contains neither an HTMX
snapshot nor the sample Workout name or session identifier.

`test_past_programs` opens a previous Run from a Program, clears it with
Home and selects a Run with ArrowDown. The URL follows both changes.
At 390 px focus returns to Filter when the Run selector collapses.
At both widths the replacement Run selector keeps focus after selection.

### Session history and reports (#440)

`test_finished_report` follows a selected Workout attempt to its report,
checks Back to Progress restores the selected address and visible details,
then uses Back from a report opened in Session history and checks the
original link regains focus. `test_saved_result_propagation` follows the
100 m record to Exercise Progress and verifies the exact return address.

### Dashboard and Current (#438)

`test_contextual_progress_shortcuts_and_return_navigation` checks the streak,
eight weekly bars and the annual Activity destination.
`test_weekly_goal_and_day_links` follows populated and empty bar links at both
viewport sizes in light and dark themes. `test_dashboard_visit` confirms both
paired report links in the focused week.

### Workout details and next targets (#437)

`test_workout_propagation` checks both Workout IDs and exact Progress return
paths before and after cancelling next targets. It follows the private
Exercise from Progress search and checks the selected heading and chooser keep
the same name and privacy label.

`test_cardio_milestone_across_exercise_overview_and_finished_session` follows a 100 m record to the Duration chart and returns to the originating Session.

`test_progress_steps_through_filtered_attempts` checks that a point and its session link retain a custom range and original session on Exercises and Workouts. `test_progress_back_restores_selection_and_keeps_account_controls` checks Back after a measure change at 390 px.

`test_overview_selection_survives_session_visit` verifies that browser Back from a Finished Session restores the selected week on both the chart and its table row.

`test_progress_chart_and_table_keep_the_return_path` starts at Program details at 1280 px and nested Workout details at 390 px. After switching tabs and reopening a week it follows Back to Program or Back to Workout to the original address. `test_cardio_workout_and_program_progress_filters_and_drills_into_session` checks that changing Program clears the Run selection at both widths.

`test_progress_visuals` compares the tab strip across all four Progress pages, selected links and breadcrumb spacing at 390 and 1280 px in both themes. `test_contextual_progress_shortcuts_and_return_navigation` checks the Dashboard streak, eight weekly bars and Activity link to `/progress?range=1y`. It checks the Back to Workout icon above the tabs and follows filtered shortcuts and return links from Exercise, Workout, Program and Finished Session details.

`test_cardio_exercise_chart_selection_and_drilldown` verifies that Back restores the Exercise URL with Program, Workout, metric and selected efforts after a session visit.

## Other evidence and remaining checks

HTTP cases `test_program_progress_rejects_another_persons_program`,
`test_workout_progress_rejects_another_persons_workout` and
`test_shared_exercise_progress_shows_only_current_users_history` check account
boundaries.

`test_progress_ignores_return_urls_outside_detail_pages` also checks the saved and published Workout and Exercise collections and the older addresses for private Exercises and Discover Workouts.

`test_program_progress_rejects_another_persons_program` rejects foreign and mismatched Runs.

`test_progress_legacy_and_canonical_tabs_preserve_only_origin_on_switch` checks full pages and partial forms, canonical actions and filter resets on tab and breadcrumb links. `test_progress_ignores_return_urls_outside_detail_pages` checks that Progress drops external and malformed addresses, Exercise search, Program lists and all three creation forms from navigation and filters. `test_return_links_do_not_grant_access_to_another_accounts_plan` checks 404 responses for another person’s Program and Workout. `tests/test_progress_shortcuts.py::test_training_details_link_to_filtered_progress_and_back` verifies filtered URLs and return paths. `test_shared_exercise_progress_shows_only_current_users_history` opens the canonical shortcut with an empty personal view and a return link, then checks that another account’s performance cannot make the Exercise searchable. Existing `tests/test_program_progress.py::test_program_progress_rejects_another_persons_program`, `tests/test_workout_progress.py::test_workout_progress_rejects_another_persons_workout` and `tests/test_web_flows.py::test_user_cannot_read_or_change_another_users_session` verify altered plan/session selections are rejected. Check that changing each tab’s filters leaves one tab strip and the matching breadcrumb after the partial page update.

`test_publication_excludes_personal_selections_and_training` denies another account access to rating writes and history and checks the owner preview, public listing and unchanged published snapshot. This privacy check uses ASGI.

`test_private_standalone_resume_and_archived_workout_history` verifies a return link to the archived Library Workout and excludes its history from another account.
