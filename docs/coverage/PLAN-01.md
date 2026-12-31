# PLAN-01

## Current browser evidence

### Integrated verification (#447)

`test_gallery_empty_drafts` follows the marked rotation title through
the gallery and New Program. The embedded Workout also inherits the edit.
`test_settings_and_publication_feedback` checks the four Program publication
alerts and the enabled confirmation control after rejection.

### Program details and Runs (#436)

`test_program_propagation` checks Follow Program on a retained original,
its Workout and Run history. `test_pause_resume_current_programs` compares
personal totals and catalog guidance and verifies the Next Workout survives
a pause and resume.

### Program editor (#435)

In both themes at 390 and 1280 px, `test_draft_feedback` checks a long Program
title, live duration and count, opening focus, child return and canceled edits.
`test_empty_program_recovery` verifies that invalid duration and rest describe
their fields, retain the cover, setup and progression, and yield one saved
Program after Back and Forward. `test_edit_program` verifies cancel, archive
notice and saved progression on an existing Program.

### Editor field spacing (#454)

`test_shared_field_spacing` measures the same 12 px increase and restoration
on Program name, Weeks, Description, Rest days and Progression.
`test_shared_form_controls` checks retained name and description after
rejecting fractional weeks. `test_empty_program_recovery` checks the setup and
progression values.

### Draft pickers (#432)

`test_picker_propagation` selects Library and Discover Workouts, changes
the query, removes and reselects the first choice and checks its new
ordinal is 2. Cancel leaves zero placements and returns focus to Add
existing. `test_program_template_and_library_copy` checks the resulting
order after Add 2 workouts and compares the rendered cover image to Cover 3.
`test_personal_template_undo` checks that the original schedule and
prescriptions survive saving the independent copy.

### Shared draft editors (#426)

At 390 and 1280 px in both themes, `test_empty_draft_transitions`
starts with “Build your rotation” and zero Workouts. Adding a nested
Workout hides the prompt and focuses its summary. Restoring the populated
draft after template replacement keeps its name, cover, draft ID and
one Workout. `test_empty_program_recovery` and `test_shared_form_controls`
exercise validation and correction with the shared fields and save bar.

### Shared form controls (#425)

In `test_shared_form_controls` the browser focuses a missing name and
rejects 53 weeks. A server rejection of 4.0 exposes a whole-number error
and invalid state without losing the name or description. Correcting it
opens the four-week Program. `test_busy_submit_once` observes one POST
during a repeated submission, an announced saving state, retry guidance
after interruption and a successful retry. Both cases in
`test_empty_program_recovery` retain the cover, setup and progression.

`test_published_card_opens_listing_or_management` opens live Programs, Workouts and Exercises from grid and list by keyboard and pointer. At 390 and 1280 px, closing the preview restores the selected card, search and view. Withdrawn cards take the user to management. Back restores the exact link even when two links share that address.

`test_program_rotation_and_schedule` shows the placement counts, regular numbers and Supplementary marker in the draft. It reorders same-named Workouts with the keyboard and checks focus and the saved result at 390 and 1280 px.

`test_pause_resume_current_programs` checks matching card headings and counts, official experience and weekly frequency, and a 10-week private Program at 390 and 1280 px. `test_apply_workout_template` and `test_program_template_and_library_copy` check that cover choices survive template selection, preview, replacement, placement and save.

For #388, `test_publish_workout_variation_on_phone` checks that the author’s republished Workout shows Published in both Library grid and list views at 390 px. A separate Chromium check verified that the badge stays visible within the viewport and the page has no horizontal overflow in both layouts and themes at 390 and 1280 px.

`test_featured_workout_and_current_schedule` checks that the Program controls start hidden and appear below Preview when opened. On Current it saves a Monday assignment without leaving the page, reopens that day with Monday focused and clears the assignment. `test_dashboard_trains_across_two_programs` checks a single start action for matching scheduled and next Workouts on both pages, the Monday link on Current and the Program schedule dialog at 390 and 1280 px.

`test_empty_program_recovery` corrects decimal duration and rest days separately at 390 px, then checks one saved Program with the selected cover, equipment, progression, duration and rest. `test_back_after_saving_populated_draft` returns to Library after saving and reopens the scheduled Monday Workout on Forward.

The populated Program test also submits fractional rest days with recovery collapsed. It checks that the section reopens with the field’s error, Monday stays selected, and Forward restores the saved placement and its private Exercise after correction. The empty Program and template tests check Back and Forward after saving, too.

For #372, `test_nested_program_builder` cancels a preview and a nested edit, corrects a missing name, saves a mixed Program and reopens Current. The editor matches the reference cover and action layout at 390 and 1280 in light and dark. Production adds an expandable settings group and retains account and breadcrumb controls.

