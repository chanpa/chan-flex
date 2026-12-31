# PROGRESS-03

## Current browser evidence

### Integrated verification (#447)

`test_progress_propagation` compares Exercise full HTML, Custom and 4W
fragments with the rendered view. Each swap sends one request, updates
the URL and removes stale content before and after the shared edit. Back
fetches the previous selection as a full page and restores Custom.

### Progress charts and attempts (#442)

`test_repeated_hold_attempt_keeps_positions_sides_and_notes` checks the recorded
positions, separate sides and saved notes in the selected attempt.
`test_retry_exercise_metric_with_attempt_selected` keeps 62 kg visible after a
failed switch and reaches 682 kg on retry.

### Progress filters and calendar (#441)

`test_exercise_progress_search_filters_metrics_and_drills_into_history`
checks matching URLs, selected values and four, three and two attempts as
Program and Workout filters narrow results. `test_progress_controls_and_scoped_records`
checks an empty picker search and switches to Back Squat.
`test_retry_chart_measure_after_failed_response` checks rollback to Sessions,
visible feedback and retry after a failed Volume request.

`test_retry_exercise_after_network_failure` drops a Back Squat request in
Chromium. It checks the original Bench Press URL and heading, Exercise,
Program and Workout values, enabled metric and error feedback. Retrying
selects Back Squat and clears both scopes.

`test_exercise_scope_focus_after_swap` selects Program and Workout by
keyboard at 390 and 1280 px. Each replacement retains focus. Clearing
Program returns focus to Filter on phones and keeps it on Program on desktop.

### One-line input dialog (#427)

`test_shared_input_dialog_change` opens Choose exercise on Exercise
Progress and compares its screenshot before, during and after a
shared style edit at 390 and 1280 px in light and dark. An unmatched
search reveals the empty result. Close restores focus without a form
submit or URL change. `test_progress_controls_and_scoped_records`
selects Back Squat from the results on phone and desktop.

`test_chart_dates_after_delayed_font_load` holds the local fonts until the phone plot has rendered. It checks that 2 December fits after font loading and the same dates appear after resizing back to 390 px.

`test_repeated_hold_attempt_keeps_positions_sides_and_notes` selects a timed point and checks two separate positions, the left and right sides, fractional loads, literal note text, discomfort including zero, and disabled step controls for a single attempt. The table keeps the note.

`test_progress_all_history_preserves_subject` restores the same Exercise from a range without results.

At 390 and 1280 px, `test_progress_controls_and_scoped_records` switches measure, searches the Exercise picker, checks no matches and selects Back Squat. The record panel clears the previous Exercise’s awards. `test_cardio_exercise_chart_selection_and_drilldown` opens Filter on mobile, combines Program and Workout scope and checks that Back restores the Progress navigation and selected effort.

`test_contextual_progress_shortcuts_and_return_navigation` follows a shared Exercise to personal Progress and back. At 390 px, `test_exercise_progress_search_filters_metrics_and_drills_into_history` searches for Playwright Bench, opens Bench Press and checks 62 kg in compact history and the table. It checks the Finished Session link destination without following it. Selecting Browser Test Program removes the 58 kg session. Selecting Browser Test Workout also removes the 56 kg session. The journey checks each selection, URL, remaining sets and chart point count, then reopens Show table and checks two rows including 62 kg. The picker, filter and table icons are a visual check.

`test_progress_visuals` checks the record star and its single-line title in both themes at 390 and 1280 px. Focusing it reveals 62 kg. Enter opens the matching row and Back from the Finished Session restores the selected row in view.

## Other evidence and remaining checks

`test_fractional_load_in_exercise_chart_and_record` checks chart, markers and records at 12.25, 12.125 and 12.0625 kg, including the volume for five reps.

`tests/test_exercise_progress.py::test_exercise_progress_combines_repeated_occurrences_per_session` verifies one search result across repeated occurrences, one point per session, independent maxima and actual Session Set details. `test_history_search_excludes_later_additions_until_performed_and_finished` checks that adding an Exercise, leaving its sets incomplete and logging a set during an Active Session all leave it out of search until the performed session finishes. `test_exercise_progress_search_filters_archived_program_and_date_range` verifies name search, archived Program and Workout filters, range selection, and links to the Finished Session. `tests/test_progress_shortcuts.py::test_shared_exercise_progress_shows_only_current_users_history` verifies an empty personal state does not expose another account's plan, workout or performance. `tests/test_alternative_progress.py::test_progress_tracks_performed_alternatives_across_plan_edits` checks that only performed alternatives appear in search and that the press chart excludes the other strength option’s 50 kg session. `test_repeated_exercise_records_agree_with_overview_after_deleting_baseline` checks one point per metric across a 110 kg single and a separate occurrence of 90 kg for ten reps.

`test_restart_and_adoption_keep_reviewed_alternatives_and_records` exercises both sources. A change to an alternative’s Exercise type rejects adoption and preserves the original Workout. After adoption a 45 kg set beats the prior 40 kg best while history keeps the earlier name. `test_finished_session_keeps_name_and_progress_after_rename` checks the previous label in history and the performance under the new label in Progress.

`test_separate_hold_prescription` opens progress for the private hold and checks the Left result appears as 33 seconds. This case has local SQLite coverage. Live PostgreSQL remains unverified.

`test_hold_records` checks workload and the best successful and unrestricted weights in Exercise history. `test_private_cardio_rating` verifies the saved rating beside the cardio effort. These progress views have ASGI coverage only for ratings and holds.

`test_standalone_progress_across_local_weeks` finds all four attempts on both Exercise charts and excludes the Program baseline with a Library Workout filter.
