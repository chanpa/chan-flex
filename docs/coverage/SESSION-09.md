# SESSION-09

## Current browser evidence

### Review and Finish (#446)

`test_finish_refresh_after_another_tab_times_a_different_option` checks focus on
Refresh session and preserves the 05:15 draft until refresh. A fresh decision
names Outdoor Walking before discarding the timer.
`test_mobile_mixed_session_records_repeated_cardio_and_strength` exercises Keep
training, discard and record.

### Hold and Cardio timers (#445)

`test_finish_refresh_after_another_tab_times_a_different_option` checks
focused Refresh session at both widths in both themes. The other effort
retains 05:15 until the user presses Enter. The refreshed Finish decision
names Outdoor Walking instead of Cycling. `test_effort_timer_propagation`
retries an interrupted Start and checks focus through Pause and Resume.

`test_use_last_preserves_cardio_timer_and_validates_metres` applies a previous result to a running timer, pauses, corrects the entry and checks that saving removes the pending timer warning from Finish.

`test_running_timer_keeps_focus_when_later_hold_pauses` starts a hold, switches to earlier Cardio with the keyboard and reloads. The running Cardio editor stays selected. Resuming the hold selects it again through reload.

`test_mobile_hold_and_cardio` starts Cardio to pause a resumed hold, then starts the opposite side to pause Cardio. It uses the Timer running button with its clock icon to return to the correct side and checks the 20 px rest countdown after reload. `test_mobile_mixed_session_records_repeated_cardio_and_strength` checks the icon on Record duration and finish before submitting the result.

`test_mobile_mixed_session_records_repeated_cardio_and_strength` checks the timer advances toward a 900-second target while a distance-only occurrence omits the time bar. After reload, reopening and Resume, the training bar links to the running occurrence even when the exercise names match. The mixed mobile session switches between repeated timers, reloads while running, navigates away while paused, then resumes and stops to review the duration.

## Other evidence and remaining checks

`test_switching_timers_rejects_a_delayed_stop_and_excludes_paused_time` checks that a pre-switch revision returns a conflict with the first timer frozen at 2.5 seconds and only the second running. Resuming the first excludes eight paused seconds and records four seconds only after fresh review. HTTP tests also verify reopening, concurrent starts, stale retries and rejection after Finish. Browser coverage uses Chromium mobile emulation.

`test_follow_choose_resume_and_switch_options` cancels a switch with Pause timer still available, then switches away and back to a fresh Start timer at both widths. `test_progress_tracks_performed_alternatives_across_plan_edits` checks stale timer revisions over HTTP.

`test_progress_tracks_performed_alternatives_across_plan_edits` starts Cycling twice around a switch to Walking. The first timer’s Pause, switch and confirmed Finish requests all return 409 even at the same timer revision. The Pause conflict includes the current running timer and unchanged revision.

`test_late_timer_snapshot_preserves_new_selection_duration` delays a second timer’s successful Start response until after switching away and back. Chromium shows the second timer running and keeps the new duration. `test_stale_timer_controls_and_finish_review_after_reselection` switches away and back in another tab. The stale Pause resets the first clock to Ready and keeps the entered duration on a different effort stopped in the other tab.

`test_cardio_timer_reopens_and_excludes_paused_time` resumes both Library and Program timers with 12.5 seconds paused and stops at 20 seconds.
