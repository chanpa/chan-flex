# SESSION-01

## Current browser evidence

### Review and Finish (#446)

`test_dashboard_visit` resumes Practice at the same address. After discard it
offers Retry Workout for placement 4 and starts a distinct attempt.

### Active Session entry and navigation (#443)

`test_active_navigation_propagation` checks a failed start and retry, follows
the named conflict link back to the open attempt and verifies the direct
409 response. `test_exercise_guide_and_picker` checks the changed instructions
after switching. `test_adjust_strength_and_rest` saves and reloads a 1.25 kg
increment. Multiple older attempts are covered at the HTTP boundary.

### Session history and reports (#440)

`test_session_row_propagation` checks Resume on the Active Session’s own
link alongside a 682 kg Finished Session. After deleting a different attempt,
`test_session_history_links_summaries_deletion_and_empty_state` reopens the
surviving URL and logs 55 kg for seven reps.

### Dashboard and Current (#438)

`test_training_propagation` follows attempt IDs through the cover,
recommendation, shell and blocked availability dialog.
`test_retry_training_start` holds the start response on Dashboard and Current,
checks one saving announcement and a disabled busy button, then dismisses a
failed response and retries from the re-enabled button.

`test_session_history_links_summaries_deletion_and_empty_state` resumes the second attempt after deleting the first and logs 55 kg for 7 reps to reach All exercises logged.

`test_decide_later_follows_current_order` checks the switch icon and forward arrow for the next pending choice on a phone. After reordering, the link follows the changed order and preserves the in-progress squat entry.

`test_active_program_offers_resume_before_changing_availability` verifies the Resume workout destination and checks that its entire button stays on screen and is at least 44 px tall. `test_ui_created_workout_starts_resumes_and_blocks_cross_program_start` checks that Workout in progress names the existing Workout and restores its logged weight.

`test_exercise_guide_and_picker` checks How to, the diagram, keyboard switching and draft preservation at 390 and 1280 px in both themes. `test_discover_and_train_with_setup` verifies that the compatible choice is marked In your setup.

`test_ui_created_workout_starts_resumes_and_blocks_cross_program_start` reads the same Program progression in Workout options and the queue, opens Exercise order in reorder mode and resumes the same 42.5 kg set after leaving the Session. `test_catalog_workout_actions` verifies that an independent start omits Progression.

From Workout options, `test_adjust_strength_and_rest` opens Training preferences and saves a 1.25 kg increment. `test_mobile_mixed_session_records_repeated_cardio_and_strength` enters Workout notes, closes the dialog and finds the note on the Finished Session.

`test_focused_training` checks one visible weight editor and opens a second Exercise through Order on both phone and desktop. `test_ui_screenshots_training` compares all four logging baselines.

The earlier comparison sheets show the focused editor alongside c093222 in both themes with a Barbell setup and no prior history. `test_training_options_and_resume` checks a previous 62 kg × 11 result on a fresh installation at 390 px and an upgraded one at 1280 px. Switching themes preserves the draft set note. After logging, minimizing and resuming from Dashboard, the saved note survives reload. Main navigation is hidden on the phone.

| Sets | Phone | Desktop |
| --- | --- | --- |
| One | [390 × 844](../night-shift/sheets/active-one-390x844.webp) | [1280 × 900](../night-shift/sheets/active-one-1280x900.webp) |
| Three | [390 × 844](../night-shift/sheets/active-three-390x844.webp) | [1280 × 900](../night-shift/sheets/active-three-1280x900.webp) |

For #366, `test_catalog_workout_actions` starts directly, abandons, then finishes an independent Session with two scheduled copies. Both remain due. Starting and qualifying the evening placement changes only that copy to Upcoming at 390 and 1280 px.

`test_dashboard_trains_across_two_programs` opens Resume session on the matching placement and verifies the original Session URL. Starting a conflicting Workout opens a Resume dialog. The test checks Escape, focus return and successful resume at 390 and 1280 px.

`test_dashboard_visit` resumes the original URL after leaving the page and sees one Active Session.

