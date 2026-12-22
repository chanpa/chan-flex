# Night Shift verification map

See the [updated side-by-side comparisons for #388](verified.md) with the same training history on both sides.

Numbers follow [#358](https://github.com/chanpa/chan-flex/issues/358). Each row summarizes selected test assertions. See [PR checks](https://github.com/chanpa/chan-flex/pull/385/checks) for run results by commit and [story evidence](../coverage/) for additional service, migration and manual checks. The eight acceptance journeys span multiple fixtures and tests.

See the [page parity audit](parity-audit.md) for remaining differences and production-only flows after the port.

## Screen comparisons

Each sheet pairs the local site with the pinned study at 390 × 844 and 1280 × 900 in dark and light Chromium. These are first-viewport samples from individual issues. See the [baseline](README.md) for the original site and reference revision. Compare hierarchy and available actions across different fixture data. The shell sample predates the Dashboard redesign. Reporting, publication review, visit scheduling and confirmation use nearby study screens for context where there is no equivalent.

- [Shell](sheets/360-dashboard.webp) · [Dashboard](sheets/361-lead.webp) · [Week](sheets/362-week.webp) · [Library](sheets/363-mine.webp)
- [Discover](sheets/364-Programs.webp) · [Exercise](sheets/365-curl.webp) · [Workout](sheets/366-sheet.webp) · [Program](sheets/367-expanded.webp) · [Report](sheets/368-report.webp) · [Revision](sheets/369-preview.webp)
- [Roles](sheets/370-roles.webp) · [Draft](sheets/371-draft.webp) · [Editor](sheets/372-editor.webp) · [Placement](sheets/373-plan.webp)
- [Options](sheets/374-options.webp) · [Logging](sheets/375-log.webp) · [Hold](sheets/376-hold.webp) · [Cardio](sheets/377-timer.webp) · [Visit](sheets/378-visit.webp)
- [Results](sheets/379-report.webp) · [Confirmation](sheets/380-confirm.webp) · [Overview](sheets/381-final.webp) · [Exercises](sheets/382-final.webp) · [Programs](sheets/383-program.webp) · [Workouts](sheets/383-workout.webp)

## Browser assertions

Test names below omit the common `test_` prefix in [e2e](../../e2e/).

| # | Product stories | What the tests check | Browser tests |
|---|---|---|---|
| 1 | ACCESS-01 | Visitor sees Google sign-in linking to the login route. | `landing_page_offers_google_sign_in` |
| 2 | NAV-01 | Desktop header orders Dashboard through Discover. | `local_sign_in_sign_out_navigation_and_theme` |
| 3 | NAV-01 | Phone navigation stays labeled and long collection names fit. | `local_sign_in_sign_out_navigation_and_theme`, `library_tabs_stay_put_with_long_names` |
| 4 | NAV-01, SESSION-03, PLAN-03 | Next set stays reachable and nested editing provides an exit. | `phone_keeps_next_set_reachable`, `nested_program_builder` |
| 5 | ACCESS-02, NAV-01 | Account opens Settings and allows logout. | `local_sign_in_sign_out_navigation_and_theme`, `theme_and_account_keyboard_navigation` |
| 6 | NAV-02, SESSION-10 | Theme survives reload without losing notes or a paused hold. | `training_options_and_resume`, `mobile_hold_and_cardio` |
| 7 | NAV-01 | Detail links preserve origin and catalog position. | `contextual_progress_shortcuts_and_return_navigation`, `discover_source_bookmark_and_position` |
| 8 | NAV-01 | Keyboard opens menus and dialogs and restores focus on exit. | `theme_and_account_keyboard_navigation`, `nested_workout_exercise_return` |
| 9 | HOME-01, EX-03 | Empty Dashboard offers actions and invalid Exercise input can be corrected. | `dashboard_shortcuts_and_empty_state`, `private_exercise_live_roles_and_retry` |
| 10 | HOME-01, SESSION-01 | Active progress links back to the same Session. | `dashboard_shortcuts_and_empty_state`, `dashboard_trains_across_two_programs` |
| 11 | HOME-01, PLAN-02 | Scheduled today and Next Workout share one start button. | `dashboard_trains_across_two_programs` |
| 12 | HOME-01, PLAN-01 | Both Programs remain accessible through pause and resume. | `dashboard_trains_across_two_programs`, `pause_resume_current_programs` |
| 13 | PLAN-12, PLAN-13 | Personal reminders and tendon routines can be managed separately. | `manage_supplementary_reminder`, `tendon_health` |
| 14 | HOME-01, PROGRESS-01, PROGRESS-02 | Goal, day links, trend and saved time zone remain usable. | `weekly_goal_and_day_links`, `local_sign_in_sign_out_navigation_and_theme` |
| 15 | HOME-01 | Empty planning links and catalog Follow lead to training. | `dashboard_shortcuts_and_empty_state`, `follow_restore_and_start_a_catalog_program_on_mobile_and_desktop` |
| 16 | NAV-01, PLAN-01 | Current and the three collections retain their navigation. | `pause_resume_current_programs`, `library_tabs_stay_put_with_long_names` |
| 17 | EX-01, CATALOG-01 | All collection views support search and show empty results. | `all_library_views_keep_search_and_fit`, `library_search_and_return_on_short_phone` |
| 18 | PLAN-05, PLAN-06, PLAN-09 | Stopped Runs remain available after restart or restore. | `past_programs`, `plans_can_be_archived_and_restored_from_planning` |
| 19 | PLAN-08, NAV-01 | Discover opens Programs and supports switching catalogs. | `official_program_discovery_from_programs`, `discover_scopes_and_return` |
| 20 | EX-01, PLAN-08 | Source, search, view and bookmarks survive return. | `discover_scopes_and_return`, `discover_source_bookmark_and_position` |
| 21 | PLAN-08 | Search combines with equipment presets and inventories. | `discover_and_train_with_setup`, `setup_inventories` |
| 22 | EX-01 | Tendon, activity, muscle and equipment filters narrow results. | `tendon_discovery`, `exercise_filters_persist_across_catalog_pages`, `exercise_catalog_discovers_cardio_and_strength_on_mobile_and_desktop` |
| 23 | PLAN-08, PLAN-11 | Program revision, frequency and ordered expandable prescriptions are visible. | `nested_program_return`, `program_preview_alternatives` |
| 24 | PLAN-04 | Attribution, counts, alternatives, rest, equipment and instructions appear together. | `workout_preview_alternatives` |
| 25 | PLAN-04 | Figure moves from beside the title to below it on phones. | `workout_preview_alternatives` |
| 26 | PLAN-04 | Preview lists both options and a personal start uses the preferred one. | `workout_preview_alternatives`, `discover_and_train_with_setup` |
| 27 | EX-02 | Both forearms, role fills and white untargeted regions render. | `exercise_catalog_discovers_cardio_and_strength_on_mobile_and_desktop`, `private_exercise_live_roles_and_retry` |
| 28 | EX-02, PLAN-04 | Workout names expand and Exercise roles have text labels. | `nested_workout_exercise_return`, `exercise_catalog_discovers_cardio_and_strength_on_mobile_and_desktop` |
| 29 | EX-02, EX-03 | Exercise details distinguish strength anatomy from cardio measurements. | `exercise_catalog_discovers_cardio_and_strength_on_mobile_and_desktop`, `create_and_rediscover_custom_cardio_exercise` |
| 30 | PLAN-08, EX-02 | Back restores filters, expansion, scroll, names and focus. | `nested_program_return`, `nested_workout_exercise_return`, `template_return` |
| 31 | CATALOG-01, PLAN-09, SESSION-01 | Bookmark, independent start, placement, copy and Follow have distinct effects. | `catalog_workout_actions`, `follow_restore_and_start_a_catalog_program_on_mobile_and_desktop` |
| 32 | PLAN-10, PLAN-11, ACCESS-02 | Private links reject another account and reporting and revision controls work across publication changes. | `publish_workout_variation_on_phone`, `report_submission_confirmation_on_phone_and_desktop`, `community_revision_withdraw_and_republish_on_phone_and_desktop` |
| 33 | PLAN-01, PLAN-03 | Template replacement and Library copying preserve independent drafts. | `apply_workout_template`, `program_template_and_library_copy` |
| 34 | PLAN-01, PLAN-02 | Program notes, nested Workouts and schedule edits survive navigation. | `nested_program_builder`, `placement_return_and_week` |
| 35 | PLAN-01, PLAN-03 | Nested creation and Library reuse preserve the parent. | `nested_program_builder`, `program_template_and_library_copy` |
| 36 | PLAN-02, PLAN-12 | Placement roles, flexible days and personal cadence are editable. | `placement_return_and_week`, `supplementary_workout_settings` |
| 37 | PLAN-03 | Mixed drafting supports replacement, reordering and undo. | `mixed_draft` |
| 38 | PLAN-03, SESSION-10 | Lifting, hold and cardio targets retain their order and units. | `mixed_draft`, `plans_two_walks_around_a_lift` |
| 39 | EX-03, PLAN-03 | Private creation updates roles and preserves parent targets. | `private_exercise_live_roles_and_retry`, `private_editor_keeps_parent_targets` |
| 40 | PLAN-01, EX-03 | Cancel and validation separate parent saves from private Exercise creation. | `nested_program_builder`, `cancel_workout_keeps_saved_exercise` |
| 41 | PLAN-04, PLAN-05, PROGRESS-12 | Placement adoption, removal and future targets require separate actions. | `reuse_workout_and_review_library_changes`, `remove_supplementary_workout`, `review_next_targets` |
| 42 | SESSION-02, SESSION-03 | Previous values are comparable and the next log control stays visible. | `session_page_shows_previous_weight_and_rep_comparisons`, `phone_keeps_next_set_reachable` |
| 43 | SESSION-07 | Keyboard moves and pending choice replies preserve logged work. | `move_unfinished_by_keyboard`, `choice_and_completion_while_drag_and_first_set_replies_wait` |
| 44 | SESSION-03, SESSION-04 | Load adjustments, separate-side corrections notes and zero discomfort are retained. | `adjust_strength_and_rest`, `separate_plank_correction`, `active_workout_logs_set_and_finishes_session`, `confirm_resistance_after_three_holds` |
| 45 | SESSION-10 | Preparation, cues, pause, overtime and rest controls work together. | `mobile_hold_and_cardio`, `adjust_strength_and_rest` |
| 46 | SESSION-08, SESSION-09 | Timed and manually edited cardio results feed pace comparisons. | `mobile_mixed_session_records_repeated_cardio_and_strength`, `mobile_hold_and_cardio`, `cardio_exercise_chart_selection_and_drilldown` |
| 47 | SESSION-01, SESSION-09 | Resume keeps results and duplicate clicks and conflicting starts are handled. | `ui_created_workout_starts_resumes_and_blocks_cross_program_start`, `rendered_set_row_ignores_duplicate_click_while_save_is_pending`, `mobile_hold_and_cardio` |
| 48 | SESSION-05, SESSION-06, SESSION-11 | Incomplete work prompts review and paired Workouts finish separately. | `review_unfinished_exercises_before_finishing`, `set_suggestions_validation_finish_and_abandon_paths`, `dashboard_visit` |
| 49 | HISTORY-02, PROGRESS-12 | Results expose notes, records and a separate target review. | `filter_session_history_and_return`, `personal_records_agree_across_exercise_overview_and_finished_session`, `review_next_targets` |
| 50 | HISTORY-01, HISTORY-03 | Filtered return and cancellation retain the attempt and confirmed deletion removes it. | `filter_session_history_and_return`, `session_history_links_summaries_deletion_and_empty_state` |
| 51 | PROGRESS-03, PROGRESS-05, PROGRESS-06 | Progress tabs, metrics, ranges and Run filters scope the data. | `progress_visuals`, `cardio_workout_and_program_progress_filters_and_drills_into_session`, `workout_progress_switches_metric_and_links_finished_attempts` |
| 52 | PROGRESS-08, PROGRESS-09 | Chart selection follows the table and survives a Session visit. | `overview_selection_survives_session_visit`, `progress_chart_and_table_keep_the_return_path` |
| 53 | PROGRESS-01, PROGRESS-07, PROGRESS-11 | Period comparisons and personal records agree with finished results. | `overview_statistics_compare_custom_period_with_previous_week`, `personal_records_agree_across_exercise_overview_and_finished_session`, `cardio_milestone_across_exercise_overview_and_finished_session` |
| 54 | PROGRESS-04, PROGRESS-10, PROGRESS-12 | Pace direction, hold eligibility and explicit future load changes are visible. | `cardio_exercise_chart_selection_and_drilldown`, `confirm_resistance_after_three_holds`, `review_next_targets` |

## Additional checks

- For 21, `test_discover_filters_published_programs` combines goals, experience, frequency and duration and checks the exact set of Official results.
- For 26, `test_private_workout_alternative_requires_current_consent` verifies that the personal chest region stays secondary while the public preview includes all alternatives and shows primary.
- For 50 and 53, `test_repeated_exercise_records_agree_with_overview_after_deleting_baseline` checks 1,010 kg volume, excludes an incomplete 200 kg set and compares records after deletion.

## Integrated checks

History from `eb6db6e` to `bede58e` includes #359–383. The 17 Chromium
modules below passed 134 cases together during #384. The four additional
checks above and in PLAN-07 passed separately. The table maps those checks
and other issue-level evidence to outcomes. These runs cover segments of
the acceptance journeys with isolated local accounts.

| Journey | Modules under `e2e/test_*.py` or manual checks |
|---|---|
| 1. New and returning accounts | access_and_dashboard, dashboard_training, application_journeys |
| 2. Search and preview return | library_navigation, catalog_journeys. `test_template_return` in workout_creation checks both template pickers. |
| 3. Muscle roles and alternative choices | catalog_journeys, exercise_alternatives |
| 4. Authoring and Run lifecycle | workout_creation, run_journey |
| 5. Publication and privacy | community_reports, workout_publication, catalog_journeys |
| 6. Training, correction and conflict | active_session_js, hold_timer, cardio_session, workout_order, dashboard_visit |
| 7. History and recalculation | progress_visuals, progress_workout_journey, application_journeys and the deletion check above |
| 8. Display and upgrade | Comparison sheets, Linux visual checks, browser and package rehearsals below |

### Display and controls

After correcting enlarged navigation and wrapping the activity scale, 25
Chromium cases passed across ui_regressions, access_and_dashboard and
progress_visuals. `test_large_text_navigation` sets root text to 150% and 200% at 320,
390, 780, 781, 1100, 1101 and 1280 px. Reviewed the four new screens at
both screenshot widths in each palette. The Dashboard date and seeded
week agree. Muscle names stay above the preview actions, the selected
cover is outlined and the logging action is visible. All 24 [PNG
comparisons](../../e2e/screenshots/) passed with updates disabled.

A separate Playwright rehearsal passed 14 cases each in Chromium
153.0.8010.12, Firefox 155 and WebKit 26.6. It repeated local sign-in,
keyboard navigation, Workout options and `test_mobile_hold_and_cardio`.
At 320 × 568, 390 × 844, 667 × 375, 768 × 1024, 780 × 680, 781 × 680
and 1280 × 900 it tapped the five destinations and followed a legacy
Progress link to Exercise detail without page overflow. Chromium emulated
34 px bottom and 12 px side insets. Firefox used touch with explicit
viewport sizes. WebKit used a GStreamer audio sink. The timer test
counted oscillator starts and simulated vibration calls. Physical cues
and native mobile browser chrome remain unverified.

### Packaging and cache

A clean host reconstruction of the Docker copy rules at `bede58e`
returned 404 for both Barlow weights. With the #384 allowlist correction
the production dependency install and application import succeeded,
Tailwind reproduced the committed CSS and Chromium loaded both weights
and Anton. The host lacked a Docker daemon. The image job separately
builds the image and runs `scripts/smoke-docker.sh`.

For the warm-cache rehearsal, local accounts on `eb6db6e` revisited
Discover Workouts with zero transferred CSS bytes. After a same-origin
restart with the upgraded SQLite database and corrected package, ordinary
reload kept the account, URL and palette and fetched versioned CSS and
scripts. Chromium covered 320 light, 390 dark and 1280 in both palettes.
On both phones, shrinking to 310 px high allowed a failed Workout save,
retained 52.5 kg, accepted a ten-minute cardio correction and reopened
the saved Workout. The [rollback rehearsal](rollback.md) explains why
recovery must preserve the new migration files.

## Evidence limits

- The landing check verifies the Google entry link. Signed-in journeys use local accounts. They do not exercise a live Google callback.
- Keyboard and viewport assertions cover specific controls. They cannot establish screen-reader output, physical keyboard occlusion on a phone or the feel of device vibration.
- The sheets show selected states during development. Use the integrated checks for regressions. Images alone cannot establish role precedence, privacy, history recalculation or cache behavior.
- [PLAN-07](../coverage/PLAN-07.md) covers local sample starts through `test_local_sign_in_can_open_and_start_ordered_sample_workouts` at the HTTP layer. [OPS-08](../coverage/OPS-08.md) covers test infrastructure separately.
