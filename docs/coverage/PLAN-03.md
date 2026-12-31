# PLAN-03

## Current browser evidence

### Integrated verification (#447)

`test_gallery_empty_drafts` compares the first Exercise prompt in standalone,
embedded and existing Program Workout creation against the Workout example.
`test_missed_draft_caller` rejects a frozen copy even with its 18 px title.

### Workout details and next targets (#437)

`test_exercise_search_keyboard` tabs to the inserted result, selects it with
Enter, checks focus on Sets and clears it back to search.
`test_follow_choose_resume_and_switch_options` checks alternatives move
together and focus returns to the available direction unless the person moved
it elsewhere.

### Program editor (#435)

`test_draft_feedback` opens the child by keyboard, checks initial name
focus, rejects an invalid name and returns focus to the saved placement.
Cancel after a rejected update returns to Edit workout with the earlier
name and parent recovery intact. `test_nested_program_builder` checks
discarded prescription changes and retained Program description.

### Workout editor (#434)

`test_mixed_draft` exercises both editor contexts. It applies and undoes a
template, focuses the rejected Cardio choice, restores a removed option and
moves an option up and down by keyboard with its load and note intact. It
also moves a whole group, undoes its removal and checks the saved order.
`test_workout_save_retry` blocks a second submit during a held request and
retries a failed save with the same draft ID and reps. At 320 × 568 with
150% text, the focused field remains above the sticky actions.
`test_empty_workout_recovery` retains the cover and identity on rejection.
`test_back_after_saving_populated_draft` checks history after saving.

### Private Exercise editor (#433)

`test_exercise_editor_propagates_shared_designs` cancels with Escape, returns
focus, reopens and saves a new choice after three rejections. Standalone and
nested Workouts keep the two earlier choices in order, the unsaved title, load and
coaching notes. Workout detail retains duration and notes. `test_mixed_draft`
replaces a choice with a private timed hold.
`test_cancel_workout_keeps_saved_exercise` saves a rep movement before abandoning
the Workout.

### Editor field spacing (#454)

`test_shared_field_spacing` adds rep, timed hold, treadmill and custom cardio
choices to standalone and nested drafts. Every generated target and coaching
textarea gains 12 px and returns to baseline. `test_mixed_draft` retains load
through Undo and opens invalid duration for correction.

### Draft pickers (#432)

`test_picker_propagation` appends three Exercises in the revised order
after switching sources, removing and reselecting a private choice. In
both editors a single alternative commits once and cancelling replacement
keeps four choices. `test_latest_picker_query` verifies that the private
editor receives the search, returns to it on Cancel and keeps immediate
choices distinct from toggles.

### Shared draft editors (#426)

At 390 and 1280 px in both themes, `test_empty_draft_transitions` checks
“Choose your first exercise”, counts 0 → 1 → 0 → 1 and focus on the
chosen Exercise, Undo and restored summary. Undoing a template replacement
restores the same populated draft, cover and name with focus on the name.
`test_empty_workout_recovery` retains cover and draft ID after rejection.
`test_cancel_workout_keeps_saved_exercise` cancels embedded creation,
returns to the picker and saves a private Exercise on a second attempt.

### Shared form controls (#425)

At 390 and 1280 px in both themes, `test_shared_form_controls` moves
focus and selection from Regular to Supplementary with ArrowRight.
Cancel returns to the Program. The same journey creates a standalone
Workout and verifies its archive confirmation still works after dismissal.
`test_plans_can_be_archived_and_restored_from_planning` confirms archive
and restore for a Workout and Program.

`test_ordered_exercise_picker` selects an Exercise, interrupts the second page and retries. All 40 results are distinct and the first selection remains marked.

`test_mixed_draft` checks both standalone and nested editors. A validation message remains while another choice is edited, clears after the invalid position changes and clears again after entering the requested duration.

`test_mixed_draft` checks a new private Exercise’s muscle colors before saving and after reopening, the position count and target, keyboard reordering, undo for a position or an alternative, equipment and notes. `test_edit_independent_draft` checks collapsed positions, Enter and Space, validation focus and which role controls appear at 390 and 1280 px. `test_remove_supplementary_workout` starts with Regular selected and verifies that choosing Supplementary persists.

`test_back_after_saving_populated_draft` uses Back after saving a Workout with an Exercise, checks the Library opens, then verifies Forward returns to the same Workout with its nine-rep target.

The same test retries a private Exercise after a missing muscle and verifies its eleven-rep target on Forward, both standalone and inside a Program. The template and corrected empty Workout tests also check Back and Forward. `test_template_return` checks that Forward reopens both template and Exercise previews. Back restores the focused result, and Escape returns to the eleven-rep draft in both Workout editors.

`test_nested_program_builder` reopens a new Workout without saving its Program, cancels a rename, changed reps and a removed choice, then saves a note and verifies the original title, both rep targets and the new note after final save. `test_program_template_and_library_copy` opens the placement independently from the Library source.

