# Product story coverage audit

On 2026-12-09, running `make test-e2e` and `make test` passed all 90 cases. Fifteen used Chromium to drive application pages and two exercised the set-row JavaScript with constructed HTML and simulated responses. Authentication coverage completes the local OAuth provider flow; it does not complete a live Google sign-in.

The files in [coverage](coverage/) correspond to the [product specification](product-spec.md). The browser column credits observed actions and assertions. Opening a page as test setup gives no coverage of the journey to that page. A dash means no direct browser check was found. The final column identifies remaining browser checks even where lower-level tests already verify the rule.

Maintain one file per current product story ID. Add the file when the story is registered, even if all checks are pending. As implementation PRs land, record the specific tests that verify each outcome and any remaining gaps.

## User story validation — cardio (#99)

- **EX-01–02, OPS-04:** Mobile and desktop catalog journeys cover discovery by type and activity, including saved URLs with incompatible filters. `tests/test_exercise_types.py` checks legacy data preservation on SQLite and PostgreSQL enum DDL order. A disposable PostgreSQL 17.9 database applied the full cardio upgrade to legacy strength and cardio rows, then downgraded and upgraded again. Exercise identities, classifications, muscle roles, prescription links, finished history and logged sets survived without inferred cardio results. Offline SQL covers upgrade to head and the Exercise types downgrade; the cardio-target downgrade requires a live connection for its data check.
- **EX-03, PLAN-03–05:** Community and Workout journeys verify creation, rediscovery, mixed prescriptions, repeated targets, and archived history. The mixed-session journey reopens Workout detail to see each occurrence’s last result; `test_previous_cardio_result_is_per_occurrence_and_skips_empty_attempts` also checks preceding results and skipped attempts.
- **SESSION-01, SESSION-04–05, SESSION-07–09, HISTORY-02:** The mixed-session journey covers a reload while timing, timer switching, correction, both Finish choices, read-only totals, keyboard focus on timer/control changes, and completion responses arriving in reverse order while focus moves to another card. The focused session tests cover preservation, retries, timer races, account scope, skipped work and missing versus zero actuals.
- **PROGRESS-01, PROGRESS-03–08, PROGRESS-10–11:** The cardio Progress journeys cover qualifying days and streaks, Workout and Program metric switches and drill-downs, separate Exercise histories, the default swimming pace and explicit Duration milestone chart. Focused integration checks cover cycling speed defaults, duration fallback, unrounded distance validation, lifetime records, period comparisons and record recalculation after deletion.
- **Visual checks:** Reviewed Workout comparison cards and swimming pace charts in light and dark Chromium at 390 and 1280 pixels. The Exercise chart journey verifies that the line joins the two recorded session markers.
- **Remaining cardio checks:** A single browser journey from creating an Other Exercise through logging its custom measurements; cardio period deltas and record deletion through the browser; broader light/dark review (including Active Session) and long-range chart readability; real-device and wider keyboard-only chart coverage.

## User story validation — initial Program Runs (#112)

## User story validation — author publication statistics (#120)

- **ACCESS-02, NAV-01:** `test_published_counts_follow_save_stop_restore_lifecycle_and_listing_scope` verifies 2 saves/1 follower, then 1/1 after unsave, 1/0 after stop/archive, and 1/1 after repeated restore; it also checks idempotent save/unsave/archive/restore, zero counts and isolation on a second listing, other-author denial, and absence of account identities from the response. `test_update_withdraw_and_republish_community_listing_on_phone_and_desktop` checks the Published count at zero saves/followers at 390px and 1280px. `test_published_statistics_count_distinct_saves_and_current_copies` additionally checks two distinct saves, one unstarted copy and identity-free markup.

- **PLAN-01, PLAN-05–06:** Existing personal Programs remain owner-scoped and archive/restore behavior is unchanged; existing `tests/test_plan_archives.py` covers archive conflicts and independent restoration. No discovery, follow, or cross-account copy UI is included in this slice.
- **SESSION-01, HISTORY-01:** `tests/test_session_start.py::test_new_session_belongs_to_a_provisional_program_run` verifies Run membership and the provisional start; `test_abandoning_first_attempt_resets_provisional_start` verifies first-attempt abandonment; `test_finish_retry_and_last_session_deletion_retain_established_run_date` verifies finish retry and retention after deleting the last Finished Session; `test_later_abandonment_preserves_established_start_date` verifies a later abandoned attempt cannot shift the date. `test_existing_active_sessions_can_each_be_resolved` covers individually accessible legacy Active Sessions. `tests/test_exercise_types.py::test_migration_preserves_existing_programs_and_sessions_on_repeated_upgrade` migrates the same populated fixture twice, preserving a legacy Active Session's identity, owner, Workout, start, notes, Run membership, strength Set and Cardio result, alongside readable Finished Sessions; it compares exact program owners/archive flags, prescriptions and all session results, and checks one Run per Program with history and no duplicate Runs or orphaned sessions. Unknown historical pause/completion dates remain not inferable from this fixture; browser upgrade coverage is not included.

