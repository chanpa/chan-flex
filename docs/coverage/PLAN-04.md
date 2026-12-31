# PLAN-04

## Current browser evidence

### Workout details and next targets (#437)

`test_workout_propagation` opens a result from a Finished Session and checks
missing results in a Library Workout and its Supplementary copy. In both it
previews nine reps, dismisses with Escape and reopens the direct URL with
eight reps. `test_review_next_targets` checks a previous 62 kg effort,
validation focus, Back and confirmed increments.

### Workout editor (#434)

`test_workout_editor_propagates_shared_designs` reopens two occurrences
of one Exercise and checks 8 and 15 reps in order. `test_mixed_draft`
reloads a saved mixed Workout, checks the timed hold, load, Cardio duration
and cue, then reopens its target disclosure. `test_saved_distance_units_in_both_editors`
checks the per-occurrence distance units.

`test_follow_choose_resume_and_switch_options` checks that the preferred option is labeled and muscle previews stay 68 px high on phones.

For #388, `test_review_next_targets` checks the compact review sheet, target changes and confirmation at both widths. `test_confirm_resistance_after_three_holds` follows a specific hold from Progress to review its resistance.

For #386, `test_plans_two_walks_around_a_lift` checks that cardio duration and strength targets are visible before expanding a row with Enter to remove a walk. `test_follow_choose_resume_and_switch_options` checks both alternative thumbnails, hidden editing actions and focus after a move at 390 and 1280 px. `test_person_can_create_and_reopen_a_prescribed_workout` reveals recent comparisons. `test_removing_prescribed_exercise_keeps_order_and_session_history` follows a row fragment and uses the revealed controls.

For #386, `test_edit_independent_draft` checks the Last session link and follows Save to Library and Edit targets at 390 and 1280 px. It verifies Cancel discards target changes and Save reopens the same independent Workout with the revised prescription. It adds a Supplementary copy to a Program, removes a position in the placement draft, reopens the unchanged Library source and checks that the original Active Session prevents a draft save.

`test_catalog_workout_actions` checks the preview shortcut focuses Destination Program and that after an independent start the summary links to filtered Progress. Compared the placed Workout and preview to c093222 at 390×844 and 1280×900 in light and dark Chromium. The preview keeps the return breadcrumb, revision, full option cues and equipment. Independent, matching placement and publication actions stay separate.

`e2e/test_progress_workout_journey.py::test_review_next_targets` opens Next targets at 390 and 1280 px, checks the prior 62 kg result, cancels a reps edit, then confirms a 2.5 kg step from 1.125 kg and reopens the Workout. Chromium comparisons in both themes at these widths show the compact expandable review and confirmation. The test checks the dialog keeps the report URL through Back, Cancel and Apply, starts with review disabled, restores focus and also opens over Workout detail. Direct links retain the server-validated page without a modal.

For #366, `test_workout_preview_alternatives` checks the attribution, totals, side, rest, equipment, notes and instructions at 390 and 1280 px. `test_catalog_workout_actions` bookmarks a filtered result, opens it from Saved, creates and renames a copy, checks the original title, and follows Progress and Open existing copy to that specific copy. It adds two Program placements with separate schedules.

Compared the Shoulder Press and Raises preview with the pinned Workout preview in light and dark Chromium at 320 × 568, 390 × 844 and 1280 × 900. Production keeps the filtered breadcrumb, revision, full instructions and equipment, so fewer rows fit above the fold. The title, Back, Copy and Start remain reachable as the prescription scrolls. A short-phone comparison exposed a clipped Close control, now covered by `test_nested_workout_exercise_return`.

`test_reuse_workout_and_review_library_changes` requires at least 10 px between Save to Library, the source link, Review source changes and Edit Workout at 390px and 1280px. It checks the source link uses just the Library source label and the review shows the copied revision.

`test_supplementary_workout_settings` checks Start workout is fully in view above settings and follows Add Exercise to the search field at both widths. A local Chromium check with a four-Exercise, five-set Supplementary Workout verified the role and totals together in both themes and no horizontal scrolling from 320px to 1280px.

`test_plans_two_walks_around_a_lift` reloads the mixed Workout and verifies ordered targets, units, notes and the strength prescription. `test_contextual_progress_shortcuts_and_return_navigation` opens the selected Workout's Progress view and returns to its detail. The mixed-session journey reopens the Workout and checks the last cardio results.

For #373, `test_discover_and_train_with_setup` checks that the preferred Bench Press named on the placement matches the option selected on start for both setups. `test_placement_return_and_week` follows both breadcrumbs back to the filtered Program card. The placement keeps inline editing and per-Exercise results. The seeded comparison has no muscle assignments, so its summary omits the figure.

## Other evidence and remaining checks

### Workout details and next targets (#437)