`test_plans_two_walks_around_a_lift` plans repeated treadmill walks with different targets around a lift on mobile, checks irrelevant controls stay hidden, and removes only the first walk. `test_removing_prescribed_exercise_keeps_order_and_session_history` checks strength history after removal.

For #373, `test_reuse_workout_and_review_library_changes` changes the placement role, verifies the source stays independent and reviews an added alternative before adoption.

`test_empty_workout_recovery` corrects a blank name at 390 px, checks Cover 6 and the original draft token, opens template previews, enters duration and incline with units and verifies the saved cover.

## Other evidence and remaining checks

### Workout editor (#434)

`test_draft_retries_are_atomic` rejects invalid values without creating
a Workout and returns the same saved URL on retry. `test_edit_prescription_draft`
rejects a repeated source and a stale revision. `test_workout_save_announces_progress`
checks both forms expose a live status for their external save action.

`test_back_restored_draft_accepts_changes_once` submits a changed name with the original Program or Workout token and verifies both copies and the stable retry URL.

`test_invalid_cardio_targets_leave_plan_unchanged` covers missing, malformed, nonpositive, nonfinite and unsupported targets. `tests/test_workout_prescription.py` checks repeated Exercise groups, validated edits, movement and removal. `test_upgrade_keeps_legacy_ties_as_separate_exercises` guards legacy positions. `test_plan_cardio_occurrence_with_duration_distance_and_incline` checks the same 30:00 walk, 5 km, 12% incline and note on Workout detail and in publication confirmation. `test_editing_followed_walk_adds_only_new_target_units` checks that adding a 5 km distance and a 130 bpm heart rate to a copied 20:00 walk captures units without changing existing or unspecified units. `test_append_and_remove_keep_active_prescription_order` verifies an unused row is deleted. `test_choose_from_original_options_after_start_and_finish_without_choosing` verifies removal archives the second pending option so the trainee can still choose it.

In `tests/test_workout_prescription.py`, `test_replace_middle_option_after_start_keeps_original_history` replaces Overhead Press with Floor Press between two other choices, verifies all three targets after reload and finishes the captured Overhead Press. History shows the logged note and original 3 × 12, excluding the replacement and its 4 × 5. `test_move_group_then_remove_each_option_after_start` chooses the removed second option in the Session that captured it. Both sequences use HTTP. Browser coverage does not include replacement during an Active Session.

In `tests/test_workout_submissions.py`, the prescription cases of `test_only_editable_plans_report_workout_submission_errors` check that an invalid set count and notes reappear only on an editable Workout. Foreign and archived Workouts return 404 and 409 even for malformed multipart bodies. `test_archive_commits_while_workout_submission_is_arriving` archives the Workout on another connection between body chunks, checks the late prescription returns 409 and finds no submitted note after restoration. These cases use HTTP. Browser checks do not simulate slow uploads.

`test_retry_swimming_alternative_after_invalid_distance` replaces a four-set strength alternative with Swimming in a phone-width browser. Selection, rejected edit and reopened edit all show duration, distance in metres, average heart rate and calories with Sets hidden and disabled. Rejection retains zero distance and notes. After correction and reload the first option remains Goblet Squat and the second retains 500.5 m and notes with no set count. Unsupported target submissions are covered over HTTP.

`test_quick_search_matches_first_catalog_page` compares the picker with the first ten catalog results by ID and order for Strength, Cardio, mixed-case text and no matches. `test_quick_search_skips_catalog_count` observes SQLite reads for both populated and empty searches and checks that neither counts Exercises. The browser journeys exercise selection without comparing every result across views.

`test_sample_and_followed_workouts_start_with_the_same_ordered_prescriptions` compares pending options, notes and targets too. `test_edit_alternative_validates_and_preserves_its_position` covers the shared editing flow. Editing a specific Official free-weight option remains untested in a browser.

`test_remembered_occurrence_survives_moves_skips_and_abandonment_until_reset` moves a group of repeated movements, changes the remembered option to four sets and verifies removal and replacement each reopen the group despite an older performed option. These two reset paths have HTTP coverage only.

`test_edit_copied_swim_keeps_reviewed_units` checks a duration-only swim still gets metres for a new distance after a catalog change to cycling.

`test_editing_followed_walk_adds_only_new_target_units` checks the editor selection on GET and after an invalid POST. A saved mile label survives, an existing distance with unknown units stays unlabeled and a new distance defaults to kilometres when no label was saved. This check uses HTTP.

`test_inline_private_alternative` creates a walking Exercise from Add alternative at 390px, returns with the new selection, prescribes a duration and replaces the private choice with Outdoor Walking. The publication preview then opens without the private name. Desktop inline creation remains untested.

