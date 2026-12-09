# Product story coverage audit

On 2026-12-09, running `.venv/bin/python -m pytest -q tests e2e` passed all 78 cases. Six used Chromium. Four drove application pages and two exercised the set-row JavaScript with constructed HTML and simulated responses. Authentication in signed-in browser scenarios uses a fixture. The suite does not complete a live Google sign-in.

The rows below correspond to the [product specification](product-spec.md). The browser column credits observed actions and assertions. Opening a page as test setup gives no coverage of the journey to that page. A dash means no direct browser check was found. The final column identifies remaining browser checks even where lower-level tests already verify the rule.

Maintain one row per current product story ID. Add the row when the story is registered, even if all checks are pending. As implementation PRs land, record the specific tests that verify each outcome and any remaining gaps.

| Story | Current browser evidence | Other evidence and remaining checks |
|---|---|---|
| ACCESS-01 | Landing offers Google sign-in. | Web flows exercise callback, authenticated dashboard and protected-page rejection. Walk from landing through a controlled provider to dashboard and verify the signed-out prompt. |
| ACCESS-02 | — | Web flows check logout and cross-user plan/session access. Click logout and revisit a protected URL. Keep ownership checks at HTTP level. |
| NAV-01 | — | HTTP error tests check rendered navigation. Follow desktop and mobile menu links and recover from an unavailable page. |
| NAV-02 | — | Toggle theme and reload to verify persistence. |
| HOME-01 | — | Web flows check the dashboard greeting. Check counts, empty state, recent Program shortcuts and opening active and finished sessions. |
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
| HISTORY-01 | `test_session_history_links_summaries_deletion_and_empty_state` opens an Active Session and a Finished Session from history and follows the empty-history link as a user with no Sessions. | — |
| HISTORY-02 | Finished detail displays prior comparisons and notes; history journey checks 400 kg, 8 reps and set details. Archive journey reopens history after Program archival; prescription removal journey confirms old logged values remain. | Workout history tests cover chronology, zero/missing values and removed Exercises. |
| HISTORY-03 | `test_session_history_links_summaries_deletion_and_empty_state` confirms Delete, verifies the finished row disappears and requests its former URL for 404. | — |

Start new browser coverage with a journey that creates a shared Exercise, finds it in the catalog, adds it to a Workout and starts that Workout. The existing recording scenario begins with seeded data, so it can pass even if the planning-to-recording journey breaks.

The active-session UI also exposes drag handles on unfinished exercise cards. The recording test checks handle availability and automatic card movement after completion. The specification does not currently describe manual reordering, and the suite does not demonstrate a drag gesture. Confirm the intended ordering behavior before treating it as a product guarantee.

## Evidence

- [Application browser journeys](../e2e/test_application_journeys.py) and [isolated Active Session JavaScript checks](../e2e/test_active_session_js.py)
- [Authentication, privacy and cross-feature HTTP flows](../tests/test_web_flows.py) and [error pages](../tests/test_http_errors.py)
- [Exercise creation](../tests/test_exercise_creation.py), [Workout creation](../tests/test_workout_creation.py), [prescription changes](../tests/test_workout_prescription.py) and [plan archives](../tests/test_plan_archives.py)
- [Session starts](../tests/test_session_start.py), [retries](../tests/test_session_retries.py), [corrections](../tests/test_session_corrections.py) and [history](../tests/test_workout_history.py)