`test_pause_resume_current_programs` compares the Dashboard and Current start destinations for both a personal Program and an Official copy. It checks one row of duration and workload counts, distinct Ready and Week 1 colors, aligned desktop headings and totals, and paused cards moving last on Current. Resuming restores the same Dashboard suggestion. `test_ui_screenshots` compares the three Run states at 390 and 1280 px in both themes.

`test_reuse_workout_and_review_library_changes` checks a Library Workout card shows one Exercise and one Set, uses three columns at 1280px, two at 768px and one at 390px, and opens the saved Workout.

`test_official_program_discovery_from_programs` checks that Discover offers New Program at /programs/new and New Workout at /workouts/new at 390px and 1280px.

`test_official_program_discovery_from_programs` opens Library on Current, follows Create to /programs/new and checks Programs has a direct New Program action at 390px and 1280px.

`test_person_can_create_and_reopen_a_prescribed_workout` enters a Program description and duration, creates two Workouts and reopens the first. `test_contextual_progress_shortcuts_and_return_navigation` opens filtered Program Progress and returns.

`test_past_programs` opens Program runs after restoring a catalog copy. Run 2 appears first and the earlier Run shows its stop status, start date and zero qualifying sessions for an empty attempt. Opening that row selects the earlier Run in Progress. `test_pause_resume_current_programs` checks both paused and resumed states in Current.

## Other evidence and remaining checks

`test_edit_program_preserves_placement_and_rejects_stale_draft` retains
the existing placement ID and rejects an older edit revision with HTTP 409.
`test_edit_program_blocks_active_and_foreign_drafts` checks ownership
and the Active Session guard.

`test_workout_publication_is_independent_and_private` searches personal Workouts by note with a different case and finds the matching note inside the card.

`test_published_links_to_archived_source_only_for_author` checks that filtered Library Workouts show Published for a live listing and Personal after withdrawal. Archiving the source shows Archived in both cases. `test_workout_publication_is_independent_and_private` checks that a reader’s copy remains Personal.

`test_program_week_marks_only_logged_scheduled_workouts` checks that a qualifying Monday finish marks only the assigned Workout on the Program page. An empty attempt leaves the day unmarked. Changing the assignment or deleting the finish removes the mark.

`test_back_restored_draft_accepts_changes_once` submits a changed name with the original Program or Workout token and verifies both copies and the stable retry URL.

`test_set_totals_count_each_position_once` checks Library cards and Workout details show five sets for a choice of two three-set options followed by two sets, and show Varies by choice when one option changes to four.

`test_local_program_weeks_exclude_multiple_pauses_across_dst` checks local Friday boundaries, same-day and multiple pauses including an eight-day break.

`test_pause_guards_only_affected_training_and_keeps_rotation` checks through HTTP that pausing returns to the Program and resuming with an external return URL redirects to `/programs`.

`test_created_program_can_stop_following_without_archiving` checks the Active Session guard, visibility in Programs, editing while stopped, retained history, and a fresh Run when following resumes.

`test_old_stop_cannot_end_next_run` reloads Current, Programs and the Programs archive after stopping and restarting. A stopped original stays in Programs only. Following it again returns it to Current with a new completion URL. A restored catalog copy returns to Current and Programs.

The phone and desktop checks in `test_official_program_discovery_from_programs` visit Workouts and verify the active Library tab after reload. `test_library_workout_is_private_and_restores_with_edits` rejects blank and overlong names, creates a Workout without a Program and verifies it stays out of Current and another account’s Library.

`test_manual_supplementary_start_keeps_captured_role` shows Ready to start after Sunday’s optional finish and after Wednesday’s abandoned Regular start. Local checks use SQLite. Live PostgreSQL remains unverified.

For #386, Chromium’s `test_program_template_and_library_copy` selects a published Workout then a Library Workout, confirms the two-Workout count and order and saves the Monday placement as an independent copy.
The same test removes and restores a scheduled copy and verifies Monday remains checked. `test_empty_program_recovery` previews two full rest days and retains setup and progression through validation.

For #386, Chromium’s `test_personal_template_undo[Program]` creates a Monday placement with two Bench Press positions at 13 and 8 reps, searches Library templates, returns from an Exercise, replaces the draft and undoes it to recover the name and Cover 6. Applying again and saving under a new name preserves Monday and both targets in order at a different URL. The original retains its name. `test_personal_template_revision[programs]` rejects stale saves and denies another account access to the template. The chooser includes unarchived personal Programs and excludes followed catalog copies.
