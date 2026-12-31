# HISTORY-02

## Current browser evidence

### Integrated verification (#447)

`test_finished_report` checks the 682 kg report, expands results,
cancels the marked delete confirmation and restores focus to Delete session.

### Review and Finish (#446)

`test_ui_screenshots_finish` compares the logged review, three saved results in
Finish and the 35:17 report at both widths and themes. `test_finished_report`
opens saved set results and verifies the 682 kg historical total.

### Progress charts and attempts (#442)

`test_cardio_exercise_chart_selection_and_drilldown` opens the selected swim
report and checks Back restores its two notes, selected marker and filtered URL.
`test_metric_propagation` changes comparison tags on both Workout details and the
report without changing their headings.

### Session history and reports (#440)

`test_finished_report` compares the same 682 kg attempt on its direct page,
through Workout Progress’s selected point and through its history sheet.
Each report has the same cover and Exercise text. Enter toggles the first
result, Show all expands it, and Next targets shows loading, an alert with
Close focused after failure, then a focused title on retry. Escape restores
the opener. `test_saved_result_propagation` checks separate 100 m, 200 m and
1000 m efforts by note and a historical 75 with no invented unit or target.
The same temporary suffix used in live logging reaches each saved value and
each two-minute target, then disappears when the template is restored.

### Collection headings (#455)

`test_collection_heading_propagation` checks that Sessions remains a
section label above the reopened report and that its primary title matches
the final breadcrumb. `test_collection_heading_keyboard` follows Back to
Sessions with Enter. `test_contextual_progress_shortcuts_and_return_navigation`
checks contextual return navigation.

`test_session_filters_and_later_record` checks that the first Exercise and a later personal record open automatically while the intervening Exercise stays collapsed.

`test_review_next_targets` opens review from a Finished Session in Chromium.

`test_active_session_completions_move_to_bottom_and_preserve_order` checks saved order with incomplete and fully completed sessions. `test_contextual_progress_shortcuts_and_return_navigation` opens Exercise Progress from a Finished Session and returns. `test_cardio_milestone_across_exercise_overview_and_finished_session` checks one list of personal records with the winning 100 m time and improvement over the previous best.

`test_mobile_mixed_session_records_repeated_cardio_and_strength` checks strength-only, mixed and Cardio-only summaries. In the longer mixed Session, the first Exercise starts expanded and the last starts collapsed. The test checks skipped results. After Show all it verifies the corrected pace, 297.5 kg, 16 minutes, 1.5 km and 0 kcal. The Cardio-only summary omits unrecorded distance and calories.

`test_filter_session_history_and_return` checks 682 kg, a visible total of 11 reps below the Exercises, a +202 kg comparison with the previous attempt, Next time and the Workout progress link at 390 px. Both Exercises in this short Session start expanded. The test hides a visible set note with Enter, restores it with Show all and reopens the individual result by keyboard. `test_session_history_links_summaries_deletion_and_empty_state` checks the 400 kg summary, Workout complete and the Done link to Dashboard. Reopening from the Done row shows 400 kg and 8 reps and omits the Done link.

## Other evidence and remaining checks

`test_separate_hold_prescription` checks the saved 30-second target, 4.5 kg,
separate sides and 20-second rest. The left side shows 10 kg for 33 seconds.
The right side is marked partial and missing.

`test_report_skips_empty_finishes` compares the latest qualifying attempt to the prior one across an empty finish. It verifies a gain of 100 kg and shows 52 minutes 44 seconds less training as −53 min.

`test_finished_session_summary_uses_recorded_values_on_completed_sets` checks a duration of 1:00:00, completed sets, total reps and volume. Missing volume stays hidden while zero and fractional kilograms remain visible. `test_finished_session_distinguishes_recorded_zero_from_missing_values` checks per-Exercise comparisons and the separate display of zero and missing weight or reps.

`tests/test_next_targets.py::test_mixed_targets_stay_on_one_placement` checks Program guidance, atomic rejection of incomplete cardio targets and confirmation for one placement. The active and finished prescription, Library source and second placement keep 500 m while the next start shows 525 m. Archived targets reject reads and writes.

