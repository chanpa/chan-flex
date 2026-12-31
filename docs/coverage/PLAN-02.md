# PLAN-02

## Current browser evidence

### Integrated verification (#447)

`test_reopen_nested_editor_before_close_event` immediately opens a new Workout
after closing the first. The discarded name clears and the new name field
receives focus. `test_draft_feedback` reopens a saved placement by keyboard
and checks its previous name.

`test_shared_input_dialog_change` checks invalid rest days, cancellation,
save and reload in all three phases. `test_input_dialog_dismissal` changes
outside dismissal while Progression retains its own behavior.

### Schedules and visits (#439)

At 390 and 1280 px in both themes, `test_schedule_propagation` assigns,
changes and clears Friday, starting from Dashboard and then reversing
the journey from Program details. The other screen and Current show the
saved Workout. The selector offers only Flexible, Lift and Pull.
Opening Friday focuses its field. Escape returns to the weekday.

### Dashboard and Current (#438)

`test_training_propagation` compares the same three Program summaries and View
program actions on both views. The paused Program offers no Start. It expands
Other Workouts, checks the scheduled and rotation choices separately, and
finds the same suggested return on the Workout detail.
`test_single_current_program_title` verifies that the shared title returns
to 20 px on mobile and 26 px on desktop after a temporary edit in both themes.
`test_dashboard_trains_across_two_programs` verifies that dismissing a start
conflict restores focus to the requesting Workout.

### Workout details and next targets (#437)

`test_workout_propagation` compares the Library and Supplementary covers and
start controls with a long title. It checks assignment dismissal by keyboard
and the scheduled copy on the Library page.
`test_reuse_workout_and_review_library_changes` follows Save to Library and
verifies that adoption preserves the copy’s Supplementary role.

### Program details and Runs (#436)

`test_program_preferences` saves multiline progression, reopens it,
discards an edit by Escape and checks focus and the saved value.
`test_recovery_input_dialog` checks invalid days, live return date, one
save, reload and dismissal. `test_placement_return_and_week` returns through
the filtered Library and reopens the Monday assignment.

### Program editor (#435)

`test_program_rotation_and_schedule` moves duplicate names by keyboard,
checks Regular numbering and Supplementary labels and restores only
unclaimed weekdays after removal. Reopening confirms the saved roles.
`test_program_template_and_library_copy` checks ordered covers and independent
Library and Discover placements. `test_draft_feedback` checks nested focus
on open, save and cancel in both themes.

### Workout editor (#434)

`test_mixed_draft` returns a Supplementary placement to a Program,
reopens it with the original draft ID and checks the reordered alternatives,
incline, rest and coaching note before Update. `test_nested_program_builder`
cancels a removal and rep edit, reopens both original prescriptions and
keeps the unsaved Program description. `test_edit_independent_draft`
checks that only the placed copy offers a role.

`test_nested_edits_during_validation` changes the role and notes while a
successful response is pending. The editor stays open without adding a
placement. Retrying adds one placement that reopens with the original draft
ID, Supplementary role and latest notes.

### Editor field spacing (#454)

`test_shared_field_spacing` checks the cloned role, Supplementary interval,
Library copy selects and standalone and nested Workout names and notes. All
gain 12 px then return to baseline. `test_nested_program_builder` retains the
parent description, edited reps and Workout notes.

### One-line input dialog (#427)

With 11 March as today, `test_recovery_input_dialog` starts blank,
blocks −1, 1.5 and 1000000, clears the invalid preview and discards
edits on Close. Two days preview a 14 March return. One POST saves
two days and reload restores both the number and preview. Zero shows
no delay. Escape and outside dismissal send no further request.
`test_dashboard_trains_across_two_programs` checks the resulting return
dates after actual Regular Workouts. `test_edit_program` also saves
multiline Progression independently on phone and desktop.

### Shared draft editors (#426)

