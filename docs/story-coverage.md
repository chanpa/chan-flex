# Product story coverage audit

On 2026-12-09, running `make test-e2e` and `make test` passed all 90 cases. Fifteen used Chromium to drive application pages and two exercised the set-row JavaScript with constructed HTML and simulated responses. Authentication coverage completes the local OAuth provider flow; it does not complete a live Google sign-in.

The rows below correspond to the [product specification](product-spec.md). The browser column credits observed actions and assertions. Opening a page as test setup gives no coverage of the journey to that page. A dash means no direct browser check was found. The final column identifies remaining browser checks even where lower-level tests already verify the rule.

Maintain one row per current product story ID. Add the row when the story is registered, even if all checks are pending. As implementation PRs land, record the specific tests that verify each outcome and any remaining gaps.

| Story | Current browser evidence | Other evidence and remaining checks |
|---|---|---|
| PROGRESS-01 | `e2e/test_access_and_dashboard.py::test_local_sign_in_sign_out_navigation_and_theme` opens Progress from desktop navigation, verifies the daily heatmap and labelled intensity scale, expands its equivalent table, and follows Progress from the mobile menu. | `tests/test_progress.py::test_overview_includes_rolling_year_daily_activity_and_streaks` verifies 365 local dates, multiple sessions on a day, year boundary weeks, archived plan history and recalculation after deletion. `test_daily_activity_uses_local_midnight_boundaries` verifies dates use the saved time zone. The table and heatmap cells link to date-specific sessions. |
| PROGRESS-02 | `e2e/test_access_and_dashboard.py::test_local_sign_in_sign_out_navigation_and_theme` saves and reloads the time zone in Chromium. | `tests/test_timezone_preferences.py::test_person_can_save_valid_timezone_and_invalid_value_keeps_previous` verifies authenticated save, reload, IANA validation and retention of the previous choice. `test_timezone_preferences_are_private` verifies separate account settings. `test_finished_session_dates_use_personal_timezone` verifies local date conversion before and after the spring DST transition without changing the saved instant. `tests/test_progress.py::test_overview_buckets_finished_at_in_the_persons_local_date` checks frequency grouping. `test_current_streak_survives_an_empty_ongoing_week` checks an empty unfinished week does not end a streak; `test_overview_includes_rolling_year_daily_activity_and_streaks` checks a streak crossing New Year and the average weekly count. A legacy user row upgraded from `20261209_session_exercise_order` was manually verified to receive `Europe/Helsinki`. |
| PROGRESS-03 | Pending | Pending — cross-plan aggregation and drill-down. |
| PROGRESS-04 | Pending | Pending — missing data, bodyweight and estimate limits. |
| PROGRESS-05 | Pending | `test_started_session_keeps_original_workout_prescription` verifies a new session captures ordered Exercise IDs, positions, set and rep targets, and rest; a retry, plan edits, logging, session reorder, finish, and archive preserve the snapshot, and deleting the session deletes it. Finished Session comparison labels, range handling, and unknown legacy targets remain pending. |
| PROGRESS-06 | Pending | Pending — weekly Program totals. |
| PROGRESS-07 | Pending | Pending — records, ties, filters and deletion. |
| PROGRESS-08 | The overview renders frequency bars with an equivalent linked table; interactive range and bucket controls preserve URL state through HTMX. | `tests/test_progress.py` checks custom ranges, empty-period buckets and filter state. Remaining range-boundary, comparison and chart/table journey checks are pending. |
| PROGRESS-09 | The navigation journey opens Progress on desktop and mobile. | `tests/test_progress.py` verifies Progress is signed-in and personal session counts are owner scoped. Dashboard, plan and Finished Session shortcuts remain pending for #87. |
| OPS-01 | — | <code>tests/test_runtime.py</code> checks configuration, missing storage and explicit initialization. <code>scripts/smoke-docker.sh</code> checks non-root Compose startup, database readiness, Google redirect, CSS and a saved user after replacement and restart. See the [isolated daemon restart](#isolated-release-evidence) and [host rehearsal](docker.md). Live Google callback and physical host reboot remain manual. |
| OPS-02 | — | [Cutover rehearsal](../scripts/rehearse-cutover.sh) exercises missing and empty storage, rollback, restored SQLite and PostgreSQL copies, production Host, Google redirect and unchanged Active and Finished Session details and totals over HTTP. [Host validation](deployment.md) covers live sign-in, TLS proxy and systemd manually. |
| OPS-03 | — | [scripts/test-release.sh](../scripts/test-release.sh) checks tag and actor eligibility, failed smoke, isolated registry publication, revision after digest pull and duplicate refusal. Hosted [ruleset and CI rehearsal](releases.md) pending. |
| OPS-04 | — | [Docker rollout rehearsal](../scripts/test-deploy.sh) checks failed pull, changed database, rejection of an empty current schema during migration and readiness, failed backups, recovery before migration, installed image and saved record after upgrade and separate restore on SQLite and PostgreSQL. Real schema changes need a separate rehearsal. |
| OPS-05 | — | [Rollout drills](../scripts/test-deploy.sh) cover failed tag suppression, deliberate retry, migration and readiness rollback to the healthy previous digest, partial SQLite DDL, a persistent hold and separate restore. Recovery on the home host remains manual. |
| OPS-06 | — | [Local registry rehearsal](../scripts/test-updates.sh) checks pause and saved records across offline restart, catch-up, registry loss after download, semantic order, duplicates, changed tags after manual rollback, suppression and retry. [Private GHCR pagination and physical reboot](updates.md) remain manual. |
| OPS-07 | [Recorded result](#isolated-release-evidence). [Tag push rehearsal](updates.md#rehearse-a-tag-push-ops-07) checks the published digest, commit and successful rollout. [Chromium](../scripts/check_release_browser.py) verifies styled dashboard access (ACCESS-01), a single Active Session with 42.5 kg × 7 (SESSION-01), both history links (HISTORY-01) and unchanged 50 kg × 8 and 400 kg total (HISTORY-02) before and after deployment. | Live Google sign-in and hosted publication remain manual. |
| ACCESS-01 | `test_local_sign_in_sign_out_navigation_and_theme` starts at landing, completes the local OAuth callback, and reaches the authenticated dashboard. It also checks the protected-page sign-in prompt after logout. | Existing web flows exercise callback state validation and authenticated dashboard rendering. Live Google provider sign-in remains untested. |
| ACCESS-02 | `test_local_sign_in_sign_out_navigation_and_theme` signs out and verifies the landing sign-in action returns; then it revisits `/programs` and gets the rendered 403 sign-in prompt. | Web flows check cross-user plan and session access at HTTP level. |
| NAV-01 | `test_local_sign_in_sign_out_navigation_and_theme` follows Exercises, Programs and Sessions on desktop, opens the mobile menu and follows Programs, then recovers from a 404 with Go Back and Browse Exercises. | HTTP error tests check rendered navigation. |
| NAV-02 | `test_local_sign_in_sign_out_navigation_and_theme` toggles light/dark on desktop and reloads to confirm the light choice persists. | — |
| HOME-01 | `test_dashboard_shortcuts_and_empty_state` checks the Program, Workout and Exercise counts; recent Program and Workout links; New Program and Browse Exercises shortcuts; active and finished status badges; and the empty dashboard actions after signing in as a user without plans or sessions. | The browser journey opens the recent Program and uses the dashboard Start shortcut to resume the active Workout; active and finished recent Session links open their details. |
| EX-01 | `test_exercise_filters_persist_across_catalog_pages` checks search, muscle, equipment and category individually and together; verifies matching and excluded Exercises across Next and Previous, clears filters and checks the empty state. | Chromium coverage exercises both pagination directions with every filter selected. |
| EX-02 | `test_create_and_inspect_community_exercise` opens the newly created Exercise and checks classification, equipment, description, instructions, primary muscle, anatomy view, community source and video link. | Details are verified with every optional detail populated. |
| EX-03 | `test_create_and_inspect_community_exercise` submits the real form, checks missing name and duplicate errors with preserved input, adds and removes muscle rows with primary, secondary and tertiary roles, then finds the new Exercise as another user. | The browser journey confirms shared catalog visibility after creation. |
| PLAN-01 | `test_person_can_create_and_reopen_a_prescribed_workout` creates a Program from Programs, enters description and duration, and sees its detail page. | Dashboard entry, invalid Program form feedback and active-list reopening remain pending. |
| PLAN-02 | `test_person_can_create_and_reopen_a_prescribed_workout` creates two Workouts with notes, verifies day 1 and day 2, and navigates back to the Program. | Blank-name feedback remains covered by integration tests. |
| PLAN-03 | Browser journeys use the picker to prescribe Exercises; `test_removing_prescribed_exercise_keeps_order_and_session_history` removes the first prescription, checks the remaining Exercise, and reopens its Finished Session to verify the removed Exercise and logged values remain. | — |
| PLAN-04 | Browser journeys verify prescription, notes, progress comparisons and Start availability on Workout detail; the start/resume journey starts the newly prescribed Workout from this page. | — |
| PLAN-05 | `test_archive_conflict_and_independent_restore_preserve_history` starts a Workout, confirms Program archiving is blocked, finishes the Session, archives the Program and verifies the Finished Session remains readable. | Plan archive tests also cover the archive/start race and workout archive conflict. |
| PLAN-06 | Archive browser journeys browse and restore Programs and Workouts; `test_archive_conflict_and_independent_restore_preserve_history` verifies a separately archived Workout stays archived after its Program is restored. | — |
| SESSION-01 | `test_ui_created_workout_starts_resumes_and_blocks_cross_program_start` starts a UI-built Workout, checks numbered sets and advancing timer, logs a set, resumes it with saved values and follows the cross-Program conflict link back to the same Session. | Session start tests cover concurrency and legacy sessions. |
| SESSION-02 | `test_set_suggestions_validation_finish_and_abandon_paths` checks prior weight and rep suggestions, overrides them on an unlogged set, and applies a prior zero suggestion. | Workout history tests check matching by Exercise and set. |
| SESSION-03 | Active Session browser journey covers save, lost response, retry and reload; `test_set_suggestions_validation_finish_and_abandon_paths` verifies zero remains distinct from omitted values and recovers from rejected negative weight. | — |
| SESSION-04 | Edit, retry and stale edit after Finish are exercised through the application. | Session correction tests check original completion time, delayed Log and commit order. These data rules have focused coverage. |
| SESSION-05 | `test_set_suggestions_validation_finish_and_abandon_paths` finishes with one skipped set and checks completed counts and missing weight/reps in the summary. | Web flows finish with incomplete sets and retry tests preserve notes/time. |
| SESSION-06 | `test_set_suggestions_validation_finish_and_abandon_paths` confirms Abandon from a separate Active Session, then starts another Workout successfully. | Session correction tests cover the race with Finish. |
| SESSION-07 | `test_active_session_completions_move_to_bottom_and_preserve_order` verifies prescribed start order, completion moving to the bottom, completion order after unfinished-only dragging, completed-card immovability, completed-set correction, reload/resume, and unchanged Workout prescription order. `test_active_workout_logs_set_and_finishes_session` verifies a completed card moves below an unfinished card while focus is retained appropriately. | `test_active_session_order_keeps_unfinished_first_and_completed_locked` verifies persisted unfinished permutations, the Exercise moves only after its final set, the completed group stays last, and completed, malformed, and Finished Session reorders are rejected. |
| HISTORY-01 | `test_session_history_links_summaries_deletion_and_empty_state` opens an Active Session and a Finished Session from history and follows the empty-history link as a user with no Sessions. | — |
| HISTORY-02 | `test_active_session_completions_move_to_bottom_and_preserve_order` finishes early with incomplete Exercises, verifies Finished Session order is unfinished first then completed in saved completion order, and confirms the detail has no reorder controls. It starts another session, completes every Exercise in a chosen order, and verifies Finished Session order matches it. The history journey checks 400 kg, 8 reps and set details; archive and prescription-removal journeys verify old records remain available. | Workout history tests cover prior comparisons, chronology for legacy sessions, zero/missing values and removed Exercises. |
| HISTORY-03 | `test_session_history_links_summaries_deletion_and_empty_state` confirms Delete, verifies the finished row disappears and requests its former URL for 404. | — |

The planning-to-recording journey starts with a UI-created Program and Workout, then starts and resumes that Workout in Chromium.

Active Session reordering is described by SESSION-07. Unfinished Exercise cards can be moved among themselves at the top. Completing an Exercise moves it to the bottom in completion order and locks its position. The chosen unfinished order and completion order remain when the person reloads the Active Session.

## Evidence

- [Application browser journeys](../e2e/test_application_journeys.py), [access and dashboard journeys](../e2e/test_access_and_dashboard.py), and [isolated Active Session JavaScript checks](../e2e/test_active_session_js.py)
- [Authentication, privacy and cross-feature HTTP flows](../tests/test_web_flows.py) and [error pages](../tests/test_http_errors.py)
- [Exercise creation](../tests/test_exercise_creation.py), [Workout creation](../tests/test_workout_creation.py), [prescription changes](../tests/test_workout_prescription.py) and [plan archives](../tests/test_plan_archives.py)
- [Session starts](../tests/test_session_start.py), [retries](../tests/test_session_retries.py), [corrections](../tests/test_session_corrections.py) and [history](../tests/test_workout_history.py)

## Isolated release evidence

On 2026-12-13, [the local tag-push rehearsal](updates.md#rehearse-a-tag-push-ops-07)
passed at commit `314c1e063dfe94a3062adb14bbbfe4bc9ed31b80`. The branch
push and unrelated tag left v1.0.0 running. The v1.0.1 push passed source
checks (82 tests) and image smoke. At 13:04:10 UTC automatic rollout reported
success for the tested and published digest
`localhost:5070/journey7qpmuwopmn@sha256:f49ecdeb4f4ac5dcee8521d92fcdcce4b87ffa8a8940d8dcdf4195d4c33674cb`.
Chromium passed the OPS-07 checks above before and after the upgrade. The
registry and Git remote were disposable. A rerun creates its own channel.

For OPS-01 the same commit was built for a separate loopback registry on
port 5071. After seeding with `scripts/seed_rehearsal.py`, Chromium passed
on port 8071. The registry was stopped and connection refusal confirmed
before and after restarting the isolated rootless Docker daemon with the
app still running. Without a Compose start, the container returned healthy
on the same image
`sha256:dbe61d660f3840f129f0c368de30e2e3d60f3d1cca428e31ebb2f94d57751203`.
Repeating the browser checks confirmed the saved 42.5 kg × 7 set and 400 kg
Finished Session total. Physical host reboot remains unverified.