`test_history_totals_keep_saved_cardio_after_replacing_targets_and_archiving` checks elapsed time versus cardio duration, normalized km from m and km, separate repeated targets, skipped status, completion order and rejected writes to Finished Sessions. Workout history tests cover prior comparisons and legacy strength results. `test_cardio_records_use_individual_efforts_and_recalculate_after_deletion` verifies the Finished Session’s records are keyed by the winning occurrence ID. `e2e/test_exercise_alternatives.py` checks selected targets and totals across two attempts. `test_recorded_cardio_survives_removal_without_a_prescription` checks missing and partial saved order, retains the archived occurrence and displays a saved 12-minute result and note without inferring the current distance unit. A disposable Chromium check at 390 and 1280 px confirmed this result appeared without an empty Targets section. `test_legacy_cardio_plan_keeps_sets_without_inventing_targets` verifies a strength-style Cardio occurrence retains its logged set and rest after removal, rejects cardio logging and creates no Cardio result. The latter case lacks browser coverage. `test_resume_and_reorder_keep_recorded_cardio_without_a_prescription` reopens a Finished Session with its original duration, unitless distance and note after reordering.

`test_mixed_session_cards_keep_each_occurrence_after_choice_and_reorder` chooses an option, reorders, logs a repeated lift and finishes. After a plan edit, history retains the chosen 12 reps, shows the completed lift last with its own comparison and note, and omits recording, ordering and choice controls. This combined case runs over HTTP only.

`test_official_upgrade_review_preserves_history` verifies the 65 kg squat, captured prescription and prior Run ID survive both Keep and Adopt. This uses SQLite and HTTP.

`test_progress_tracks_performed_alternatives_across_plan_edits` excludes untouched strength and Cardio defaults from detail and skipped work, then reopens earlier saved targets. Empty default history has HTTP coverage only.

`test_setup_defaults_resume_switch_and_remember_only_compatible_work` checks that neither the untouched Barbell lift nor a Skipped label appears in Finished Session detail over HTTP.

`test_restart_and_adoption_keep_reviewed_alternatives_and_records` exercises both sources. A change to an alternative’s Exercise type rejects adoption and preserves the original Workout. After adoption a 45 kg set beats the prior 40 kg best while history keeps the earlier name. `test_finished_session_keeps_name_and_progress_after_rename` checks the previous label in history and the performance under the new label in Progress.

`test_cardio_choices_match_across_previews_and_follow` checks Finished Session detail keeps a swimming target of 500 unitless when its source supplied no distance unit.

`test_plank_review_preserves_rep_history` checks seven recorded Plank reps survive explicit review and a new 25-second left-only target. The separate hold browser test checks corrected seconds and a missing right side. Chromium’s `test_separate_plank_correction` checks the 30-second Side Plank editor, left correction to 32 seconds after reload and the missing right side at 390 and 1280 px. `test_plank_upgrade_retains_rep_targets_and_results` upgrades SQLite, retains eight prescribed and seven recorded reps and verifies both timed catalog entries. Live PostgreSQL and physical phones remain unverified.

After Finish, `test_separate_hold_prescription` returns to Sessions and checks zero completed sets for Left alone. `test_official_timed_plank_and_two_sides` returns to the same list and checks one completed set for both sides.

`test_hold_workload` checks 52 seconds in session totals. `test_hold_records` checks two distinct records from a partial set. `test_private_cardio_rating` verifies a zero rating on the Finished Session. Record details have ASGI coverage only for holds.

`test_standalone_progress_across_local_weeks` finds the archived Workout link and both weight and fastest kilometre records on the Finished Session.

`test_plank_upgrade_retains_rep_targets_and_results` upgrades a SQLite installation, keeps the eight-rep target and seven completed reps on the old ID and binds Plank and Side Plank keys to the separate timed replacements. This historical fixture has not run on PostgreSQL.

`test_upgrade_reserves_original_plank_ids` checks both original Plank and Side Plank IDs on SQLite and PostgreSQL. After correction, each archived rep row keeps its link to the seconds row, and only the seconds row receives the Official key.

`test_finished_session_keeps_name_and_progress_after_rename` checks the Finished Session still displays the original name while Progress for the same ID shows the corrected name and 42 kg. This HTTP case uses SQLite.

`test_retirement_keeps_training_but_blocks_distribution` finds the recorded 137 kg on the Finished Session after retirement. Restoration of the original ID is tested separately from session detail. Retirement-specific checks use service and HTTP tests only.

`test_report_skips_empty_finishes` checks that an empty earlier finish yields no comparison alone and that a qualifying attempt before an empty finish supplies the report link and +100 kg volume comparison.
