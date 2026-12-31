# SESSION-11

## Current browser evidence

### Review and Finish (#446)

`test_dashboard_visit` retries Practice after discard, then offers Lift on the
reloaded report and Dashboard. Progress lists each qualifying attempt once and the
weekly table shows four sessions.

### Active Session entry and navigation (#443)

`test_dashboard_visit` retries the visit start and Continue after failure,
resumes a Supplementary attempt and checks that Lift remains next until
the Regular Workout finishes. `test_training_options_and_resume` checks
the minimized attempt separately.

### Schedules and visits (#439)

In both themes at 390 and 1280 px, `test_schedule_propagation` opens
the planner on Dashboard, Current and a Regular Workout. It verifies
that Omit removes Practice from the live order and Before restores it
ahead of Lift. It finishes Practice, finds the same handoff on the report
and both training lists, and ends the visit. The no-script controls use
the same three choices and accept Omit.

`test_dashboard_visit` returns a 503 once each for a reminder start, Start
visit and Continue. Escape clears Saving and returns focus to the enabled
button. Retrying opens the selected Workout in each case.

`test_dashboard_visit` starts independently and checks both Supplementary copies remain due. It opens Pair workouts on Dashboard, chooses the Regular Workout when prompted, places Practice at placement 4 before Lift and omits placement 3. After resuming, discarding and retrying, a qualifying finish moves one copy to Upcoming. Lift stays next until it finishes. The weekly table then counts four sessions and links to both new attempts.

The same test places Practice after Pull. Ending early and omitting it once both preserve the After preference. Completing both orders leaves placement 4 set to Before and placement 3 set to After.

## Other evidence and remaining checks

`test_private_visit_keeps_selected_day_across_retry` checks isolation, replay and stale requests through HTTP. The browser journey now starts independently from Library before training either placement. Browser checks cover Chromium at 390px, with retry and next-session navigation also checked at 1280px.

Compared the planner and handoff against the reference in Chromium at 390×844 and 1280×900 in both themes. The centered dialog uses grouped choices, a live order preview and a single start action. Estimated minutes update when the selected order omits a Workout. `test_dashboard_visit` checks this change from nine to six minutes, opens the two placement controls with JavaScript disabled and uses Continue for both visit orders. Placement labels distinguish same-name copies. The handoff includes Program and remaining order so a returning person can check which copy comes next.

`test_dashboard_visit` checks two distinct long Program names for identically named placement 2 copies at 390 px, including wrapping and Before/After order with full Program labels.