In both themes at 390 and 1280 px, `test_empty_draft_transitions` removes
the only Workout by keyboard. The count returns to zero, “Build your
rotation” reappears and focus moves to Undo. Schedule & recovery scrolls
clear of the bar. Undo restores one Workout, hides the prompt and focuses
the summary. `test_edit_program` also exercises removal and undo on an
existing Program.

`test_dashboard_trains_across_two_programs` previews Barbell equipment, dismisses the sheet by clicking outside and checks that focus returns to Equipment. Reopening shows the previously saved setup.

`test_program_rotation_and_schedule` reassigns a weekday after removal, undoes a conflicting assignment, changes roles and reopens the saved rotation.

`test_discover_and_train_with_setup` expands Preselected exercises, checks the Bench Press and dosage for the chosen setup and reviews missing items for both alternatives under Bodyweight. Closing and reopening without saving restores the original setup.

For #386, `test_edit_program` at 390 and 1280 px cancels a rename, saves a draft with a removal and progression, edits progression again, previews recovery and expands archived Workouts without leaving the Program. Compared the cover and recovery sheet in both palettes at both widths. Existing Supplementary reminders remain editable from the Workout. The browser test does not simulate simultaneous edits.

`test_program_template_and_library_copy` replaces a draft from a preview and assigns a Library copy to Monday. `test_nested_program_builder` gives a Discover placement a separate Supplementary reminder.

`test_dashboard_trains_across_two_programs` checks that matching Today and Next suggestions in Current share one button, then follows Schedule to the open weekday editor at both widths.

`test_supplementary_workout_settings` changes the Program role to Supplementary at 390px and 1280px. It saves My schedule and Suggested schedule separately, reopens the settings and checks that saving either leaves the other row’s summary intact.

`test_catalog_workout_actions` checks that at 390px and 1280px the Library and Discover panel fits the screen width and sits at least 16px below the draft. It verifies that Create Workout is fully in view and that Discover retains the destination Program. At both widths it selects
Supplementary for that Program and another destination, then checks the
saved role before creating reminders.

`test_remove_supplementary_workout` creates a Supplementary Workout on
a phone and checks that its Program shows the Supplementary heading
without a Workout number.

`test_dashboard_trains_across_two_programs` checks the numbered Run action on the cover, description and collapsed progression before the schedule and the Recovery, Equipment and Progression rows below it. It opens the equipment sheet, previews position coverage, saves a Barbell setup and verifies the saved value remains visible after the sheet closes. `test_publish_preview_journey_on_phone_and_desktop` saves zero and checks the author preview shows it at both widths. `test_dashboard_trains_across_two_programs` sets and clears repeated weekdays on phone and desktop. `test_person_can_create_and_reopen_a_prescribed_workout` creates two Workouts with notes, verifies day 1 and day 2, and navigates back to the Program.

`test_reuse_workout_and_review_library_changes` selects Supplementary on a phone, finds no role control on the Library source and checks that adopting source edits preserves the role.

For #373, `test_placement_return_and_week` opens Monday from the local week at 320 and 1280 px, checks focus, saves a Workout, reloads and verifies Monday and flexible Tuesday without horizontal overflow. `test_dashboard_trains_across_two_programs` covers the saved setup, rest advice and rotation. Compared Program detail and placement with the pinned prototype at 390 and 1280 px in both themes. The selected weekday now receives focus in the schedule sheet.

## Other evidence and remaining checks

### Dashboard and Current (#438)

The HTTP check `test_foreign_program_settings_check_access_before_validation`
receives 404 for another account’s rest and schedule changes, even with
invalid choices.

### Workout details and next targets (#437)

`test_save_and_copy_workout_preserves_order_targets_and_private_edits`
verifies the original cover, notes, order, cardio targets, Regular and
Supplementary copies and isolated edits.

`tests/test_dashboard_suggestions.py::test_personal_rest_days` reads back
the saved two days after invalid requests and verifies explicit zero
and clearing the value separately.

