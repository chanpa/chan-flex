# PROGRESS-11

## Current browser evidence

### Progress charts and attempts (#442)

`test_cardio_milestone_across_exercise_overview_and_finished_session` checks the
fastest 100 m result at 120 s, the 30 s improvement over 150 s and the return to
Duration.

From the Finished Session, `test_cardio_milestone_across_exercise_overview_and_finished_session` opens Fastest 100 m. Duration is selected and the original gold marker is visible on both phone and desktop.

`e2e/test_cardio_exercise_progress.py::test_cardio_milestone_across_exercise_overview_and_finished_session` checks a gold Duration marker with the aggregate and the winning 100 m effort’s separate value, then follows it by touch or keyboard to the effort and Finished Session. Overview shows the same time, improvement and previous best and links to the same session.

`test_cardio_milestone_across_exercise_overview_and_finished_session` was rerun on the new chart at 390 and 1280 px. The winning 100 m swim remains distinct from the aggregate eight minutes.

## Other evidence and remaining checks

`test_distance_milestones_require_exact_individual_distances_and_lower_times`
checks that only an exact, faster effort qualifies.

`tests/test_cardio_exercise_progress.py` checks baselines, repeated efforts, strict ties including proportional rates, improved pace, speed, distance, duration and power, excluded measurements, treadmill/outdoor isolation, original snapshot activity and mixed units, and every exact milestone versus near distances and combined efforts. Date, Program and Workout filters cannot create records; deleting the former best recalculates the next record. Deletion recalculation is covered in integration; browser deletion and a dedicated dark-theme cardio marker check remain untested. `tests/test_alternative_progress.py` covers the chosen efforts. Separate cardio milestone coverage follows the same Exercise identity rules.

`test_swim_efforts_after_plan_change_keep_original_units_across_progress` reloads two 100 m efforts after a 150 m baseline. They improve pace, speed and the swimming milestone even after the Exercise becomes cycling. Their combined 200 m and 210 seconds earn neither distance nor duration records. The unknown-unit attempt earns no record. This mixed-unit reload has service coverage only.

`test_standalone_progress_across_local_weeks` checks the 450-second fastest kilometre on the independent finish after an earlier Program baseline.
