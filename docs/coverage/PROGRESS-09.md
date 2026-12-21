# PROGRESS-09

## Current browser evidence

`test_overview_selection_survives_session_visit` verifies that browser Back from a Finished Session restores the selected week on both the chart and its table row.

`test_progress_chart_and_table_keep_the_return_path` starts at Program details at 1280 pixels and nested Workout details at 390 pixels. After switching tabs and reopening a week it follows Back to Program or Back to Workout to the original address. `e2e/test_cardio_plan_progress.py` checks that changing Program clears the Run selection on phone and desktop. `e2e/test_progress_visuals.py` compares tab screenshots at 390 and 1280 pixels in both themes, checks active tabs, chart label spacing, legend colors, hover and record markers. `test_contextual_progress_shortcuts_and_return_navigation` checks dashboard activity, Exercise/Workout/Program/Finished Session shortcuts, preselected views and return links on desktop and mobile in both themes.

`test_cardio_exercise_chart_selection_and_drilldown` verifies that Back restores the Exercise URL with Program, Workout, metric and selected efforts after a session visit.

## Other evidence and remaining checks

`test_program_progress_rejects_another_persons_program` rejects foreign and mismatched Runs.

`test_progress_legacy_and_canonical_tabs_preserve_only_origin_on_switch` checks full pages and partial forms, canonical actions and filter resets on tab and breadcrumb links. `test_progress_ignores_return_urls_outside_detail_pages` checks that Progress drops external and malformed addresses, Exercise search, Program lists and all three creation forms from navigation and filters. `test_return_links_do_not_grant_access_to_another_accounts_plan` checks 404 responses for another person’s Program and Workout. `tests/test_progress_shortcuts.py::test_training_details_link_to_filtered_progress_and_back` verifies filtered URLs and return paths. `test_shared_exercise_progress_shows_only_current_users_history` opens the canonical shortcut with an empty personal view and a return link, then checks that another account’s performance cannot make the Exercise searchable. Existing `tests/test_program_progress.py::test_program_progress_rejects_another_persons_program`, `tests/test_workout_progress.py::test_workout_progress_rejects_another_persons_workout` and `tests/test_web_flows.py::test_user_cannot_read_or_change_another_users_session` verify altered plan/session selections are rejected. Pending manual visual check: open Overview, Exercises, Workouts and Programs and confirm the canonical paths are `/progress`, `/progress/exercises`, `/progress/workouts` and `/progress/programs`; each view should show `/ Progress` or `/ Progress / <current tab>` as the breadcrumb, with one shared tab strip, selected tab highlighted, and no separate large Progress heading. Change each page’s filters and confirm HTMX updates leave the shared tabs intact without adding a duplicate.

`test_publication_excludes_personal_selections_and_training` denies another account access to rating writes and history and checks the owner preview, public listing and unchanged published snapshot. This privacy check uses ASGI.

`test_private_standalone_resume_and_archived_workout_history` verifies a return link to the archived Library Workout and excludes its history from another account.