`test_edit_program_preserves_placement_and_rejects_stale_draft` posts two different Workouts on Friday and verifies rejection without a partial save.

`test_setup_defaults_resume_switch_and_remember_only_compatible_work` checks that the preview and Session start agree before and after a performed switch to Curl.

`test_edit_program_preserves_placement_and_rejects_stale_draft` exercises the HTTP boundary for retained identity, addition, archive, invalid edits and stale replay. `test_edit_program_blocks_active_and_foreign_drafts` checks both edit paths reject active and foreign writes.

`test_publication_preview_is_snapshot_and_published_is_owner_only` verifies copied rest days remain private after editing. `test_official_previews_are_available_without_personal_copies` checks Mentzer’s two days. `test_weekday_assignments_are_private_to_each_copy` checks separate accounts, foreign and archived Workouts and an unchanged preview.

`test_personal_rest_days` distinguishes saved zero from blank and checks invalid input preserves the prior value. `test_another_programs_workout_cannot_replace_the_schedule` verifies a 422 leaves the original Workout selected. `test_foreign_program_settings_check_access_before_validation` checks invalid edits to either setting on another account’s Program return 404. Blank-name feedback remains covered by integration tests. `test_official_guidance_from_discovery_to_follow` checks two recommended rest days for Mentzer and no recommendation for the other nine in Official previews, local samples and followed copies.

In `tests/test_workout_submissions.py`, the creation cases of `test_only_editable_plans_report_workout_submission_errors` check that a blank name preserves notes only on the editable Program. Foreign and archived Programs return 404 and 409 even for malformed multipart bodies. `test_archive_commits_while_workout_submission_is_arriving` archives the Program on another connection between body chunks, checks the late creation returns 409 and finds no new Workout after restoration. These cases use HTTP. Browser checks do not simulate slow uploads.

`test_run_controls_across_dashboard_program_and_saved_workout` checks that Program detail shows Pause only after the first Finish, then Resume and no Start while paused. `test_empty_and_archived_workouts_have_no_start_across_views` compares empty Workouts, the archived Workouts filter and an archived Program with Dashboard and saved Workout links. These comparisons use HTTP. Program status now decides the week, Pause or Resume action and Start eligibility in place of separate template conditions. Dashboard still chooses the next Workout in sequence.

`test_save_and_copy_workout_preserves_order_targets_and_private_edits` selects the same Library source in two Programs and verifies each copy remains editable independently. `test_reuse_workout_and_review_library_changes` selects the named Workout on a phone. `test_openapi_workout_paths_require_program_only_in_programs` checks that new, detail and Exercise submission routes require a Program ID only under Programs.

`test_save_and_copy_workout_preserves_order_targets_and_private_edits` changes one of two placements and rejects a role on their Library source. `test_manual_supplementary_start_keeps_captured_role` checks removal and rejection of weekday assignments. `test_migration_preserves_existing_programs_and_sessions_on_repeated_upgrade` verifies existing placements and sessions become Regular. Local checks use SQLite. Live PostgreSQL remains unverified.

`test_count_sources_partial_and_standalone` selects independent copies of one Library source and checks that training one leaves the other due. `test_review_supplementary_defaults` checks author and follower previews.

`test_manual_placement_preview_and_review` checks Before on both author and public previews for a manual recommendation. This case uses HTTP.

`test_catalog_placement_picker` rejects a foreign destination and adds an editable placement without a Library duplicate. Local catalog checks use SQLite. PostgreSQL remains unverified locally.

`test_visible_workout_numbers_and_roles` verifies consecutive Regular numbers before and after restoring a middle Workout, an unnumbered Supplementary addition and rejection of an unknown role. `test_remove_to_library` adds a Supplementary Library copy. `test_catalog_placement_picker` adds a Supplementary Discover copy. These assertions use HTTP.
