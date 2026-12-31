# SESSION-07

## Current browser evidence

### Session Set controls (#444)

`test_queue_counts_both_sides_as_one_set` keeps the exercise unfinished
after Left and counts one set after Right, including after reload.
`test_undo_reopens_final_set_and_keeps_sibling_draft` returns to the
14-rep set and preserves the 11-rep draft. Undo after reload opens only
the last effort and the earlier set remains completed.

### Active Session entry and navigation (#443)

`test_move_unfinished_by_keyboard` moves the squat to the top, checks
focus on the remaining Down action and reloads the saved order.
`test_keyboard_moves_stay_in_view` moves Goblet Squat down six times
with Enter at 390 × 450. The Down button keeps focus and stays fully
visible after every move.
`test_rejection_during_drag_keeps_preview_until_drop` checks rejection
during a later drag. `test_active_navigation_propagation` checks that all
three jump links redraw while only two move actions remain.

`test_drag_unfinished_exercise_shows_drop_position` drags Barbell Row by name. Dragging in jump mode or starting on a completed Exercise leaves the order unchanged. In Reorder, the second row shows a 2 px top edge in the theme accent before the order request. Dropping clears the line and reload keeps Barbell Row second. `test_active_session_completions_move_to_bottom_and_preserve_order` drags by the row number and checks that a partial Exercise remains movable and a completed one stays locked.

Manual checks in Chromium, Firefox and WebKit moved Lat Pulldown by its label and number and canceled a drag from the set count with Escape. Chromium touch emulation at 320 and 390 px moved it from fourth to third in light and dark themes. A quick swipe scrolled without saving. A brief hold followed by a drag saved one move. Dragging to the edge of a 24-Exercise list scrolled the dialog and moved the third Exercise to position 17, which persisted after reload. Physical touch devices remain unverified.

`test_focused_training` opens Reorder from the desktop queue using Enter. It checks the scope message and the drag hint on the Exercise link, then verifies that Done returns keyboard focus to Reorder. `test_training_controls_load_without_external_scripts` switches from jumping to reordering at 320 px with external scripts blocked. `test_queue_counts_both_sides_as_one_set` checks the jump instructions, set count and Completed group before and after reload for a separate-side set.

`test_choice_during_drag_keeps_order_editable` receives a choice before drop, checks the chosen ID in the order request, moves it by keyboard and verifies the saved order on reload. `test_queue_counts_both_sides_as_one_set` checks 0/1 after one side and 1/1 after both, including reload. `test_active_workout_logs_set_and_finishes_session` checks Exercise 02 after advancing and 01 when correcting the first Exercise.

`test_focused_training` jumps to another Exercise using Order at both widths. `test_active_session_saves_rapid_moves_in_order` drags queue entries and checks saved order or rollback with draft and focus retained.

`test_move_unfinished_by_keyboard` opens Order at 390 px and moves Back Squat ahead of Bench Press with Enter. Reload shows Back Squat as the current Exercise.

For #348, the [hosted drag failure](https://github.com/chanpa/chan-flex/actions/runs/50647206802/job/156280480415)
in `test_rejection_during_drag_keeps_preview_until_drop` captured a third
drag ending at y=707 on the first card. The target settled at y=1227.
Holding the third card at its old position reproduced the missed preview
for both 200 and 409. Measuring after both cards settled passed both cases
with the same delay and 16 more runs with diagnostics, four pairs at a time.

`test_discover_and_train_with_setup` switches Bench Press in both directions between Barbell and Dumbbell at 390 and 1280 px in Chromium on fresh and upgraded SQLite installations. Only one card ID changes. Reload preserves the new choice and the order of every card.

`test_choice_and_completion_while_drag_and_first_set_replies_wait` runs in desktop Chromium. The same drag is either accepted before the choice or rejected with 422 after it. Both paths retain the focused notes and unsaved text, show one chosen option and preserve the two completed positions through reload. The Workout still lists the original options in order.

`test_rejection_during_drag_keeps_preview_until_drop` rejects a previous move before mouseup. It verifies the preview survives and reload shows either the accepted drop or the last confirmed order if the drop fails or is canceled. Escape sends no new order request. `test_active_session_saves_rapid_moves_in_order` holds the first response while a second drag appears. It checks sequential requests, two successes and rollback after rejection, including a delayed response spanning a choice. It checks the completed card stays locked, compares the screen with a fresh page and reload, and verifies unchanged Workout order. `test_active_workout_logs_set_and_finishes_session` verifies that retrying after a lost response moves focus to the next Exercise and leaves Edit available. `test_phone_keeps_next_set_reachable` taps Log set 1 at 390 × 844 and checks the next action is fully visible and unobstructed. `test_active_session_completions_move_to_bottom_and_preserve_order` covers focus and visibility of the next Exercise, dragging, completion order, reload and unchanged planning order. `test_mobile_mixed_session_records_repeated_cardio_and_strength` delays the first cardio completion response until after the second, checks server completion order and keyboard focus, and rechecks order after correction and reload.

## Other evidence and remaining checks

`test_stale_order_after_choice_preserves_saved_positions_and_targets` verifies a stale ID returns 422 and preserves the accepted order, selected targets and original Workout options. `test_started_session_keeps_original_workout_prescription` verifies the captured positions and targets after reordering. Integration tests cover mixed unfinished permutations, immovable completed cards and persisted ordering across resume. Delayed drags are tested in desktop Chromium only. `test_missing_session_order_keeps_captured_positions_through_reorder_and_removal` checks the captured walk before strength when order is missing, then reloads the opposite order without changing the prescription. `test_stale_order_after_choice_preserves_saved_positions_and_targets` logs all three chosen sets and verifies repeated Exercises retain their saved order after Finish and removal. `test_resume_and_reorder_keep_recorded_cardio_without_a_prescription` covers both missing and saved order. Moving the completed run returns 409 and swapping two unfinished cards persists through reload and Finish.

`test_active_session_order_keeps_unfinished_first_and_completed_locked` checks that partial strength saves have no completion position. The final save and the resumed card agree on position zero, and attempting to move that card returns 409. The Session order module determines completion and validates the locked suffix. The browser uses those positions on load and on save instead of inspecting unfinished form rows or numbering completed cards itself.

`test_follow_choose_resume_and_switch_options` keeps squat entries during a choice, cancels switching with 37 kg intact and confirms a switch in the same card. Chromium checks both widths. Late order replies are covered separately by `test_choice_and_completion_while_drag_and_first_set_replies_wait`.

`test_follow_choose_resume_and_switch_options` delays a confirmed switch in Chromium at 390 and 1280 px. Duration stays read-only and Pause stays disabled until the request fails, then both controls recover.

`test_official_timed_plank_and_two_sides` checks the completion index after the second side. The separate hold test checks there is no index after just one side. This case has local SQLite coverage. Live PostgreSQL remains unverified.

After Finish, `test_separate_hold_prescription` returns to Sessions and checks zero completed sets for Left alone. `test_official_timed_plank_and_two_sides` returns to the same list and checks one completed set for both sides.

`test_mixed_order_retains_completed_positions_and_abandon_discards_results` moves Library exercises and verifies that resume retains their completion order after a correction.
