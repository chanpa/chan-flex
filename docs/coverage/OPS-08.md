# OPS-08

## Current browser evidence

### Integrated verification (#447)

The [integrated report](../ui-verification.md) maps the source changes,
journeys and controls. `test_gallery_empty_drafts` compares the index,
gallery and real editors after a shared title edit. `test_missed_draft_caller`
catches a frozen Workout copy with identical styling. `test_masked_field_diagnostic`
catches the old local override. `test_input_dialog_dismissal` changes the
backdrop default for Recovery and both local examples, then restores it.

`test_progress_propagation`, `test_metric_propagation`,
`test_effort_timer_propagation` and `test_publication_propagation` compare
one edit at a time. The editor, discovery, training, history and schedule
checks also separate template files from callers, stylesheets and scripts.

### Review and Finish (#446)

`test_training_review_propagation` checks [shared review controls](../ui-guide.md#review-and-end-an-attempt) in both themes at 390 and 1280 px. Edited
totals, logged entries, notes, counts and actions revert on restoration. Order
retains its original screenshot.

### Hold and Cardio timers (#445)

`test_effort_timer_propagation` compares [shared timer
changes](../ui-guide.md#effort-timers) in light and dark at 390 and 1280 px.
Both sides, Cardio, compact errors, cloned fields and live and restored
measurements change and revert while Order stays identical.
`test_saved_result_propagation` applies the same value suffix to editable
and read-only results, all three finished efforts and their two-minute
targets. The Workout heading stays unchanged and restoration clears the suffix.
`test_confirm_resistance_after_three_holds` checks the same temporary spacing
on resistance and skipped efforts. The unchanged Notes disclosure keeps its
original spacing.

### Session Set controls (#444)

`test_set_control_propagation` passed at 390 and 1280 px in light and
dark themes. The [temporary edits](../ui-guide.md#session-set-controls)
reached live fields, cloned corrections, rating choices, the saved message
and review buttons. Restoring the sources cleared every marker and
the Order screenshot stayed identical throughout.
`test_ui_screenshots_training` and `test_ui_screenshots_finish` passed with
baseline updates disabled.

### Active Session entry and navigation (#443)

`test_active_navigation_propagation` compares the [shared training
changes](../ui-guide.md#active-session-entry-and-navigation) at 390 and
1280 px in both themes. Restoring templates, JavaScript and CSS removes
the markers and outlines. The title and Finish control stay unchanged.
The index and disposable ownership checks cover the queue, start request
and fixed frame around the remaining logging, timer and review work.

### Progress charts and attempts (#442)

`test_metric_propagation` checks all four tabs in Chromium at 390 and 1280 px in
both themes. The [consumer inventory](../ui-guide.md#progress-charts-and-attempts)
maps the isolated metric label edit and additional result changes to each initial
response and two HTMX replacements. Restoration checks the same labels,
selections, destinations and unrelated headings.

The same edit in `test_conditional_metric_propagation` reaches Cardio, timed
hold and bodyweight Exercise summaries, optional Overview Cardio totals and
read-only Overview totals. The test compares the response and rendered labels
on direct load and two HTMX swaps in each phase. A rehearsal that omitted the
edit for read-only cards failed with zero of four expected markers.

### Progress filters and calendar (#441)

`test_progress_propagation` checks all four production views at 390 and
1280 px in both themes. A disposable edit changes Apply range on each
full response and two successive HTMX responses. Each inserted dialog
opens. The same selection’s heading screenshot stays identical before,
during and after the edit. The [consumer inventory](../ui-guide.md#progress-filters-and-calendar)
also covers switches, scope, pickers, focused periods and empty results.
`test_gallery_examples_load` renders all six new synthetic states.

### Session history and reports (#440)

`test_session_row_propagation` edits the shared attempt title and adds an
inset shadow in a disposable build. It checks Sessions, Dashboard’s two
lists, both focused periods, both selected point details and all three
Progress history sheets after repeated replacements. The source responses,
unrelated links and restored rendering are checked in both themes at 390
and 1280 px. `test_collection_heading_propagation` fixes only the Sessions
list’s local date to the seeded day so midnight cannot shift its background
between heading comparisons.

### Schedules and visits (#439)

At 390 and 1280 px in light and dark themes, `test_schedule_propagation`
compares the baseline, a disposable loader, script and stylesheet, and
the restored sources. The [consumer inventory](../ui-guide.md#schedules-and-visits)
covers private and public controls, generated visit choices, order and
handoff. The completed Dashboard day and Recent Sessions share photo
width and row gap changes. Only the day shows the finish-time marker.
The original day override failed the 40 px probe by keeping the photo
at 46 px. Main navigation keeps its text, font, color, outline and width.
`test_program_propagation` compares the other confirmation callers.
`test_ui_screenshots_training` runs with updates disabled.

### Dashboard and Current (#438)

`test_training_propagation` compares original, changed and restored templates
and CSS at 390 and 1280 px in both themes. Fourteen text markers and three
distinct outlines reach the [training
consumers](../ui-guide.md#dashboard-and-current), including expanded options
and availability dialogs. Changing the shared title to 29 px and compact
Pause and Resume to 48 px reaches both lists. Main navigation, unrelated
starts and the Program detail Pause button stay unchanged.
`test_ui_screenshots_training` checks the restored Dashboard without updating
baselines.

### Workout details and next targets (#437)

`test_workout_propagation` compares a baseline, temporary Jinja and Tailwind
changes and the restored sources at 390 and 1280 px in both themes. It checks
the fetched response, rendered confirmation and dynamic search results against
unchanged Main navigation. Direct and fetched next targets follow shared
vertical padding from 10 to 22 px and back. Edit Workout and Suggested
schedule take the temporary magenta field background and return to the theme
color. `test_exercise_search_keyboard` checks that Save to
Library announces saving and blocks duplicate submission. See [the consumer
list](../ui-guide.md#workout-details-and-next-targets).

### Program details and Runs (#436)

`test_program_propagation` compares baseline, changed and restored
templates and Tailwind rules in both themes at 390 and 1280 px. It checks
Run status and actions, preference triggers and forms, setup inventories,
placement fetches, shared plan links, flags and covers against the unchanged
skip link. In standalone and nested Workout drafts, Add alternative grows from
15 to 23 px and still opens the picker. Add exercises keeps its original font.
See [the consumer list](../ui-guide.md#personal-programs-and-runs).
`test_shared_input_dialog_change` covers Recovery and unrelated dialogs.

### Program editor (#435)

`test_draft_feedback` applies two independent template edits in Chromium at
390 and 1280 px in both themes. A visible diamond reaches the submit control
in all twelve editor paths. A separate underline reaches rendered errors,
including the rest-day rejection and interrupted embedded Exercise save
that previously bypassed feedback. The original, edited and restored
comparisons check name field labels, color, radius and decoration, saving
announcements, POSTs and cancellation. The [editor guide](../ui-guide.md#edit-a-program)
lists the paths and the separate screenshot comparison.

### Workout editor (#434)

`test_workout_editor_propagates_shared_designs` checks the [production
paths](../ui-guide.md#edit-a-workout) at 390 and 1280 px in both themes.
Temporary markup, symbols, outlines and generated labels reach saved,
new and reordered rows while the primary submit stays unchanged. Restoring
the source restores the original result. In a separate rehearsal an unchanged
copy imported only by New and Edit Program failed the Edit Program hero
marker at 390 px in light mode, even with the same CSS.
`test_ui_screenshots_training` retains the four editor baselines.
`test_workout_save_retry` checks narrow sticky actions during recovery.

### Private Exercise editor (#433)

`test_exercise_editor_propagates_shared_designs` checks [the editor
inventory](../ui-guide.md#create-a-private-exercise) at 390 and 1280 px in both
themes. Changes reach all four creation paths, including dynamically revealed
fields, both anatomy diagrams and alerts after rejection. Restoring the original
implementation restores their appearance. Save controls and ordinary equipment
checkboxes retain their treatment throughout.

### Editor field spacing (#454)

`test_shared_field_spacing` measured the [field inventory](../ui-guide.md#change-field-spacing) in Chromium at 390 and 1280 px
in light and dark themes. Before the fix a 12 px change reached Time zone
alone among the original seven controls. The rebuilt probe now adds 12 px to
default, draft and target padding, and 4 px to fitted selects. Save time zone
stays unchanged. All measurements match on restore.
`test_masked_field_diagnostic` identifies Program name and padding-top.

### Draft pickers (#432)

At 390 and 1280 px in both themes, `test_picker_propagation` checks the
[production picker inventory](../ui-guide.md#choose-draft-items) before,
during and after the disposable changes. The same title marker reaches
Add existing, all three Exercise interactions and both template types,
including nested Workouts, refreshed pages and retry. The template opener,
Cancel controls and original title typography remain unchanged. Importing
a copy of the original result in the draft picker failed the marker check on the first
Library Workout. `test_latest_picker_query` releases an older response
after the new results appear.

### Publication review (#431)

At 390 and 1280 px in both themes, `test_publication_propagation` compares
the original, edited and restored designs. The [consumer inventory](../ui-guide.md#publication-review) traces each
shared design through author and reader views. Distinct markers reached
the expected rendered controls, receipts, comparison lists and template
responses. Six CSS edits produced their own outline widths. Main navigation
and original text stayed unchanged and restoring the loader and styles
reproduced the baseline. A disposable unchanged public-author import in
Exercise management failed the first changed comparison at 390 px in light.
`test_collection_card_propagation` and `test_preview_propagation` confirmed
the shared credit outline on Grid and previews while List retained inline
text. `test_ui_screenshots_training` passed with updates disabled.
A single edit to nonempty feedback messages reached the four Program
validation alerts, all three confidential receipts and both restart
warnings. Before reuse, the changed preview lacked all four markers.
The pending submission check sends the first request to a hidden frame
and intercepts it before storage, checks repeat submission is prevented,
then resets the page state and submits normally.

### Previews and bookmarks (#430)

`test_bookmark_propagation` replaces the bookmark icon with a star in
one isolated template. Across all three collections, Discover cards,
Saved removals and both fetched and direct previews from each source
show the star at 390 and 1280 px in both themes. Back and result labels
stay unchanged. Restoring the loader returns the original icons. A
disposable copy of the unchanged button in the card renderer failed
the star check on Beginner 5×5.

`test_preview_propagation` changes the shared heading in an isolated loader.
The [consumer inventory](../ui-guide.md#preview-navigation) covers Discover,
Saved and Published, the corresponding direct links, a private Exercise,
a Program template and its nested Exercise. All show the star in light and
dark at 390 and 1280 px while result names and links stay unchanged. The
restored loader reproduces the baseline. `test_ui_screenshots_training`
checks the expanded Program with baseline updates disabled.

### Collection results (#429)

The [tile inventory](../ui-guide.md#collection-results) traces twelve
Library views, three Discover views and the Programs alias.
`test_collection_card_propagation` prefixes the shared h2 with ★ in a
temporary template loader. Every title changed in Grid and List at 390
and 1280 px in light and dark themes. Both filtered Exercise requests
retried after a 503 and inserted results 13 and 14 with the changed titles.
Section headings, group headings and the separate unavailable Program
row stayed unchanged. Restoring the loader restored the baseline.
No synthetic gallery callers were counted. A disposable unchanged copy
for Saved Workouts failed the 390 px light Grid comparison as expected.

### Collection headings (#455)

The [collection-heading index](../ui.md#collection-heading) traces ten calls.
`test_collection_heading_propagation` changes the first breadcrumb label once
in an isolated template loader. In Chromium, 21 collection views, four alternate
routes and 13 detail paths changed at 390 and 1280 px in both themes. Six
fetched previews kept the changed breadcrumb without a repeated title.
Dashboard and card title images stayed identical. Restoring the loader
restored every heading image and bounding box. Six gallery examples are
separate. In a disposable rehearsal, pointing only sessions/list at the
unchanged template copy failed on /sessions at 390 px in light mode with
identical CSS.

`test_collection_heading_actions` compares the Progress link’s computed styles
with and without the Sessions parent class and checks New and Create alignment
at both widths in each theme. In a disposable Chromium
comparison against c488eaf, all 24 images matched across the four combinations
for Sessions, Current and Discover headings, a report link, an empty Saved
collection and published Exercise actions.

### Site shell and account controls (#428)

`test_main_navigation_propagation` follows the single production call
from base.html through site-header to navigation in components/ui.html.
In a disposable Jinja overlay only the visible page label changes from
capitalized to lowercase. At 390 and 1280 px, dark and light, all five
sections, Settings, a signed-in missing page and desktop editors showed
the changed labels. Settings navigation screenshots changed. The account
trigger and theme control screenshots stayed identical. Restoring the
loader recovered the original screenshots, destinations and exclusions.
The two gallery states (Library and Progress) are separate examples,
outside this production count. `test_landing_and_shell_layout` exercises
both sides of the dock breakpoint with long names and delayed fonts.

### One-line input dialog (#427)

`test_shared_input_dialog_change` exercises the one production caller
from Program settings → Recovery. It replaces only the input-dialog
border radius in a disposable Tailwind build. At 390 and 1280 px in
both themes the measured radius went from 20px to 32px and back.
Validation, Escape and focus return worked in all three stages. Saving
two days in the changed build survived restoration. Progression,
Archive Workout and Choose exercise retained identical screenshots.
`test_input_dialog_examples` separately exercises two local gallery
callers, Name a group (text) and Set a limit (number). Both showed
the same measurements, rejected invalid input and reset on dismissal.

### Shared draft editors (#426)

In `test_shared_empty_draft_change` a disposable Tailwind build changes
the prompt title from 18 to 26 px. Both editors show 18, 26 and 18 px
before, during and after the change at 390 and 1280 px in both themes.
The Library Workouts no-match screenshot stays identical. The initial
probe exposed a Program override that kept its title at 18 px. The
restored build passes `test_ui_screenshots_training` without updates.
In `test_shared_draft_focus` a disposable six-pixel outline reaches both
names and both multiline controls with keyboard focus. Before removing
the Program override its name kept a two-pixel outline.

### Shared form controls (#425)

`test_gallery_form_actions` exercises
non-submitting buttons, explicit submit, links, cancellation, keyboard
checkbox selection, retry and success. `test_shared_field_change`
checks the rebuilt shared rule and its restoration in two live forms.
Indirect uses and semantic duplicates still require review.

### Shared foundations (#424)

`test_shared_frame_change` rebuilds a copy of the production CSS after
changing only the frame width from 92% to 84%. The site header and Discover
heading both narrow and remain centered at 390 and 1280 px in both themes.
The action fill and heading color stay unchanged. Reloading the original
stylesheet restores both widths.

### Component gallery (#423)

`test_gallery_search_and_focus` finds the primary action by purpose,
reloads its link and checks the production source link.
`test_gallery_examples_load` visits registered states and checks browser
errors and missing resources. `test_gallery_busy_action` verifies Saving
is disabled. `test_gallery_picker` goes from loading and empty results to
retry, selection and success. `test_gallery_recovery_cannot_save` corrects
invalid rest days and checks that Save sends no write and the server has
no account endpoint. `test_gallery_tracks_new_example_and_production_edit`
registers a layout example named `preview` in a disposable copy, opens
`primary-action` and switches to Disabled. It observes Grid become Mosaic
after changing only the production macro.

`test_community_revision_withdraw_and_republish_on_phone_and_desktop` requires the follower to open Edit Program, fill Program Name and save at 390px and 1280px. Only the private Workout note is seeded on the restored copy.

### Official Program discovery (#400)

Four local pairs ran the four `test_official_program_discovery_from_programs` cases and both `test_tendon_discovery` cases with four workers and Chromium diagnostics. Both versions checked all 44 cards. Only the unfiltered dialog selection changed. All 48 cases passed.

| Opens | JUnit suite seconds in run order | Median | Median summed case seconds including setup and teardown |
| --- | --- | --- | --- |
| 44 | 13.11, 13.21, 13.35, 13.12 | 13.16 | 45.26 |
| 24 | 12.06, 12.07, 12.10, 11.93 | 12.07 | 40.26 |

The 44-open version ran first in pairs one and three. The [24-open selection](PLAN-08.md) saved time in every pair. In separate checks at 390 px with the existing account, redirecting the unclicked Walk and Build link to Full Body A/B failed the destination assertion. Removing Chan Flex from the opened Mentzer-Inspired Low Volume dialog failed the author assertion.

### Chromium timing comparison

For #395, the slowest local group finished 17.2% sooner in the first
pair (Workouts → Training) and 21.7% sooner in the second (Remaining →
Navigation). Summed worker time rose slightly in both pairs. Each of
the four runs passed all 314 collected Chromium cases with zero missing,
repeated or unexpected IDs.

Times are in seconds, in run order. Group times come from JUnit suite
durations. Worker time sums each case’s setup, call and teardown.
Elapsed time covers all eight groups run sequentially, including Make
and pytest startup, after dependency setup and collection.

| Group | Cases, old → new | Old 1 | New 1 | New 2 | Old 2 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Journeys | 23 → 36 | 15.51 | 21.18 | 20.82 | 15.66 |
| Catalog | 46 | 20.84 | 21.31 | 21.00 | 21.30 |
| Navigation | 18 → 29 | 14.86 | 22.16 | 21.92 | 14.85 |
| Alternatives | 24 | 18.63 | 18.31 | 18.33 | 19.02 |
| Training | 9 → 30 | 21.90 | 23.96 | 19.93 | 21.79 |
| Workouts | 59 → 46 | 28.95 | 21.67 | 21.07 | 27.84 |
| Progress | 48 | 21.89 | 22.29 | 21.91 | 21.50 |
| Remaining | 87 → 55 | 28.24 | 18.16 | 17.94 | 28.00 |
| Slowest group | — | 28.95 | 23.96 | 21.92 | 28.00 |
| Sum of groups | 314 | 170.81 | 169.05 | 162.92 | 169.97 |
| Sum of worker time | — | 589.38 | 594.77 | 591.41 | 590.39 |
| Elapsed time | — | 175.96 | 174.15 | 168.04 | 175.06 |

Remaining picked up 55 cases from nine files in the new schedule.
Adding a temporary file with two parameter variants increased the full
collection to 316 and Remaining to 57. Neither variant appeared in the
other seven groups. Removing the file restored the original collection.
All four runs compared 40 screenshots with updates disabled.

The CI matrix keeps all eight job names and requests fonts for Remaining
and Progress. In Progress,
`test_only_failed_teardown_keeps_screenshot_diagnostics` and
`test_desktop_chart_mismatch_retains_metric_history` retained screenshots,
traces and chart reports only for the two deliberate failures.
The upload patterns matched the serial and parallel artifact paths and
excluded these nested rehearsals.

To repeat the comparison, run `make browser-deps` once. On the same
checkout, use the [eight Make targets](../testing.md#code-and-mixed-changes)
one at a time with `PYTEST_WORKERS=4`, `CHANFLEX_BROWSER_DIAGNOSTICS=1`
and `UPDATE_UI_SCREENSHOTS=0`. Use a separate `--junitxml` path in
`PYTEST_ADDOPTS` for each group. For the old schedule, pass
`-f Makefile -f old-groups.mk` to Make, with just the assignments
from `browser-journeys` through `browser-remaining` from `6b7b590`
in the second file. Reverse the order of the schedules for the second
pair. Compare each set of eight JUnit files with
`uv run --locked pytest --collect-only -q e2e`, counting each module
path and test name including parameter IDs.

On the two preceding successful main runs with the same browser tests,
Workouts had the longest `Run Chromium tests` step and whole browser job.
[9cb45a8](https://github.com/chanpa/chan-flex/actions/runs/51454793300)
took 151 s and 169 s respectively (673 s and 814 s summed across groups).
[6b7b590](https://github.com/chanpa/chan-flex/actions/runs/51461388892)
took 110 s and 123 s (584 s and 719 s summed). Once CI finishes,
the pull request for #395 will record the hosted comparison.

### Earlier browser checks

For #404, `test_exercise_progress_search_filters_metrics_and_drills_into_history`
checks filtered history and chart points in place of both network waits.
In disposable runs, both delayed responses passed. With the requested
selection and URL, stale Program history failed with four entries instead
of three and stale Workout history failed with three instead of two.
One Most reps URL check remains alongside the chart and title checks.

For #403, we removed the one-time browser prompt handler from
`test_discover_and_train_with_setup` and the page-wide handler from
`test_tendon_health`. In disposable Chromium runs both handlers accepted
an unexpected prompt before Finish. After removal Chromium dismissed it.
Hiding the Finish dialog stopped the equipment, strength and Knee journeys
at the Finish workout button.

The old checks looked for the disappearance of the Finish Workout button
after switching and of `#finish-form` after strength and again after Knee.
When we hid each report status, all three old checks passed and all three
new checks failed. `test_follow_restore_and_start_a_catalog_program_on_mobile_and_desktop`
still checks that the active form disappears at 390 and 1280 px.
All eight equipment cases, both Tendon Health cases and six Exercise
switching and timer cases passed without faults.

For #402, `test_all_library_views_keep_search_and_fit` checks each of four
populated Exercise views once. It replaces 32 absence checks across the four
account and width cases of `test_official_program_discovery_from_programs`
with eight. At that revision those cases used the visible Main links and opened all eleven
Official Program previews. In separate disposable Chromium runs, adding a
Discover filter form to Archived and “Private to you” to Published each
failed the focused check with the affected view’s name.

Two local comparisons against `b054586` ran those five cases and
`test_follow_restore_and_start_a_catalog_program_on_mobile_and_desktop`
serially with diagnostics enabled, reversing the order in the second pair.
Including setup and teardown, the populated search case cost 0.31 and
0.35 seconds more. The four account and width cases together took 0.53 and
0.01 seconds less. JUnit elapsed time for all six went from 36.31 to
36.22 seconds and from 35.99 to 36.40 seconds. Neither pair establishes
an overall speedup.

For #393, `test_discover_source_bookmark_and_position` records the scroll
position when the result link receives the click, independently of
Discover’s saved position. A 20 px movement before the click failed the
old check in all four cases. The new check passed each one.

A temporary 20 px restoration error failed all four cases. At 390 px,
the check reported click → return positions of 2870 → 2850 px for Programs
and 3224 → 3204 px for Workouts. At 1280 px it reported 913 → 893 px and
1009 → 989 px respectively. After removing the error all four positions
matched. With eight workers, all 36 repetitions per catalog and width
passed without sleeps or retries (144 total).

For #418, `test_server_stops_at_module_boundary` connects to the browser
server and checks that the same address refuses connections at module exit.
On `68be7b5` it still accepted connections. A disposable second module on
the same worker froze time with Freezegun and `real_asyncio=True`, delaying
`asyncio.new_event_loop` by 250 ms during setup. The server missed its
five-second shutdown deadline. With module-scoped servers the same two
tests passed, including teardown. All 12 Hold progress and equipment setup
cases passed together on one worker across fresh and upgraded installations.

For #392, running `test_adjust_strength_and_rest` before
`test_review_unfinished_exercises_before_finishing` on `802cf31` left one
unfinished Exercise. With isolated data the review showed two. Both cases
passed alone and in either order. The 24 Active Session, focused training
and Workout start cases passed together on one worker.

In disposable Chromium rehearsals a failed teardown left a saved set and
a 1.25 kg increment. In one run a second Log committed during server
shutdown. In both runs the next case had no old contexts, an available
first set and the default 2.5 kg increment. Only the failed case retained
its trace, screenshot and console error. Interrupting one screenshot write
still closed both contexts and kept the other context’s screenshot and trace.

The fresh and upgraded templates retained distinct account IDs and unchanged
file hashes. Advancing Helsinki time from 23:59:55 to 00:00:05 between cases
reproduced a stale date on `802cf31`. With per-case dates,
`test_overview_selection_survives_session_visit` saw today’s completed
Session and reopened it. The fixed March visuals passed with updates disabled.

With eight local workers and diagnostics on, the baseline and final runs
each passed all 314 Chromium cases once. Elapsed time rose from 108.40 to
112.47 seconds. Worker time summed across setup, test and teardown rose
from 845.79 to 874.92 seconds.
Of 23 renamed cases, 12 dropped a reset label, four kept only their width,
four kept width and theme, and three kept the delayed-save scenario name.
The other 291 IDs matched exactly.

Two intermediate runs took 107.09 and 111.96 seconds, with 832.21 and
852.23 seconds of summed worker time. Both failed the 390 px Programs check
in `test_discover_source_bookmark_and_position`. Both traces showed
2870 px before activation, 2852 px at the click and 2852 px on return
with focus restored. The three-pixel limit is unchanged. See #393.
The second run also exposed the midnight issue above.

For #384, `make test-ui-screenshots` passed on Linux with updates disabled.
`test_ui_screenshots_training` adds 16 reviewed Chromium images across
two widths and two palettes. They cover Resume, expanded anatomy with
names, draft cover selection and logging with suggested weight and reps.
The #386 preview images show the compact Exercise choices and Back after Follow Program.
`test_ui_screenshots` retained all eight Program and record comparisons.
`test_large_text_navigation` caught clipping at 150% text on Progress and
now checks document width and all five links from 320 to 1280 px at 150% and 200%.

A clean packaging rehearsal reproduced missing Barlow fonts on the
integrated site. The updated Docker allowlist includes both weights
and the license. The image smoke test fetches these and six covers.
See the [verification map](../night-shift/matrix.md#integrated-checks)
for host checks and [rollback rehearsal](../night-shift/rollback.md)
for SQLite and PostgreSQL. Hosted image and exact-head verification
remain separate PR checks.

For #356, the 17 catalog cases with diagnostics took 13.19–13.24s on
four CPUs, down from 14.52–14.79s. Serial time fell from 35.21s to
32.91s. The comparison covered four working databases and both closed
templates, ignoring generated IDs, timestamps and Exercise revision values
derived from those IDs. Account details, 24 Programs, 32 Workouts, 264 Exercise
rows, seven listings and 22 Sessions matched. Catalog journeys keep publication, withdrawal,
revision adoption and equipment changes in Chromium at both widths.

On `d8c324d`, the new-account journey at 390px missed a deliberately hidden
Sign in with Google link because the viewport changed after login. The
revision journey missed a renamed Notes field because setup posted the
Workout directly. Starting at 390px and checking the note saved through
New Workout caught both regressions. Each failure kept a screenshot and trace.

After #354, the four Library and reminder cases that start with a single
Bench Press passed serially with diagnostics in 6.68s, down from 8.37s.
The six stored prescription rows, Program roles and schedules matched the
editor setup apart from save timestamps. The tests still edit the role,
add an alternative and review source changes in Chromium. All four
Dashboard training cases passed with the Session script delayed by 650ms.

For #348, `test_mobile_hold_and_cardio` passed 12 runs with diagnostics
enabled, six at a time. Both tabs and the server advanced together through
preparation, the target, overtime and three one-second holds. The session
clock showed 0:00 at the start, 0:01 after preparation and 0:04 after a
reload. Rest used real time. Comparing stored prescriptions across all 21
alternatives cases found the same Exercises, order, options, targets and
set counts before and after seeding the repeated setups. The editor
journey still adds alternatives at both widths.

For #346, the seven Chromium groups collected 21, 11, 21, 7, 19, 18 and 19
cases. The combined node IDs matched all 116 cases exactly once.
`test_official_program_discovery_from_programs` now reports each account
and width combination separately. With an unrelated teardown failure
in the 390px light screenshot case, the upload patterns retained its
trace and PNGs and excluded the intentional failures from both passing
diagnostic rehearsals.

For #328, replaying the app changes from #283 and #284 selected
`test_separate_plank_correction` once each. On the corrected checkout all
six and eight selected Chromium cases passed respectively. Running the
historical journey at 390 and 1280 pixels reproduced two matching seconds
inputs on `7fda753` and two matching 32-second results on `93ec306`.
Both widths passed with the exact duration label on `cb2feb5` and the
assertion scoped to Strength totals on `4f432c2`.

`test_desktop_chart_mismatch_retains_metric_history` intercepted the
desktop Cardio change event. The original chart assertion failed at
1280 × 844. The retained JSON showed HTMX processed the form, then Duration
was selected and requested while Average pace remained visible. No request
event followed the change. All five diagnostic and Cardio cases passed,
with artifacts retained only for the deliberately failing child run.
This reproduces a missed update. The cause of #297's failure in PR #323
remains unknown after five successful local repeats and an unchanged CI rerun.

Run 50565664236 failed all four screenshot teardowns when a passing test
removed diagnostics before its browser closed. All four reproduced locally.
`test_only_failed_teardown_keeps_screenshot_diagnostics` checks that the
passing case leaves no files and a teardown failure retains the chart JSON,
screenshot and trace. With diagnostics enabled, all 11 focused cases passed,
including the four screenshots, Cardio journeys and the separate workout
reuse spacing check. The hosted spacing failure did not reproduce locally.

`make test-e2e` ran all 27 browser tests after `make test`, confirming the production import check leaves the browser environment usable.

## Other evidence and remaining checks

### Integrated ownership (#447)

`make test-ui-replay` compares independent owner edits for the 17 shared
purposes in the report. It follows conditional class branches, counts real
applications in Chromium and identifies the four JavaScript-only sites.
`test_conditional_action_classes` checks the Resume, Pair workouts and
Dashboard alternatives. `test_finish_refresh_after_another_tab_times_a_different_option`
and `test_finished_report` change and restore Refresh session and sheet
error outlines. `test_shared_field_spacing` covers the two generated field
sites. `test_shared_panel_padding` verifies responsive spacing in Settings
and all three editors including both densities at 375 px. The [report](../ui-verification.md#production-response-replay)
distinguishes replay from live interaction. `test_invalid_picker_classification`
covers two field errors and embedded retry. `test_unfollowed_program_with_unmatched_workout`
covers Follow and equipment advice. `test_scheduled_unweighted_repeat` checks
the Dashboard receipt and the next Session’s repetition cue. The publication
journey checks Progress by copy after a second copy.

`test_every_range_has_a_current_owner` and
`test_even_unchanged_unowned_markup_is_rejected` replace checks for shrinking,
splitting, moving or relabeling outstanding migration ranges. The gallery
no longer presents a legacy list. The existing counts below describe the
individual migration revisions. See the [final inventory](../ui-verification.md)
for current totals. Disposable changes in `test_new_control_inside_an_existing_macro_requires_an_owner`,
`test_new_control_inside_an_existing_renderer_requires_an_owner` and
`test_parent_cannot_mask_a_shared_control` exercise
unregistered HTML, browser-created controls and caller overrides using
tags (including uppercase and escaped names), attributes, pseudo-classes
and selector lists with explicit local and CI fixture bases.

`test_find_session_set_controls` resolves the editor and renderer owners
with no #444 migration work. `test_set_stepper_rejects_local_field_override`
rejects a local padding mask. The training frame and renderer checks reject
an extra Log button and copied save and correction functions.
`test_user_cannot_read_or_change_another_users_session` covers HTTP access
control. Local runs used SQLite. PostgreSQL verification remains in CI.

`test_find_progress_results` follows the index. The ownership fixtures reject a
copied metric card, a local card override and a duplicate attempt renderer.

`test_find_progress_replacements` follows the shared GET form, date pair
and tabs through the index with no remaining #441 ranges.
`test_progress_response_cannot_copy_filters` rejects a copied dialog
inside the Overview response. The ownership fixtures also reject a second
filter renderer and an input override under the Progress view. Chart and
table migration continues in #442.

For #439, `test_find_shared_choice_labels_after_schedule_migration`
checks the direct callers and retired exceptions.
`test_field_accepts_named_density_but_rejects_registered_masks` rejects
a reminder-sheet field override, and `test_workout_renderer_cannot_be_duplicated`
rejects a second visit preview. Local checks use SQLite and Chromium.
Hosted verification remains separate.

`test_training_layout_cannot_keep_control_overrides` rejects the old heading
and button rules even when a different layout claims the Run button.

### Dashboard and Current (#438)

The index checks `test_find_training_and_dashboard_destinations` and
`test_find_resume_from_active_attempts_and_suggestions` trace the shared calls
and check that no #438 range remains. Disposable ownership fixtures reject a
retained primary button override, a duplicated elapsed clock and unauthorized
training scripts. Schedule and pairing internals remain with #439, history
rows with #440 and start conflicts with #443.

`test_layout_migration_cannot_claim_shared_field_styles` rejects transferring
a shared field override with a layout when retiring a legacy range (#437).

### Program editor (#435)

`test_find_program_placement_and_schedule` traces the Program form, child
frame, placement template, generated summary, order, roles and restoration.
No #435 ranges remain. `test_program_form_cannot_claim_hero_styles` rejects
a form claiming the tablet cover rule. The Program case of
`test_editor_loads_only_its_registered_renderer_inside_its_macro` rejects
an extra, substituted, inline or misplaced script.

### Workout editor (#434)

The index lists the shared header, cover and ordering controls and links
the generated positions, recovery and save handlers to browser checks.
`test_workout_targets_inherit_only_their_retired_styles` rejects a repeated
rule or local override. `test_workout_renderer_cannot_be_duplicated` rejects
a second registered definition.

### Private Exercise editor (#433)

`test_find_private_exercise_creation` checks the generated index and retirement of
the editor ranges.
`test_editor_loads_only_its_registered_renderer_inside_its_macro` rejects
moved, duplicate, inline or substituted scripts.
`test_retired_viewport_selector_cannot_be_claimed_through_metadata` checks scroll
lock ownership.

### Publication review (#431)

`test_trace_publication_owners` reconciles the shared controls and removal
of all 35 migration ranges. `test_preview_cover_rejects_repeated_or_local_overrides`
checks both the cover and shared credit. Local checks used SQLite and
Chromium. Hosted CI and PostgreSQL remain separate checks.

### Previews and bookmarks (#430)

`test_trace_preview_owners` reconciles consumers in the generated index.
`test_preview_cover_rejects_repeated_or_local_overrides` and
`test_registered_macro_cannot_be_copied_into_a_second_range` reject local
overrides and repeated definitions. Semantic copies under new names
still require review. The remaining Session guard belongs to #443.

### Collection ownership (#429)

`test_find_shared_collection_controls`, `test_trace_collection_tile_and_wrappers`
and `test_find_dynamic_collection_results` trace the public index to controls,
card wrappers, filter chips and paging. The migration count excludes #429.
`test_collection_tile_inherits_only_retired_selectors_once` rejects a duplicate
or new parent override. The preview shell and bookmark behavior remain
under #430 and publication management under #431. Local checks used SQLite
and Chromium. Hosted CI and PostgreSQL are separate.

### Collection headings (#455)

`test_find_styles_by_rollout` checks the heading rules in the index separately
from the adjacent tabs. The publication controls wrap independently of the
single heading action and empty-state links, so their alignment has its own
migrating CSS registration under #429.

### Site shell and account controls (#428)

`test_registered_site_shell` finds the shared heading, account template,
sign-in, navigation, breadcrumbs and preference fields in the index.
`test_page_composition_keeps_markup_inside_registered_calls` rejects raw
buttons, unknown calls and scripts in a page that extends base.html.
`test_navigation_transfer_rejects_caller_overrides` rejects duplicate
navigation styles, parent overrides and overrides inside container rules.
No #428 range remains. The three unchanged Library search assignments
formerly grouped with Sign in retain their provenance under #430.
Collection headings remain separate work in #455.

### One-line input ownership (#427)

`test_find_scalar_dialog_and_boundaries` locates the shared implementation,
Recovery caller, local examples and alternatives. No #427 ranges remain.
`test_input_dialog_rejects_caller_overrides` rejects a parent selector,
a second stylesheet claiming the component or its input, an injected class
and a copied dialog at the call. It accepts a replacement filter on the
incoming label and rejects the same filter on rendered output, both inline
and in a Jinja filter block. The unchanged Recovery caller passed
`make check-ui BASE=origin/main`. Indirect consumers and semantic duplicates
still need human review.

### Shared draft ownership (#426)

`make check-ui` passed against the reviewed revision and the integration
base. The index lists 879 remaining ranges and 36 registrations. Of the
14 remaining #426 ranges, mobile tools moved to draft-tools. The other
13 retain their source identity under the picker (#432), Workout (#434)
and Program (#435) tickets. The historical transfer checks retired in #447.

### Shared form controls (#425)

The ledger moved from 898 to 883 legacy ranges and from 13 to 30
registrations. All 12 #425 ranges migrated. `make check-ui` passed.
`test_find_form_components_and_consumers` finds the owners, callers and
gallery links. `test_migrated_controls_cannot_add_parent_overrides`
rejects a new parent selector and `test_renderer_can_initialize_itself_only`
rejects injected DOM construction.

For #397, `test_session_history_links_summaries_deletion_and_empty_state`
replaces a duplicate absence check for the same Session ID with a check
that the second attempt still opens and accepts a set. Disposable Chromium
runs failed at the URL checks when redirected to the deleted Session
after resuming or when Go to Library linked to Dashboard.

For #396, `test_local_sign_in_sign_out_navigation_and_theme` took over
the HTTP 200 and exact `/auth/login` checks from the retired
`test_landing_page_offers_google_sign_in`. In disposable Chromium runs,
the journey rejected HTTP 201 and a link to `/auth/login?unexpected=1`
before clicking. Hiding the link only on phones made the new-account
click in `test_official_program_discovery_from_programs` fail at 390 px
and left the 1280 px case passing. Changing the first count from 1 to 2
failed the ordered comparison in `test_dashboard_shortcuts_and_empty_state`.

For #394, `test_browser_evidence_tracks_replaced_test` in
`tests/test_workflow.py` rejects a stale citation, accepts its replacement
and keeps the retired name in Other evidence.
`test_browser_evidence_distinguishes_test_and_module` checks that a
same-named file cannot hide a deleted test.
`test_browser_evidence_preserves_journeys_and_manual_checks` retains
valid pytest paths spelled with `./e2e/`, `e2e/./` or `e2e//`.
`test_browser_evidence_rejects_wrong_qualification` checks missing modules
and reports the full incorrect path even with `./`, `../` or `//`.
It rejects `./test_session.py::test_browser` when the test is under `e2e/`.
`test_browser_evidence_checks_linked_test_paths` accepts a link to a
browser file with a line anchor, rejects a missing file and directs
links to `tests/` to Other evidence.
`test_browser_evidence_preserves_linked_rehearsal` keeps the OPS-07 link
with a wrapped Chromium label, filename or function name and catches
a stale citation on either side of the link.
`test_browser_evidence_checks_web_link_labels_except_rehearsals` accepts
the hosted rehearsal’s filename label and flags a stale browser test
linked between two rehearsal links.

`make check-coverage` accepted all 56 original stories and `make coverage`
produced identical rows. In a disposable copy, removing
`test_rendered_set_row_saves_retries_and_shows_finish_winner` made
SESSION-03 and SESSION-04 each fail independently with the missing name.
Both passed after narrowing the claims to the Finish conflict in
`test_finished_session_replaces_stale_correction`. That test does not
cover retrying a failed correction. Reviewers still check the assertions
behind each citation.

For #356, a deliberately stalled upgrade timed out after one second in
both synchronous and async code. A real retry reached the current revision
in the same process. The database URL, log handlers, signal handler and
any enclosing alarm survived. All 11 upgrades in the five affected Exercise
cases had a 60-second limit. Each of the three browser template upgrades
had a 30-second limit.

For #353, the 34 Exercise seeding and type checks passed in 3.96s on four
CPUs, down from 6.69s. The 90 migration cases took 10.32s, down from
15.90s. The ten SQLite files produced by the changed tests matched the
CLI runs on revision, column definitions, foreign keys, indexes and table
counts. `test_plank_upgrade_ignores_unrelated_legacy_names` still restores
the original rows on downgrade. `test_upgrade_preserves_custom_and_provisions_defaults_once`
still checks CLI refusal and a successful retry. An invalid revision
raised an error and left the caller's database URL and log handlers intact.

On a disposable PostgreSQL 17 server, scheduling the 15 migration cases
first took 7.67–7.95s for all 70 cases on four workers. The original order
with work stealing took 7.96–8.08s. The selected node IDs were identical
and no test schemas remained after each run.

For #348, 203 HTTP and database cases took 13.55s after reusing route
registration, down from 26.51s. All 138 workflow cases passed in 10.88s
with static simulator reads through jq and 14.35s with Python alone.
`test_staged_batch_change` checks both simulator files trigger the workflow
and cancellation tests. `test_verification_cache` and
`test_focused_cache_never_substitutes_for_full_verification` exercise the
combined target, including invalidation and recovery after failure.

After #351, comparing collected node IDs matched all 876 Python and
117 browser cases once each across the CI groups. The seven new or modified
cases from that PR passed serially with diagnostics in 8.06s. Their three
modules passed together in 8.24s on four workers (31 cases).

With four workers, the 23 runtime cases took 3.84s, down from 6.56s.
The 12 SQLite installations used distinct databases and account markers.
The original retained zero accounts and 107 Exercises. Seeding the three
review transitions in process cut 138 workflow cases from 16.96s to 15.53s.
`test_only_separate_review_records_can_approve` still exercises the CLI.

On eight CPUs, three uncached full runs on `0aae44d` passed in 59.8s,
58.5s and 60.8s including setup. The [first hosted run](https://github.com/chanpa/chan-flex/actions/runs/50645509013)
took 119s. The last test jobs finished at 95s. The final check queued for
18s. These timings prompted the Workout split and lightweight runners for
the scope and aggregate checks. The [next run](https://github.com/chanpa/chan-flex/actions/runs/50646559214)
passed in 105s. The final check queued for 3s. Catalog and Workouts each
took 78s, prompting a separate navigation group. With diagnostics enabled
locally, all 4 navigation, 17 catalog and 13 Workout cases passed in 20.6s
concurrently. `test_overlap_prepare_checks_preceding_ci` rejected a
navigation check from another run. The split passed all 993 local cases
in 57.0s on `3772794`. When the hosted drag preview failed, the alternatives
job saved the screenshot and trace and `verify` blocked the run. See
[SESSION-07](../coverage/SESSION-07.md) for reproduction and the corrected drag check.

The [corrected run](https://github.com/chanpa/chan-flex/actions/runs/50648039032)
passed in 101s. A repeat local run exposed an early Session submission.
Both delayed script checks passed after waiting for DOMContentLoaded.
Five related journeys, including both widths of `test_catalog_workout_actions`,
then passed with delayed Session setup. All 117 Chromium cases passed in
50.89s with diagnostics. [EX-01](../coverage/EX-01.md) records the remaining
risk before the form handler loads.

On four CPUs with diagnostics, shifting the seven Active Session ordering
cases to Workouts reduced the slower group from 18.68s to 15.93s. With
four workers per group running concurrently, all 14 alternatives and 20
Workout cases passed in 17.4s. The eight groups still collected all 117
Chromium cases once each.

For #346, the source, migrations, tooling and publication selections
collected 572, 90, 137 and 73 cases. The combined node IDs matched all 872 Python cases
exactly once.

On eight local CPUs the original Make targets took 2m03s and 4m34s.
An uncached `make verify-local` on `4fde01e` passed in 1m21s. The
[first hosted run](https://github.com/chanpa/chan-flex/actions/runs/50640296879)
took 2m31s, down from 7m50s for PR #345. Tooling took 95s, the largest
Chromium selection took 89s and one runner spent 48s installing system
packages. These measurements prompted the publication, progress and
workouts splits and the Chromium startup check.

For #344, collecting node IDs from the three Make targets confirmed that
662 source and 210 tooling cases cover all 872 tests exactly once. Both
groups passed locally with two workers and reported the 25 slowest phases.
The 45 cases in `test_seed_programs.py` and `test_exercise_seeding.py` passed
serially in 26.38 seconds with private database copies, down from 54.37
seconds with a reset per test. Hosted timings depend on runner capacity.

### Ordered batches and focused verification (#328)

- `test_resume_shared_plan_from_linked_worktree` checked phases, parents and
  order sources without changing checkpoints or worktree notes. After
  #296, #285, #289, #299 and #300 it reported #281, #286, #297, #300 and
  #290 respectively. `test_pause_on_conflicting_or_unavailable_observations`
  covered blocked dependencies, conflicting plans or instructions, stale
  merges and a missing parent. With a level-three heading on #291,
  both parents still recommended #281 after #296. An unrecognized heading
  above the phase table paused preparation. `test_explicit_single_parent_order` resumed
  an existing batch without a phase table.
- `test_handoff_expands_282_scope` matched all 21 distinct IDs including
  SESSION-01 through SESSION-05 despite overlapping ranges and a
  hyphenated label preceding the range.
  `test_correct_unresolved_scope_before_delegation` distinguished proposed
  and unknown IDs, rejected bad ranges and checked explicit corrections.
  `test_handoff_pauses_for_malformed_first_endpoint` paused on
  `OPS-08, SESSION-xx–05` and accepted a corrected range via `--stories`.
- With a recording uv substitute,
  `test_focused_journeys_report_overlapping_paths_and_reuse_success`
  showed both trigger paths, one selection and reuse on push.
  `test_focused_journeys_follow_renames_and_deletions` checked rename
  sides, deletion, unrelated paths and failure blocking verification and
  push. `test_focused_journeys_invalidate_replaced_head_and_changed_base`
  required a fresh run for either change. `test_docs_only_commit_and_push_skip_tests`,
  `test_cancel_before_release_and_verify_replacement` and
  `test_focused_cache_never_substitutes_for_full_verification` checked
  documentation skips, cancellation and full-run isolation.
- `test_prepare_checks_live_criteria` rejected ambiguous and malformed
  lists before worktree creation. `test_ordered_criteria` published and
  audited both heading levels while preserving examples, line endings and
  unrelated tasks. `test_issue_edit_during_publication` rejected stale
  evidence after a criterion changed. `test_compare_after_lost_create`
  compared the changed issue and applied PR without remote writes.
- `test_guarded_update_preserves_edit` and `test_guarded_update_lost_response`
  injected edits and interruptions for each body, preserving changes,
  withholding eligibility on conflict and recovering a single PR.
  `test_only_guarded_resource_is_written` kept the other resource manual.
  These guards are simulated. GitHub replacement remains manual for both
  bodies and simultaneous manual edits remain a risk.
- `test_audit_leaves_gaps_open` flagged missing observations, superseded
  reviews and pending main CI. Matching story and criterion bullets
  reporting an unrun, skipped or pending check also left the criterion
  open with a nonzero exit, including passive wording such as “has not
  been run”. It also rejected “Did not run test_ready on this branch.”
  and instructions to run a test.
  `test_audit_keeps_negative_assertions` allowed a recorded
  result that a standalone finish did not run a schedule update.
  `test_cross_parent_placement_requires_both_observations`
  kept a changed source open. A read-only #280 audit verified all ten
  children and #300. It paired #326 (PLAN-09, PLAN-12) and #327 (PLAN-13)
  with `test_tendon_placement` observations. Standalone training preserved
  both March 23 reminders and a placement finish moved only Upper / Lower
  to March 28. The other three deliberately unmapped criteria stayed open
  in the report. The parent remained unchanged.

The 15 focused OPS-03 cases in `tests/test_workflow.py` passed locally.
`test_workflow_overlap` blocked eligibility on failed jobs and pending
verify. `test_delayed_ci_and_lost_merge` checked fresh evidence before
merge. `test_complete_criteria_still_require_order_and_verified_merge`
and `test_audit_includes_previous_children_outside_scope` checked unique
merges, exact main CI and earlier children. The CI workflow is unchanged.
Release publication still requires a protected tag and successful verify.
No release was attempted.

On the initial `82797ff` revision, [hosted CI](https://github.com/chanpa/chan-flex/actions/runs/50564769717)
passed all jobs including verify. Full hosted
verification of the final integrated head remains pending.

### Earlier checks

`tests/test_runtime.py` imports the ASGI entry point in subprocesses to verify refusal when dotenv is disabled and only the file supplies the Google secret and process precedence over app dotenv values, including interpolation. `make test` passed the clean-checkout CSS, Ruff, 130 pytest cases and production import checks. In a disposable checkout, it rejected stale staged CSS, a failing pytest case and an app import of the development-only `freezegun` package. For #181, `test_openapi_exposes_exercise_and_program_catalog_routes` checks HTML pages, JSON search and the Follow POST in the generated schema. All 68 ordered route entries including dependencies and the full OpenAPI document with 57 paths matched main at `1962c0c` after cleanup. Private or unindexed external Python callers remain unknown. Hosted execution of both targets and Chromium system dependency installation is pending.

For #225, `tests/test_workflow.py` checks story consistency, batch recovery, review invalidation and local verification reuse. The 37 race and transaction cases also passed on disposable PostgreSQL 17. Two deliberate Chromium failures using explicit and implicit contexts retained screenshots, traces, console and page errors. Two passing cases discarded their artifacts. Hosted failure upload remains untested.

For the parallel CI split, pytest collection found 26 application journeys and 40 remaining cases. Their union matched all 66 browser tests without duplicates. The two jobs retain separate failure artifacts.

For #245, the batch subprocess tests in `tests/test_workflow.py` passed.
They cover ordered paged discovery, assignment and dependency reporting,
manual and open PR blockers, linked checkout resume with preserved edits,
changed or missing remote heads, integrated verification and repairs.
They reject mismatched CI, missing verify checks and unresolved threads,
and require main ancestry and issue closure before clean worktree removal.
`test_failed_repeat_verification_revokes_eligibility` rejects a previously
eligible head after a failed rerun. `test_cleanup_after_confirmed_merge_only`
preserves untracked files hidden by Git configuration and ignored secrets and
backups while allowing pytest cache removal.
`test_ambiguous_closed_dependency_blocks_prepare` rejects two matching merges.
`test_reconcile_queued_child_landed_after_init` resumes the queue only after
confirming closure and a unique merge.
The tests substitute GitHub CLI and a small verify-local target. A live
batch with hosted checks remains pending.

For #246, `tests/test_workflow.py` exercises separate review gates in
`test_only_separate_review_records_can_approve`, including unchanged state
after combined decisions and preserved optional notes.
`test_repeated_review_decisions_leave_checkpoint_unchanged` checks that
repeating either decision flag in either pass/block order fails without
changing a byte of the checkpoint.
`test_review_reset_retains_history` checks both SHA changes, a blocker
and CI repair. `test_legacy_combined_approvals_need_new_reviews` rejects
ambiguous evidence without rewriting the checkpoint.
`test_legacy_blocker_requires_fresh_verification` requires a new local
check after a historical blocker and preserves the earlier observations.
Even when both passes predate the upgrade, reconciliation, eligibility
and overlap preparation reject stale verification without saving edits.
`test_queued_notes_and_dependencies_cannot_publish` accepts planning
updates and rejects PR, run and merge evidence without changing state.
`test_overlap_changes_and_repairs_pause_later_work` checks repeated
authorization, order, pause and retained edits across processes.
`test_overlap_prepare_checks_preceding_ci` rejects conflicting run IDs for
source and browser (journeys) and allows overlap with only browser
(remaining) running before verify appears. Eligibility
still requires verify. A failed job during an active run, failed CI and
requested changes pause preparation and recording, preserve edits and
allow recovery. It also checks withdrawal from another worktree.
`test_record_respects_external_blocker_until_prepare_refreshes` rejects
starting work or clearing an unresolved external dependency until live
preparation confirms resolution. All 32 workflow tests passed with a
local remote and simulated GitHub responses. Live worker coordination
remains manual.

For #247, six cases in `tests/test_obsolete_verification.py` passed using
temporary Git repositories and a gated Make recipe.
`test_cancel_before_release_and_verify_replacement` changes the head without
changing the tree, observes cancellation while the gate is closed and keeps
an unrelated process running. The replacement runs both targets once and
then reuses success. `test_dirty_checkout_stops_direct_verification`
preserves an untracked edit. `test_fetched_base_changes_during_verification`
stops on a moved origin/main and `test_final_fetch_rejects_cache_after_main_moves`
prevents reuse after a remote change detected at completion.
`test_concurrent_review_survives_verification` cancels on a blocker and
`test_stable_run_retains_concurrent_approval` retains both approval and success.
The rehearsal substitutes tool versions and test targets. It does not time
a real Chromium cancellation or exercise a live remote.

For #248, `test_browser_evidence_checks_explicit_references` in
`tests/test_workflow.py` rejects HTTP and unit references in the browser
column. `test_browser_evidence_requires_qualification` flags a shared name,
and `test_browser_evidence_preserves_journeys_and_manual_checks` retains
a qualified Chromium journey, manual observations and a dash. In a copy
of these docs, inserting `test_openapi_exposes_exercise_and_program_catalog_routes`
in this story’s browser column failed the check and named the correction.
The corrected repository passed `make check-coverage` and `make coverage`
generated all 51 rows. Reviewers still verify the actual assertions and
manual evidence.

For #249, the local CLI tests in `tests/test_workflow.py` use a bare Git
remote and a stateful GitHub substitute. `test_partial_publication` checks
a gap, no closing reference and unchanged unrelated boxes.
`test_resume_writes_with_human_edits` observes one PR after a dropped create
response and manual updates, retains an unrelated issue edit and stops on
a changed PR. `test_conflicting_publication` rejects changed criteria,
identities and stale reports. `test_repair_after_lost_push` requires fresh
reviews and evidence after a head change and retries a failed replacement
push against the original remote commit.
`test_partial_publication_discovers_ci_only` finds the recorded PR run,
blocks overlap and merge, and rejects an edited PR.
`test_repaired_head_requires_fresh_publication` blocks stale evidence after
either the head or base changes, even with green CI. After republication
on the same head, it rejects the recorded run and delayed CI with a
missing or stale base association, then accepts CI for the new base.
`test_unknown_remote_branch`
blocks an unexplained remote ref. `test_delayed_ci_and_lost_merge` rejects
old CI, unresolved threads and missing or mismatched authorization, then
confirms one merge after a lost response. Live GitHub and simultaneous
edits during a body write remain untested.

For #249, `test_publication_drift_blocks_ci_eligibility_and_overlap` accepts
an unrelated issue note and blocks all three gates after PR edits, a fork
change, changed or unchecked criteria, or issue closure.
`test_partial_publication_discovers_ci_only` also rejects an unchecked
verified criterion. `test_pending_publication_blocks_reconciliation`
requires publication to resume after manual checklist resolution and
confirms the retry performs no extra writes.

For #250, all eight inspection tests in `tests/test_workflow.py` passed.
`test_inspection_serial_and_stale` shows assignment, moved main and
unavailable GitHub data from successive processes, preserving the
checkpoint without creating a lock. `test_inspection_scoped_handoff`
checks reproducible worker instructions, issue and dependency links,
stories, revision, shared edits, recovery and coordinator boundaries.
`test_inspection_pauses_handoff_on_moved_main` and
`test_inspection_reports_changed_dependencies` flag obsolete inputs.
`test_inspection_overlap_and_failed_checks` identifies both tickets,
the next queued child, reviews, CI run and failed job without fetching.
It also checks that only the later worker pauses when the earlier PR
returns for repair, including both handoffs.
`test_inspection_next_action_tracks_review_gates` and
`test_inspection_next_action_after_reviews` check instructions from
implementation through independent reviews, verification and publication.
`test_inspection_before_reconciliation` checks the reconciliation prompt
and pauses on failed checks or edited PR evidence before recording a run.
Tests used temporary Git remotes and simulated GitHub. Live manual blockers,
story selection and overlap authorization still need coordinator review.

For #250, `test_resume_writes_with_human_edits` and
`test_pending_publication_blocks_reconciliation` check that a lost create response or
pending checklist prompts the coordinator to check drift and resume
publication with the same evidence before reconciliation.
`test_pending_publication_after_revision_change` checks that a repair
after a lost PR response requires reviews, verification and fresh evidence.
`test_pending_publication_missing_proof` checks that status requests fresh
evidence when an older checkpoint lacks the pending base or when a review
or verification is missing.
`test_inspection_overlap_and_failed_checks` checks that a dirty later
checkout pauses its handoff while the earlier green PR retains its
eligibility instruction.

`test_partial_publication_discovers_ci_only` checks that status reports
green CI alongside missing evidence after reconciliation and directs
the coordinator to fill the gaps and repeat publication.

For #258, `test_ordered_criteria` in `tests/test_workflow.py` runs audit
and publication on numbered and bulleted checklists. It compares the
entire updated body, including mixed line endings, an uppercase check
and unrelated open tasks before and after the section. Audit reports
only the open criterion and succeeds once publication checks it.
`test_invalid_criteria` verifies both commands diagnose missing, empty,
repeated or ambiguous sections, duplicate or blank items, fenced examples
and unsupported lines without GitHub writes. Four verified repositories
each run four [named subtests](../testing.md#malformed-checklists).
Each starts with restored responses and batch data and checks both
commands’ exit statuses and diagnostics.
It covers a Unicode separator before a false fence close, a list fence
before an unchecked item and a nested heading within the checklist.
The tests cover the supported checklist syntax. General Markdown
rendering remains outside the rehearsal.
`test_inline_code_cannot_hide_unchecked_criterion` verifies that publication
rejects evidence matching only a fenced example without writing to GitHub.
`test_complete_criteria_still_require_order_and_verified_merge` rejects
reordered evidence before writing. `test_conflicting_publication` rejects
changed criterion text. These CLI rehearsals use simulated GitHub responses.
Live publication and concurrent edits remain untested.

For #259, the batch CLI tests in `tests/test_workflow.py` use a local Git
remote and a stateful GitHub substitute. `test_issue_edit_during_publication`
injects prose or adds, removes or renames a criterion after the checklist
read. The edit survives, the original and proposed text remain available
after restart, and eligibility fails. Stale reports fail on changed criteria.
Revised evidence and manual reconciliation complete publication with only
one PR creation and no merge. `test_pr_edit_during_publication` preserves PR
edits during publication and before the first read, including after a lost
create response. It checks that `show` retains the prior description and
revised evidence across retries, blocks completion and eligibility,
then accepts the manually reconciled
report and body with only one create and no merge.
`test_pr_changed_at_checklist_confirmation` rejects a late PR change before
recording evidence. `test_resume_writes_with_human_edits` recovers from a lost
create response and preserves an unrelated note through manual checklist
and PR updates. `test_ordered_criteria` checks the proposed body and resumed
audit with mixed line endings. Live GitHub and simultaneous manual edits
remain untested. GitHub provides no documented conditional body replacement.

For #260, `test_workflow_overlap` in `tests/test_workflow.py` compares
status and worker handoff with independent prepare, reconcile and eligible
runs. Inspection leaves refs, the checkpoint and simulated GitHub unchanged.
`test_inspection_overlap_and_failed_checks` resumes the earlier repair
while rejecting later preparation and preserving the draft.
`test_workflow_approvals_during_repair` records both approvals during a
gated verify, warns against retrying active checks and blocks publication
until success. `test_workflow_interrupted` blocks reconciliation and
eligibility after a lost response and resumes publication without a second
PR. `test_workflow_stale_evidence` changes the head, checks each missing
review and missing verification, then rejects the old report even after
the new checks pass. These local rehearsals substitute GitHub and the
verify target. Live coordination and hosted CI remain untested here.

For #261, `tests/test_obsolete_verification.py` exercises real processes
in temporary repositories. `test_restart_after_coordinator_exit` checks
running and uncertain status from a linked worktree across SIGKILL,
including retry advice and unchanged checkpoint bytes.
`test_bounded_attempts_after_legacy_interruption` checks legacy recovery
and five private logs after six runs. `test_interrupted_log_retention`
kills the sixth verifier just before removing the oldest log. A retry
leaves exactly the five recorded logs and preserves an unrelated file.
`test_late_result_after_retry`
resumes a suspended verifier after replacement success and checks that
the checkpoint and replacement log remain independent.
`test_cancel_before_release_and_verify_replacement` checks cancellation
details and unrelated process survival. `test_concurrent_review_survives_verification`
and `test_stable_run_retains_concurrent_approval` check supersession,
review preservation and successful attempt identity, revision and times.
`test_blocking_review_stops_verbose_checks_with_unread_stderr` checks
that a blocking review stops a verbose run before its stderr pipe is read
and that the private log still includes the end of the output.
`test_fetch_failure_keeps_private_git_diagnostic` checks that Git errors
before and after Make survive restart in the log and stay out of both
`show` and `status`.
In `tests/test_workflow.py`, `test_failed_repeat_verification_revokes_eligibility`
checks a 64 KiB log bound, private failure output retained through retry,
and eligibility restored only after success.
`test_repeat_verification_pauses_overlap` and
`test_legacy_interruption_pauses_overlap` check full status after PR
reconciliation. While checks run or remain uncertain, status pauses the
later worker and withholds the instruction to run verification again.
The legacy case checks that a replacement attempt ID takes precedence
even when older diagnostics remain. Recording success for the current
head restores CI monitoring without a supersession warning. Status
reports the local pass even when GitHub is unavailable and identifies
an unknown attempt when the checkpoint lacks an ID.
These rehearsals substitute
GitHub and Make targets. Live checks and host power loss remain untested.

For #262, `test_bounded_inspection` and `test_bounded_publication` in
`tests/test_workflow.py` compare one and eleven PR pages. Status and handoff
read the issue once and take nine simulated reads each.
`test_reopened_issue_blocks_inspection_and_prepare` verifies that status,
handoff and prepare ignore a mention and block a matching merge found on
the second timeline page. Repeat publication
takes six reads and returns the same short evidence-gap message. A closed
PR reusing the branch on the last page blocks publication. See the
[before and after counts](../testing.md#batch-tooling).
`test_compact_mutations` verifies the ticket, review outcome and next step,
preserved JSON history with a 36,000-character note, and unchanged failure
status. `test_pr_edit_during_publication` checks that an intervening edit
blocks confirmation. Live API traffic and latency remain unmeasured.

For #263, `tests/test_check_commit.py` runs the hook in temporary Git
repositories with a recording uv substitute. `test_staged_batch_change`
checks script and fixture changes select both suites alongside health,
coverage and Ruff. `test_staged_batch_rename_and_deletion` checks the old
name triggers selection and an unstaged replacement cannot restore a
deleted suite. `test_mixed_staged_changes_run_each_suite_once` checks
duplicate triggers and directly staged tests. `test_staged_deletion_blocks_commit_on_failure`
checks a failed cancellation suite leaves HEAD unchanged.
`test_unstaged_batch_change_keeps_focused_checks` retains session and
health checks without adding batch tests.
All nine hook cases passed. The two real suites passed separately
(135 cases). Hosted CI and a live push were outside this rehearsal.

For #308, `test_branch_push_checks_committed_scope_and_separates_cache`
uses a real Git checkout and recording uv to check an earlier commit on
the branch, changed bases, health, privacy and migration selection, and a
failed migration retry when only a versioned catalog input changed.
`test_verify_requires_integrated_head` checks that
the batch supplies the reviewed base. The cancellation suite checks
that a moved main invalidates the focused result and
`test_focused_cache_never_substitutes_for_full_verification` verifies that
a matching focused run still leaves both full suites to run on demand.

`test_inspection_scoped_handoff` checks the repair review and follow-up
instructions. `test_overlap_prepare_checks_preceding_ci` checks the
independent worker prompt during CI and blocks failed checks and requested
changes. These are simulated GitHub checks. Independence and the scope of
a repair still require reviewer judgment. A local rehearsal against the
changes from the parent of `bb4acc8` through `afbde53` passed four health,
24 migration and 27 access-related tests.

For #310, `test_docs_only_commit_and_push_skip_tests` exercises both hooks
with a real Git index and a recording uv. Root documentation, nested guides
and skill Markdown skip the test tools. `test_story_edits_require_coverage_without_running_tests`
rejects missing, untracked and malformed evidence. It accepts matching
staged evidence even with a conflicting unstaged edit. `test_mixed_and_renamed_paths_still_test` preserves checks
when moving code into docs. `test_documentation_scope_rejects_uncertain_or_unlisted_changes`
retains normal checks for empty, unknown and mixed changes.

The [mixed PR run](https://github.com/chanpa/chan-flex/actions/runs/50508283872)
for #310 passed source, both Chromium groups, PostgreSQL, image and verify
after the scope check. The local commit hook passed 156 checks on that revision.

For #313, `test_private_revision_reports_and_short_summary` checks that
large reports stay in a private directory shared across worktrees. It rejects
stale evidence and review SHAs and keeps earlier revisions after repairs.
`test_phase_handoff_checks_order_and_preserves_checkpoints` checks same-parent
and cross-parent handoffs, rejects skipped tickets and verifies that the
checkpoints are unchanged. `test_inspection_scoped_handoff` checks the worker
instructions. Fresh session creation remains a coordinator responsibility.

`test_compact_verification_keeps_diagnostics` checks silent success with a
retained log. `test_failed_repeat_verification_revokes_eligibility` checks
that compact failure points to private diagnostics and revokes eligibility.
`test_diagnosis_is_scoped_and_read_only` checks the recorded run and head
in the diagnosis prompt. `test_quiet_ci_watch_omits_progress_and_leaves_logs_for_diagnosis`
exercises both outcomes with a simulated CLI. Quiet watches of hosted
runs 50509140122 and 50132014029 returned one line each and distinct
success and failure exit statuses.

`test_compact_command_retains_long_errors` checks the private log preserves the first error even when the coordinator sees only the tail.

### Component inventory (#421)

In `tests/test_ui_index.py`, `test_find_primary_action`,
`test_find_shared_empty_state_and_picker_row` and
`test_find_program_specific_preview` found a CSS class, a shared macro,
a JavaScript result row and a Program-only renderer with real uses.
`test_find_scalar_dialog_and_boundaries` distinguished Recovery from
fixed choices, the reminder date subform, search, notes and confirmations.
`test_follow_response_paths` traced a Progress partial, Exercise selection,
the error page and start conflict to their handlers.
`test_reconcile_frontend_sources` accounted for 137 templates, 14 authored
stylesheets and 13 application scripts in the original review.
`test_reproduce_component_index` matched both runs to [the index](../ui.md).
`test_find_styles_by_rollout` matched selectors to destinations for search,
previews, filters, reminders, editors, publication, Progress and Session states.
`test_find_primary_action` also located Create and Exercise Progress disclosure
summaries and the hidden marker rule.
Five registrations and 919 numbered ranges remain in the initial inventory.
No production use moved. Semantic duplication and boundary accuracy need human
review. This work does not enforce migration policy or ship a gallery.

### UI ownership (#422)

In `tests/test_ui_check.py`, `test_unregistered_source`,
`test_same_count_replacement` and `test_new_renderer_inside_existing_source`
reject uncovered templates, partials, styles, inline and external scripts,
inline response HTML and an edited legacy line with a file diagnostic.
`test_caller_cannot_hide_behind_owner`, `test_page_sized_owner`,
`test_no_escape_hatches`, `test_no_selector_exclusions` and
`test_claiming_another_implementation` reject raw callers, arbitrary
class and HTML inputs, parent selectors and extra exclusions.
`test_registry_diagnostic`, `test_bad_metadata`,
`test_obsolete_example_in_comment`, `test_retired_component` and
`test_stale_index` identify invalid IDs, references, missing documentation,
obsolete examples, new retired calls and the regeneration command.
`test_private_markup_and_named_variants`, `test_private_styles`,
`test_first_caller` and `test_composition`
accept private rules, bounded sizing, a named variant, registered CSS
and JS with first callers and nested calls.
`test_commit_snapshot` accepts a good index despite a broken working copy
and rejects a bad staged line despite a local repair.
`test_css_definition_is_not_a_caller`, `test_css_example_must_apply_the_class`
and `test_registry_diagnostic` reject stylesheet examples, data attributes
in place of classes and verification links to ordinary functions.
`test_data_class_does_not_identify_a_component` and `test_nested_caller_override`
reject misleading attributes and styling added to a nested control.
`test_no_escape_hatches` checks second interpolations in classes and styles.
`test_claiming_another_implementation` rejects sibling selectors.
`test_renderer_ends_at_its_function` and `test_fragment_ends_at_its_registered_root`
reject extra renderers and unrelated sibling markup.
`test_class_in_title_is_not_an_example` and
`test_registered_range_requires_actual_class` reject a class mentioned
inside a title and an ignored duplicate class attribute.
`test_selector_lookup_is_not_a_class_application` rejects a JavaScript
lookup and accepts literal className, classList.add and setAttribute uses.
`test_private_styles` accepts nth-child arithmetic and attribute word matching.
`test_claiming_another_implementation` rejects sibling overrides following both.
`test_inactive_class_application` and `test_obsolete_example_in_multiline_comment`
identify obsolete examples by line inside JavaScript block comments,
template literals, Jinja comments and HTML comments.
`test_live_application_after_quoted_comment_markers` accepts a live class
assignment with a trailing comment between quoted comment delimiters.
All 74 ownership and nine inventory cases passed locally.
No production use moved. Dynamic calls, purpose overlap and deliberate
behavior differences still need human review.

### Gallery registration and deployment (#423)

`test_gallery_check_installs_pinned_uv` runs `make check-ui` and
`make check-commit` with no uv on PATH. A stand-in installer checks the
pinned version and records the gallery check in each case.

`test_gallery_links` checks index links and the absence of the legacy list.
`test_registered_gallery_example`, `test_orphan_gallery_example` and
`test_broken_gallery_state_identifies_component` check a disposable
registration, missing, empty and unlisted files and a broken second state.
`test_gallery_is_local_only` verifies app 404s. The Docker context excludes
the gallery and data. The image job runs `scripts/smoke-docker.sh` to check
the built filesystem and HTTP paths. The local Docker daemon was unavailable.

### Shared foundation ownership (#424)

`test_find_shared_foundations` locates eight owners and checks that no #424
ranges remain. `test_foundation_migration_preserves_selector_boundaries`
accepts a changed palette value and rejects an added parent selector.
`test_theme_cannot_expand_startup_markup` rejects extra markup in the
startup block. `test_icon_paths_are_data_only` rejects markup in the path
table. `make check-css` rejected the stale staged stylesheet and passed
with the Tailwind rebuild staged. Review indirect consumers and
feature-specific styles in the remaining migration ledger.

For #454, `test_field_accepts_named_density_but_rejects_registered_masks` rejects a
caller selector in either registered stylesheet.
