# SESSION-11

## Current browser evidence

`test_dashboard_visit` trains two copies from one Library source in mobile Chromium. It opens Pair workouts on the Regular placement and checks that both due choices appear and the Supplementary placement omits the shortcut. It checks that finishing an independent session leaves both due. It checks the visit order preview for Before, After and Omit, including the default After when a copy has no preference. It places Placement 4 before Lift, resumes, abandons, retries and sees only Placement 4 move to Upcoming. Next Workout stays on Lift until Lift finishes. The weekly count reaches four including the two earlier sessions and both new history links are present. Placement 3 follows Pull. Ending early and omitting once both preserve its After preference. Completing both orders leaves Placement 4 set to Before and Placement 3 set to After.

## Other evidence and remaining checks

`test_private_visit_keeps_selected_day_across_retry` checks isolation, replay and stale requests through HTTP. The browser journey now starts independently from Library before training either placement. Browser checks cover Chromium at 390px, with retry and next-session navigation also checked at 1280px.

Compared the planner and handoff against the reference in Chromium at 390×844 and 1280×900 in both themes. The centered dialog uses grouped choices, a live order preview and a single start action. Estimated minutes update when the selected order omits a Workout. `test_dashboard_visit` checks this change from nine to six minutes, opens the two placement controls with JavaScript disabled and uses Continue for both visit orders. Placement labels distinguish same-name copies. The handoff includes Program and remaining order so a returning person can check which copy comes next.

`test_dashboard_visit` checks two distinct long Program names for identically named placement 2 copies at 390 px, including wrapping and Before/After order with full Program labels.