`test_switch_between_same_name_walks` starts with shared and private Outdoor Walking alternatives at 390 px. It checks distinct button names, selects the shared walk, switches to the private walk, reloads and switches back. Each selection links to the corresponding Exercise from Workout detail.

`test_discover_and_train_with_setup` exercises both setups at 390 and 1280 px in Chromium on fresh and upgraded SQLite installations. It starts Full Body A with the matching Bench Press ready, switches to the other lift and resumes after reload.

`test_active_session_saves_rapid_moves_in_order` chooses an alternative during a delayed save and checks that one chosen card remains after rollback and on a fresh page. The other card retains its unsaved note and focus during rollback. `test_dashboard_trains_across_two_programs` checks independent one- and two-day advice, paused and restarted Runs, early starts, Active Session priority, cross-Program guard and abandonment at 390 and 1280 px. `test_dashboard_trains_across_two_programs` finishes Day C while Day A stays scheduled and Day D becomes next. `test_ui_created_workout_starts_resumes_and_blocks_cross_program_start` covers those rules from Workout pages. `test_mobile_mixed_session_records_repeated_cardio_and_strength` opens and reloads a mixed session with separate forms for repeated occurrences.

`test_follow_restore_and_start_a_catalog_program_on_mobile_and_desktop` previews Dumbbell Bench Press, follows, restores and selects it during training at both widths.

## Other evidence and remaining checks

### Dashboard and Current (#438)

The HTTP check `test_resume_only_my_active_sessions` verifies that both legacy
attempts remain reachable, another person’s attempt is absent from both
complete responses and its direct URL returns 404.
`test_standalone_progress_across_local_weeks` checks independent Resume and
saved effort counts.

`test_dashboard_bookmark_keeps_active_session_and_next_workout` checks Current also puts Resume before training choices. `test_standalone_progress_across_local_weeks` checks two of three saved efforts on Dashboard and the same Resume URL with elapsed time on Current.

`test_private_visit_keeps_selected_day_across_retry` checks a conflicting start, repeated handoff requests and access by another user.

`test_concurrent_start_blocks_completion` checks an Active Session prevents completion. `test_provisional_week_on_open_and_planned_program` checks provisional weeks, abandonment and deletion. `test_pause_guards_only_affected_training_and_keeps_rotation` checks direct starts and both detail pages while paused.

`test_dashboard_bookmark_keeps_active_session_and_next_workout` checks that both dashboard addresses show Resume for the same Active Session before Followed Programs after restarting a finished Workout. `test_new_session_belongs_to_a_provisional_program_run`, `test_abandoning_first_attempt_resets_provisional_start`, `test_finish_retry_and_last_session_deletion_retain_established_run_date` and `test_later_abandonment_preserves_established_start_date` verify Run membership and the tested lifecycle date rules. `test_existing_active_sessions_can_each_be_resolved` covers legacy simultaneous Active Sessions. `tests/test_exercise_types.py::test_migration_preserves_existing_programs_and_sessions_on_repeated_upgrade` verifies two owners, archived and followed Programs, exact preservation of session IDs, prescriptions, strength/cardio results over two upgrades, one initial Run per Program with history and no orphan/duplicate. `test_cardio_snapshot_survives_resume_plan_removal_and_archive` records against the original snapshot after plan removal. `test_choose_from_original_options_after_start_and_finish_without_choosing` checks that starting generates no sets for pending choices, later edits preserve captured targets, and unresolved groups contribute no skipped work. `test_simultaneous_choices_create_work_once` checks that competing choices create work once. `test_follow_choose_resume_and_switch_options` starts immediately and checks that choosing in place preserves entries in another card on mobile and desktop. `test_resume_from_detail_needs_no_new_choice` checks resume. `test_sample_and_followed_workouts_start_with_the_same_ordered_prescriptions` checks Outdoor Walking at position one with 1,200 seconds on day one and 600 on day two, both with `hh:mm:ss` units. Neither walk generates Session Sets. Each of the three strength occurrences has sets 1 and 2. Browser checks of these specific sample targets remain open. `test_choose_from_original_options_after_start_and_finish_without_choosing` chooses the removed second option after resuming, logs one of its three sets and reopens the original 3 × 12 target in history. `test_legacy_session_never_suggests_current_plan_reps` keeps a null snapshot through removal and Finish without showing today’s reps. These removal paths use ASGI. `test_resume_and_reorder_keep_recorded_cardio_without_a_prescription` resumes a removed run with no snapshot and shows the saved 15 minutes, distance of 2.5 and note without inferred units, targets or an edit form. A disposable Chromium check confirmed the read-only result at 390 and 1280 px.

