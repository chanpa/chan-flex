# PLAN-01

## Current browser evidence

`test_featured_workout_and_current_schedule` checks the featured workload, estimated time, Preview destination and placement above management. From Current on a phone it saves Monday in a dialog, stays on Current, opens that day with Monday focused and clears the assignment. `test_dashboard_trains_across_two_programs` checks the scheduled and next suggestions and opens other trainable Workouts at 390 and 1280 px.

`test_empty_program_recovery` corrects decimal duration and rest days separately at 390 px, then checks one saved Program with the selected cover, equipment, progression, duration and rest. `test_back_after_saving_populated_draft` returns to Library after saving and reopens the scheduled Monday Workout on Forward.

The populated Program test also submits fractional rest days with recovery collapsed. It checks that the section reopens with the field’s error, Monday stays selected, and Forward restores the saved placement and its private Exercise after correction. The empty Program and template tests check Back and Forward after saving, too.

For #372, `test_nested_program_builder` cancels a preview and a nested edit, corrects a missing name, saves a mixed Program and reopens Current. The editor matches the reference cover and action layout at 390 and 1280 in light and dark. Production adds an expandable settings group and retains account and breadcrumb controls.

`test_pause_resume_current_programs` starts the same suggested placement from Current as on Dashboard, then pauses and resumes a personal Program and a catalog copy. `test_ui_screenshots` captures the Current grid in both themes at both widths with the fixed navigation outside the captured component.

`test_reuse_workout_and_review_library_changes` checks a Library Workout card shows one Exercise and one Set, uses three columns at 1280px, two at 768px and one at 390px, and opens the saved Workout.

`test_official_program_discovery_from_programs` checks that Discover offers New Program at /programs/new and New Workout at /workouts/new at 390px and 1280px.

`test_official_program_discovery_from_programs` opens Library on Current, follows Create to /programs/new and checks Programs has a direct New Program action at 390px and 1280px.

`test_ui_screenshots` compares all three states in both themes and widths. `test_pause_resume_current_programs` verifies Start matches the dashboard suggestion, distinct ready and active colors, planned weeks beside the counts, aligned desktop headings and dividers and dashed paused cards at both widths. `test_pause_resume_current_programs` checks Ready to start, Week 1, paused-last order and Resume on a personal Program and Official copy at 390px and 1280px. `test_person_can_create_and_reopen_a_prescribed_workout` creates a Program from Programs, enters description and duration, and sees its detail page. `test_contextual_progress_shortcuts_and_return_navigation` opens its filtered Program Progress tab and returns.

On the Night Shift Program detail (#373), `test_past_programs` opens Previous Run after restoring a catalog copy and verifies that Progress selects the ended Run. `test_pause_resume_current_programs` checks both paused and resumed states in Current.

## Other evidence and remaining checks

`test_back_restored_draft_accepts_changes_once` submits a changed name with the original Program or Workout token and verifies both copies and the stable retry URL.

`test_set_totals_count_each_position_once` checks Library cards and Workout details show five sets for a choice of two three-set options followed by two sets, and hide totals when one option changes to four.

`test_local_program_weeks_exclude_multiple_pauses_across_dst` checks local Friday boundaries, same-day and multiple pauses including an eight-day break.

`test_pause_guards_only_affected_training_and_keeps_rotation` checks through HTTP that pausing returns to the Program and resuming with an external return URL redirects to `/programs`.

`test_created_program_can_stop_following_without_archiving` checks the Active Session guard, visibility in Programs, editing while stopped, retained history, and a fresh Run when following resumes.

`test_old_stop_cannot_end_next_run` reloads Current, Programs and the Programs archive after stopping and restarting. A stopped original stays in Programs only. Following it again returns it to Current with a new completion URL. This comparison with a catalog copy has HTTP coverage only.

The phone and desktop checks in `test_official_program_discovery_from_programs` visit Workouts and verify the active Library tab after reload. `test_library_workout_is_private_and_restores_with_edits` rejects blank and overlong names, creates a Workout without a Program and verifies it stays out of Current and another account’s Library.

`test_manual_supplementary_start_keeps_captured_role` shows Ready to start after Sunday’s optional finish and after Wednesday’s abandoned Regular start. Local checks use SQLite. Live PostgreSQL remains unverified.

For #386, Chromium’s `test_program_template_and_library_copy` selects a published Workout then a Library Workout, confirms the two-Workout count and order and saves the Monday placement as an independent copy.
The same test removes and restores a scheduled copy and verifies Monday remains checked. `test_empty_program_recovery` previews two full rest days and retains setup and progression through validation.

For #386, Chromium’s `test_personal_template_undo[Program]` creates a Monday placement with two Bench Press positions at 13 and 8 reps, searches Library templates, returns from an Exercise, replaces the draft and undoes it to recover the name and Cover 6. Applying again and saving under a new name preserves Monday and both targets in order at a different URL. The original retains its name. `test_personal_template_revision[programs]` rejects stale saves and denies another account access to the template. The chooser includes unarchived personal Programs and excludes followed catalog copies.
