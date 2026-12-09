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
| EX-01 | — | Web flows check autocomplete results. Exercise catalog text search, each filter, combined filters, clear, pagination and no matches. Pagination links currently carry only search and muscle filters. |
| EX-02 | — | Open a catalog result and check classification, equipment, instructions, muscle roles, anatomy and video link for a populated Exercise. |
| EX-03 | — | Exercise creation and web flows cover invalid names, duplicates, preserved input and shared visibility. Submit the real form with optional fields and add/remove muscle rows. |
| PLAN-01 | Archive scenario creates a named Program and later finds it in the active list. | Web flows check duration and persistence. Cover entry from dashboard and Programs, optional description and validation in the form. |
| PLAN-02 | Archive scenario creates and opens a Workout through its Program. | Workout creation tests check ordering and rejected names. Cover optional notes and visible day order for two Workouts. |
| PLAN-03 | — | Prescription tests check append/remove order and ownership. Web flows check validation and history preservation. Drive the exercise picker, enter targets, remove an entry and reopen detail. |
| PLAN-04 | Chromium navigates from a Program with two Workouts to the selected Workout and checks its name, prescribed Exercise, prior progress comparisons and Start action. | Workout history tests check prescription and progress calculations. Notes are not present in the seeded scenario. |
| PLAN-05 | Chromium archives a sibling Workout, opens it from Archived Workouts, and verifies its archived state and missing Start action. | Plan archive tests cover active-session conflicts and preserved history. Program archival availability remains covered by the existing archive journey. |
| PLAN-06 | Archived lists and both restore controls work. | Plan archive tests verify a separately archived Workout stays archived across Program restoration. Check that outcome on the planning page. |
| SESSION-01 | — | Session start tests check resume, cross-Program conflicts, concurrent starts and legacy sessions. Start through the UI, check the timer advances and use the conflict page to resume saved progress. |
| SESSION-02 | Seeded session shows per-set suggestions, including zero. Saving applies suggestions and editing accepts overrides. | Workout history tests check matching by exercise and set. Also exercise direct entry of a different value on an unlogged set. |
| SESSION-03 | Application page covers save, lost response, retry, notes and values after reload. Constructed-row case checks duplicate click. | HTTP tests reject invalid values. Check negative-input feedback and recovery in the browser. |
| SESSION-04 | Edit, retry and stale edit after Finish are exercised through the application. | Session correction tests check original completion time, delayed Log and commit order. These data rules have focused coverage. |
| SESSION-05 | Mobile finish submits notes and opens finished detail. | Web flows finish with incomplete sets and retry tests preserve notes/time. Check completed and skipped sets together on the resulting detail page. |
| SESSION-06 | — | Session start and correction tests exercise abandonment and the race with Finish. Confirm abandonment in the UI, check history, then start another Workout. |
| HISTORY-01 | Deletion lands on Sessions. | History tests check chronology. Open active and finished rows from the list and follow the empty-history link. |
| HISTORY-02 | Finished detail displays previous weight/rep comparisons and saved session notes. | Workout history tests check totals, chronology, zero/missing values and removed exercises. Check the rendered summary and preserved detail after archiving. |
| HISTORY-03 | Confirming Delete returns to Sessions. | Web flows verify the old address returns 404. Assert the deleted row disappears and visit its former URL in the browser. |

Start new browser coverage with a journey that creates a shared Exercise, finds it in the catalog, adds it to a Workout and starts that Workout. The existing recording scenario begins with seeded data, so it can pass even if the planning-to-recording journey breaks.

The active-session UI also exposes drag handles on unfinished exercise cards. The recording test checks handle availability and automatic card movement after completion. The specification does not currently describe manual reordering, and the suite does not demonstrate a drag gesture. Confirm the intended ordering behavior before treating it as a product guarantee.

## Evidence

- [Chromium scenarios](../e2e/test_session_page.py)
- [Authentication, privacy and cross-feature HTTP flows](../tests/test_web_flows.py) and [error pages](../tests/test_http_errors.py)
- [Exercise creation](../tests/test_exercise_creation.py), [Workout creation](../tests/test_workout_creation.py), [prescription changes](../tests/test_workout_prescription.py) and [plan archives](../tests/test_plan_archives.py)
- [Session starts](../tests/test_session_start.py), [retries](../tests/test_session_retries.py), [corrections](../tests/test_session_corrections.py) and [history](../tests/test_workout_history.py)
