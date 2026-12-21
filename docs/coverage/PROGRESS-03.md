# PROGRESS-03

## Current browser evidence

At 390 and 1280 px, `test_progress_controls_and_scoped_records` switches measure, searches the Exercise picker, checks no matches and selects Back Squat. The record panel clears the previous Exercise’s awards. `test_cardio_exercise_chart_selection_and_drilldown` opens Filter on mobile, combines Program and Workout scope and checks that Back restores the Progress navigation and selected effort.

`test_contextual_progress_shortcuts_and_return_navigation` follows a shared Exercise to its preselected personal Progress view and back. The narrow-screen Chromium journey searches for the Exercise, selects it, applies Program and Workout filters, and opens a Finished Session. See PROGRESS-10 for the cardio filter and drill-down journey.

`test_progress_visuals` selects the 62 kg record with Enter, inspects the matching row and opens the correct Finished Session. Compared Exercise Progress with the pinned study at 390 and 1280 px in both themes. The phone puts the chart before the totals. Production keeps full range and placement filters, a horizontally scrollable chart and records alongside the contributing sets.

## Other evidence and remaining checks

`tests/test_exercise_progress.py::test_exercise_progress_combines_repeated_occurrences_per_session` verifies one search result across repeated occurrences, one point per session, independent maxima and actual Session Set details. `test_history_search_excludes_later_additions_until_performed_and_finished` checks that adding an Exercise, leaving its sets incomplete and logging a set during an Active Session all leave it out of search until the performed session finishes. `test_exercise_progress_search_filters_archived_program_and_date_range` verifies name search, archived Program and Workout filters, range selection, and links to the Finished Session. `tests/test_progress_shortcuts.py::test_shared_exercise_progress_shows_only_current_users_history` verifies an empty personal state does not expose another account's plan, workout or performance. `tests/test_alternative_progress.py::test_progress_tracks_performed_alternatives_across_plan_edits` checks that only performed alternatives appear in search and that the press chart excludes the other strength option’s 50 kg session. `test_repeated_exercise_records_agree_with_overview_after_deleting_baseline` checks one point per metric across a 110 kg single and a separate occurrence of 90 kg for ten reps.

`test_restart_and_adoption_keep_reviewed_alternatives_and_records` exercises both sources. A change to an alternative’s Exercise type rejects adoption and preserves the original Workout. After adoption a 45 kg set beats the prior 40 kg best while history keeps the earlier name. `test_finished_session_keeps_name_and_progress_after_rename` checks the previous label in history and the performance under the new label in Progress.

`test_separate_hold_prescription` opens progress for the private hold and checks the Left result appears as 33 seconds. This case has local SQLite coverage. Live PostgreSQL remains unverified.

`test_hold_records` checks workload and the best successful and unrestricted weights in Exercise history. `test_private_cardio_rating` verifies the saved rating beside the cardio effort. These progress views have ASGI coverage only for ratings and holds.

`test_standalone_progress_across_local_weeks` finds all four attempts on both Exercise charts and excludes the Program baseline with a Library Workout filter.