`test_personal_corrections_and_archive_keep_trained_exercise` updates reps and notes on an existing archived Exercise option and reopens its editor to verify both. Adding the archived Exercise or replacing a different option with it returns 404. These checks use HTTP.

`test_picker_ranks_exact_private_name_before_substrings` checks that an exact private name appears first despite ten alphabetically earlier partial matches and a difference in case.

At 390px, `test_matching_private_and_shared_walks` checks that Private is fully visible in the picker for one of two Outdoor Walking results. Selecting the shared walk clears the label and selecting the private walk restores it. The saved Workout and Active Session identify the private walk. `test_inline_private_alternative` checks the same label on return from creation.

`test_save_and_copy_workout_preserves_order_targets_and_private_edits` checks repeated cardio occurrences in order, distance, incline and notes in both copies. `test_saved_workout_restores_equipment_and_refuses_foreign_copy` checks that the original barbell, plates and rack survive a catalog edit. `test_reuse_workout_and_review_library_changes` adds a dumbbell alternative in the Library editor.

`test_separate_hold_prescription` rejects zero seconds, mixed units, invalid sides and negative load before saving a 30-second option with separate sides and 4.5 kg. Chromium’s `test_separate_plank_correction` checks the 30-second Side Plank editor, left correction to 32 seconds after reload and the missing right side at 390 and 1280 px. `test_plank_upgrade_retains_rep_targets_and_results` upgrades SQLite, retains eight prescribed and seven recorded reps and verifies both timed catalog entries. Live PostgreSQL and physical phones remain unverified.

`test_plank_upgrade_ignores_unrelated_legacy_names` checks both Plank variants on SQLite with occupied legacy names, with and without original catalog entries. It checks the replacement links, copied muscles and descriptions, and exact restoration on downgrade. `test_plank_review_preserves_rep_history` checks only the linked Exercise offers target review even when the archived label needs a suffix.

`test_discover_and_prescribe_official_hold` finds the dynamic Tricep Pushdown and timed Cable Triceps Pushdown Hold in the Workout picker, submits the timed selection and verifies its name and 30-second target on reopening the personal Workout. This selection is covered through HTTP only.

`test_finished_session_keeps_name_and_progress_after_rename` synchronizes a press correction and reloads the personal prescription. It keeps the edited 11 reps and grip note. This case uses SQLite.

For #371, Chromium’s `test_mixed_draft` cancels a preview, undoes removal, replaces a lift with a private timed hold, moves it ahead of a lift and a cardio alternative, corrects a missing duration, saves and reloads at 390 px. `test_apply_workout_template` applies a catalog preview and saves an edited set count. `test_draft_retries_are_atomic` rejects invalid covers and prescriptions with no partial Library record and verifies the same destination after resubmission.

Compared new Workout and template preview at 390 × 844 and 1280 × 900 in light and dark Chromium. The production preview includes revision credit, alternatives and full instructions, so its replacement action takes more scrolling. The editor keeps a sticky Save area and the six cover choices. Physical phone keyboard behavior remains unverified.

For #371, a Chromium touch rehearsal at 320 px in light mode and 390 px in dark mode reduced the viewport height to 310 px to simulate an open keyboard. Create Workout showed a visible missing-duration error for the second choice and retained 52.5 kg on Barbell Squat. Entering ten minutes for Treadmill Walking left Create Workout reachable and the saved Workout reopened after reload. Physical keyboard overlays remain untested.

For #386, Chromium’s `test_ordered_exercise_picker` retries an aborted search, inspects a timed movement thumbnail, deselects it, and selects cardio then strength across searches. Switching to an empty Library keeps the count and adds both positions in that order. `test_mixed_draft` exercises the separate single-choice alternative and replacement paths.
The ordered picker test also expands the added targets, changes reps, collapses all targets and reopens the edited position with its new count.

For #386, Chromium’s `test_personal_template_undo[Workout]` searches Library, opens the Exercise from a preview, returns, replaces the draft and recovers the original name and cover with Undo replacement. It then saves an independent copy with the two repeated positions still targeting 13 and 8 reps in order. `test_personal_template_revision[workouts]` verifies stale saves fail and a different account cannot see the personal template or open its preview.

Chromium’s `test_personal_template_undo` also follows shared and private Exercise previews through Back, Forward and Close in both Program and Workout templates and checks restored focus and draft URL.

`test_saved_distance_units_in_both_editors` checks metre and unknown labels, summary and save/reopen in Chromium. `test_legacy_cardio_plan_keeps_sets_without_inventing_targets` renames a whole Workout and starts it with the original occurrence, notes, sets, reps and rest.

For #386, `test_edit_reps_immediately_after_adding_exercise` starts editing Reps before the next animation frame. The field keeps focus and accepts 13 in place of the default 10. This check and all four `test_personal_template_undo` cases passed in Chromium, Firefox and WebKit.