`test_finish_retry_and_last_session_deletion_retain_established_run_date` abandons an initial attempt a week earlier, checks Ready to start, starts again and verifies the second start survives two Finish submissions and deletion. This exact retry sequence has HTTP coverage only.

`test_run_controls_across_dashboard_program_and_saved_workout` loads a saved Workout with Start, pauses from the Program and submits the stale action. It checks the 409 Resume message, no Active Session on Dashboard reload and Resume on all three pages. `test_empty_and_archived_workouts_have_no_start_across_views` also verifies a direct start after Program archive returns 409. These stale submissions use HTTP only.

`test_official_upgrade_review_preserves_history` starts before migration, resumes the same Session after upgrade and verifies the saved prescription and Run ID through both restart paths.

`test_follow_choose_resume_and_switch_options` resumes the captured Cycling option after a plan edit and starts again with two Dumbbell Bench Press sets ready. The removed and re-added Cycling option remains unresolved. Chromium covers 390 and 1280 px.

`test_single_performance_does_not_choose_for_a_new_group` logs a single lift and adds an alternative. The next start offers both choices without generating sets. Older snapshots without captured group IDs cannot distinguish a single lift from a selection and supply no preference. This case has HTTP coverage only.

`test_setup_defaults_resume_switch_and_remember_only_compatible_work` checks manual choice with no match, first compatible default, switching, resume after a preference change and priority for a compatible Remembered choice over an earlier option. These preference changes use HTTP.

`test_remember_partial_hold_across_target_edits` chooses after editing the plan and verifies the original 15 seconds, 10 kg and two sides. A later start uses 40 seconds, 15 kg and Right. This case has local SQLite coverage. Live PostgreSQL remains unverified.

`test_manual_supplementary_start_keeps_captured_role` blocks a competing start, preserves the captured role through reclassification and clears the abandoned provisional date. `test_optional_run_activity_and_access` blocks starts during pause. Local checks use SQLite. Live PostgreSQL remains unverified.

`test_private_standalone_resume_and_archived_workout_history` reopens the same two sets after adding another Exercise. `test_simultaneous_starts_create_at_most_one_active_session` races Library and Program requests and checks one redirect and one Resume conflict.

`test_catalog_session_survives_withdrawal` checks stale revision rejection, same-session retry, a conflicting copy start, recording 137 kg after withdrawal, private history and refusal of a new direct start. `test_catalog_workout_actions` starts with and without matching schedules at both widths. Local catalog checks use SQLite. PostgreSQL remains unverified locally.

`test_finished_session_keeps_name_and_progress_after_rename` resumes a second session after synchronizing an Official correction. It keeps the captured press name and 11-rep suggestion. This check uses SQLite and HTTP.

`test_retirement_keeps_training_but_blocks_distribution` logs a set and finishes a direct session after retirement. A new direct start fails with HTTP 409 while a previously copied Workout starts. Retirement-specific checks use service and HTTP tests only.

The full-page HTTP 409 response remains available without scripts. `test_simultaneous_starts_create_at_most_one_active_session`, `test_cardio_snapshot_survives_resume_plan_removal_and_archive` and `test_catalog_session_survives_withdrawal` check concurrent starts and retention after removal or withdrawal at the request/service boundary.

`test_move_unfinished_by_keyboard` opens Order and Reorder with Enter, moves Back Squat up and checks the first Exercise after reload. Physical keyboard and mobile device checks remain open.

`test_decide_later_follows_current_order` advances through three pending groups, wraps to the first, reorders and repeats, checking an unsaved weight and original choices remain available.