`test_next_targets_compare_saved_cardio_per_occurrence` checks km, m, unknown
units, bpm and target status.
`test_review_future_hold_against_original_prescription` compares the saved
left and right efforts.
`test_next_targets_labels_alternatives_and_compacts_loads` checks Position 1
on both alternatives.

`test_workout_detail_loads_only_selected_workout_prescriptions` checks that the previous set on the Workout page retains the full 100.0625 kg for eight reps.

`test_last_session_distinguishes_hold_and_cardio_times` reads a 29:00 mixed session in Workout detail. It checks 2 sets, 1:06 hold, 24:03 cardio, 5 km and 331 kcal beside the date.

`test_next_targets_labels_alternatives_and_compacts_loads` checks names and option labels as well as whole and fractional weights. `test_next_targets_compare_saved_cardio_per_occurrence` checks repeated positions against saved targets despite a later edit, both status labels and the omission of a verdict when units or extra targets make a comparison ambiguous. `test_review_future_hold_against_original_prescription` checks the saved hold prescription.

`test_edit_prescription_draft` and `test_active_session_blocks_draft_save` check HTTP conflicts, duplicate choices, retained occurrence identity and inserting a new position.

`test_plan_cardio_occurrence_with_duration_distance_and_incline` covers simultaneous duration and distance. `test_previous_cardio_result_is_per_occurrence_and_skips_empty_attempts` verifies latest and preceding cardio results are occurrence-specific and skip attempts with no result. `e2e/test_exercise_alternatives.py` checks one card per position with internal “or” dividers, Start above the cards and muscle map, and the map below the ordered cards on phones or beside them on desktop. `test_missing_session_order_keeps_captured_positions_through_reorder_and_removal` confirms only the strength Exercise remains in Workout detail while the resumed session retains its original 10-minute walk.

In `tests/test_workout_prescription.py`, `test_move_group_then_remove_each_option_after_start` reloads Workout detail after moving a group via its second option and after each removal. Both options appear between Squat and Row at position 2, then only Press remains there, then Row becomes position 2. `test_replace_middle_option_after_start_keeps_original_history` verifies the middle choice changes without disturbing its neighbors or their targets. These edit sequences have HTTP coverage only.

`test_local_sign_in_can_open_and_start_ordered_sample_workouts` opens all 26 sample Workouts and checks the first press, pull, “1 set”, “8 reps” and rest. `test_official_upgrade_review_preserves_history` checks Goblet Squat appears in the personal Workout only after adoption.

`test_reuse_workout_and_review_library_changes` saves a placement, adds its copy to a Program and confirms the new alternative appears only after review and adoption. `test_review_adopts_alternative_in_one_program_with_schedule_choice_and_history` rejects confirmation after either side changes, compares the full equipment list for both alternatives on each side, checks the other Program and verifies that the remembered alternative starts with three sets and the weekday assignment survives.

`test_review_same_name_replacement` compares the copied author's barbell cues and unknown requirements with a same-name private Exercise's dumbbell cues before adoption. `test_preview_duplicate_library_workouts_before_copying` checks unique preview labels even when a Workout already uses a numbered name. `test_saved_alternative_editor_distinguishes_private_exercise` checks the editor receives the correct identities and privacy flags for a saved private alternative and a same-name catalog Exercise. `test_workout_migration_offline_sql` renders upgrade and downgrade SQL for SQLite and PostgreSQL. `test_offline_downgrade_keeps_history_when_library_blocks_it` executes the SQLite downgrade and verifies a Library Workout blocks it before history is lost. Live PostgreSQL remains unverified.

`test_separate_hold_prescription` checks the Workout shows the timed target, Separate and 4.5 kg, then the last Left result of 33 seconds. This case has local SQLite coverage. Live PostgreSQL remains unverified.

`test_pre_upgrade_library_revision_detects_strength_edits` reviews a placement saved before timed prescriptions. The Library source still matches until its load or side changes.

`test_correction_preserves_reviewed_workout_choices` checks both copies of Knee Tendon Conditioning retain Wall Sit at option index one for 30 seconds with no extra equipment, even when the renamed catalog entry requires a bench. The stored prescription is checked on SQLite and PostgreSQL.

For #371, `test_save_and_copy_workout_preserves_order_targets_and_private_edits` verifies that the cover survives saving a placement to Library and copying into two Programs. Changing one cover leaves the other copies alone. `test_workout_publication_is_independent_and_private` checks the public cover and a reader’s copy after a private change. `test_workout_cover_legacy_writers` checks SQLite rows added before and after the migration. PostgreSQL 17 also retained both the edited cover and a legacy insert in a local upgrade check.

For #369, `test_reuse_workout_and_review_library_changes` shows the new bench alternative only in the Library source. Keeping the placement leaves it unchanged and explicit adoption adds the alternative while retaining the Supplementary role. Compared the review with the study’s Workout preview in both themes at 390×844 and 1280×900 in Chromium. Production shows both covers and prescriptions, stacked on phones and paired on desktop, with Keep and Adopt after the details.
