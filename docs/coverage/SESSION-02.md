# SESSION-02

## Current browser evidence

### Session Set controls (#444)

At 390 and 1280 px in both themes, `test_set_control_propagation`
logs 0 kg × 7 on the left and finds a blank load on the right before
entering 12 kg × 9. Both corrections start from the accepted values.
`test_first_workout_weight_suggestions` keeps 20 kg typed while the
placeholder changes after Undo and correction.

### Active Session entry and navigation (#443)

`test_focused_training` checks prior performance beside the eight-rep target.
`test_exercise_guide_and_picker` keeps a typed 45 kg through guide dismissal,
then switches and verifies the replacement instructions and dose.

`test_first_workout_weight_suggestions` checks a blank first weight at 390 and 1280 px. After logging 12.5 kg, one increment gives 15 kg. Undo, zero and corrections update the next suggestion while preserving a typed 20 kg. Reloading and logging the third set accepts the corrected 15 kg.

`test_set_suggestions_validation_finish_and_abandon_paths` verifies that a 55 kg historical suggestion takes priority over the first set’s 65 kg, while the third set without history suggests the second set’s saved 50 kg.

`test_focused_training` compares 62 kg and 11 reps last time with an eight-rep target at 390 and 1280 px. It checks the optional weight increase prompt and that Use last still copies 62 kg and 11 reps.

`test_adjust_strength_and_rest` reloads after changing the increment to 1.25 kg. It increases the previous 62 kg to 63.25 kg, changes a typed 22.1 kg to 23.35 kg and decreases 11 suggested reps to 10.

`test_set_suggestions_validation_finish_and_abandon_paths` compares six previous reps at 60 kg with a target of ten. It checks the prompt to aim for seven at 60 kg and that Use last copies six. It overrides the suggested values and applies a prior zero suggestion.

`e2e/test_hold_progress.py::test_confirm_resistance_after_three_holds` checks the review at 390 and 1280 px. The next active hold retains the 4 kg suggestion after three successes. Confirming 5 kg fills an empty field only after the comfort check. Reloading restores the unchanged suggestion.

## Other evidence and remaining checks

`test_weight_only_suggestion_stays_on_the_logged_set` logs 75 kg with blank reps on set two only. After finishing and starting again, both sets suggest eight prescribed reps and only set two suggests 75 kg.

The workout history test `test_active_session_detail_assembles_suggestions_per_exercise_and_set` checks separate targets and prior values for repeated occurrences, including zero and fallback to prescribed reps. `test_mixed_session_cards_keep_each_occurrence_after_choice_and_reorder` verifies over HTTP that only the second strength occurrence suggests its prior 45 kg and six reps.

`test_power_loads_survive_switching_lifts_and_training_days` records 75 kg on Lower Power, 25 kg on a different choice and 55 kg for the same lift on Lower Hypertrophy. Returning to the original lift on Lower Power suggests 75 kg.

`test_power_loads_survive_switching_lifts_and_training_days` switches from a remembered Dumbbell lift to Barbell and checks the 75 kg suggestion excludes 25 and 55 kg from other occurrences. The three-load comparison uses HTTP only.

`test_setup_defaults_resume_switch_and_remember_only_compatible_work` checks that only the compatible remembered Curl suggests its prior 12 kg. The Barbell default has no such suggestion. Covered over HTTP.

`test_remember_partial_hold_across_target_edits` checks the prior right-side load appears with no reps field. `test_separate_rep_suggestions_are_private_and_follow_each_side` verifies separate 10 kg × 7 and 12 kg × 9 suggestions on restart and denies another account’s log. This case has local SQLite coverage. Live PostgreSQL remains unverified.

`test_standalone_progress_across_local_weeks` checks the previous 30 kg suggestion on the next Library start.