## Story coverage

Browse [evidence by story](coverage/) or run `make coverage` to generate
`docs/story-coverage.generated.md` locally. Edit the individual files.
Use `make check-coverage` to check IDs and both evidence sections. Under
Current browser evidence, cite Chromium tests from `e2e/` by name, by
module or by pytest path. For example, `test_review_all_logged`,
`test_focused_training.test_review_all_logged` and
`e2e/test_focused_training.py::test_review_all_logged` identify the same test.
Use the full path for ambiguous names. Include `.py` when citing a file
by its short name. Describe manual checks in prose, link to separate
rehearsals or use a dash when there is no evidence.

The checker reads Python definitions without running tests. If a browser
citation no longer resolves, it reports the story ID and the reference.
Keep unit and HTTP tests from `tests/` and historical notes about retired
checks under Other evidence and remaining checks. Reviewers still need
to verify manual observations and the assertions behind each claim.


The planning-to-recording journey starts with a UI-created Program and Workout, then starts and resumes that Workout in Chromium.

Active Session reordering is described by SESSION-07. Unfinished Exercise cards can be moved among themselves at the top. Completing an Exercise moves it to the bottom in completion order and locks its position. The chosen unfinished order and completion order remain when the person reloads the Active Session.

## Evidence

- [Application browser journeys](../e2e/test_application_journeys.py), [access and dashboard journeys](../e2e/test_access_and_dashboard.py), and [training options, review and keyboard checks](../e2e/test_active_session_js.py)
- [Authentication, privacy and cross-feature HTTP flows](../tests/test_web_flows.py) and [error pages](../tests/test_http_errors.py)
- [Exercise creation](../tests/test_exercise_creation.py), [Workout creation](../tests/test_workout_creation.py), [prescription changes](../tests/test_workout_prescription.py) and [plan archives](../tests/test_plan_archives.py)
- [Session starts](../tests/test_session_start.py), [retries](../tests/test_session_retries.py), [corrections](../tests/test_session_corrections.py) and [history](../tests/test_workout_history.py)

## Isolated release evidence

On 2026-12-13, the original shell rehearsal for a tag push passed at commit `314c1e063dfe94a3062adb14bbbfe4bc9ed31b80`. The branch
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

## User story validation — inappropriate Community Program reports (#130)

- **ACCESS-02, NAV-01:** `tests/test_community_reports.py::test_community_report_submission_retry_and_stale` checks blank rejection, successful submission, duplicate retry, frozen metadata, and stale revision rejection; `test_withdrawn_report_submission_returns_discover_link` checks the withdrawn path; `test_signed_out_report_submission_is_rejected_without_creating_report` verifies anonymous rejection and no report row; `test_reports_have_no_author_or_ordinary_account_read_routes` checks author and ordinary-account guessed-path access; `test_operator_cli_reads_frozen_report_from_disposable_database` invokes the documented CLI against a disposable SQLite database and verifies the returned frozen revision context. `e2e/test_community_reports.py::test_report_submission_confirmation_on_phone_and_desktop` covers the reporting journey at phone and desktop widths. The documented restricted server-shell CLI is the sole review surface; authorization rests on shell/database access.

## User story validation — Community Program report browser journey (#130)

- **ACCESS-02, NAV-01:** `e2e/test_community_reports.py::test_report_submission_confirmation_on_phone_and_desktop` seeds a published Community Program and a follower copy, then at 390px and 1280px opens the exact preview, submits a reason, sees the confirmation, reloads the still-published listing, and opens the retained personal copy. This verifies reporting neither withdraws the listing nor removes follower copies. No live operator review UI exists by design; see `docs/agents/community-report-review.md` for the server-shell CLI boundary.
