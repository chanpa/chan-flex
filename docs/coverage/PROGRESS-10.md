# PROGRESS-10

## Current browser evidence

### Progress charts and attempts (#442)

`test_cardio_exercise_chart_selection_and_drilldown` checks the 2:40 min/100m
point, attempt and table after choosing a swim, switching distance and pace, and
filtering to one Workout. The row date matches the accessible point and the report
link leads to the selected swim. The subsequent rower uses min/500m.

`test_conditional_metric_propagation` pairs a walking pace of 8:00 min/km with
1.25 km and checks the distance against the Exercise and Overview charts and
tables on initial load and after two range changes.

`e2e/test_cardio_exercise_progress.py::test_cardio_exercise_chart_selection_and_drilldown` verifies the metric list, metres, swimming pace per 100 m and rowing pace per 500 m on mobile and desktop Chromium. It applies Program and Workout filters, opens the selected session’s efforts by touch or keyboard, and follows the Finished Session link. This also covers the cardio Exercise portions of PROGRESS-03, PROGRESS-04, PROGRESS-08 and PROGRESS-09. The PROGRESS-11 journey checks that a 2-minute milestone effort remains distinct from its 8-minute aggregate chart point.

`test_cardio_exercise_chart_selection_and_drilldown` also verifies the lower-is-faster pace cue and the selected swimming efforts after browser Back on touch and desktop.

## Other evidence and remaining checks

`test_repeated_efforts_keep_prescription_order_with_a_missing_position` checks that two walks recorded in reverse order appear in prescription order even when the second position is missing. `tests/test_cardio_exercise_progress.py` checks two 15-minute walks give one 30-minute point, separate Exercise identities, weighted heart rate/resistance/power, paired speed and pace, zero versus absent data, and date-filtered metric availability. `test_two_walks_make_one_duration_point_for_the_selected_exercise` also verifies each Exercise in a cardio-only history appears once in search. `test_completed_strength_set_does_not_add_skipped_cardio_to_search` excludes an unrecorded run from mixed history. `e2e/test_exercise_alternatives.py` checks separate cycling and walking attempts.

`test_swim_efforts_after_plan_change_keep_original_units_across_progress` reloads mixed units after changing the Exercise to cycling. Two swims yield one 210-second, 0.2 km point at approximately 3.43 km/h. A missing unit preserves the 50-second point with distance and speed absent. This plan change has service coverage only.

`test_standalone_progress_across_local_weeks` finds both Program and Standalone efforts on the running chart and isolates Library efforts by Workout.
