# Integrated UI verification · #447

The [source ledger](ui.md#source-ledger) accounts for 1,679 ranges across
178 templates, 21 scripts and 14 stylesheets. All 669 registrations are
current. Every registration owns a range and every range names an owner.
There are zero outstanding migration ranges, unowned source lines,
orphan registrations or deprecated consumers. See the [inventory
reconciliation](ui-guide.md#reproduce-the-inventory) for the original
records, later additions and retired sources.

The [index](ui.md) links each purpose to its implementation, variants,
states, constraints, production calls and verification. Follow imports,
includes and response references to the journeys below. The local gallery
adds 74 synthetic states for 27 entries. None count as production uses.
The ledger measures authored source. Browser checks separately exercise
the markup received or created during use. No duplicate purpose was found
in the reviewed paths. Determining whether new controls solve the same
problem still requires human review.

## Reproduce the checks

Use a clean checkout and the [browser prerequisites](testing.md). Run from
the repository root. Keep the 40 reference images unchanged.

```sh
git rev-parse HEAD
export UPDATE_UI_SCREENSHOTS=0
make check-ui BASE=origin/main
make check-coverage
make test-ui-replay
uv run --locked pytest -q e2e -k 'test_finish_refresh_after or test_finished_report or test_shared_field_spacing'
uv run --locked pytest -q tests/test_ui_index.py tests/test_ui_check.py
uv run --locked pytest -q e2e -k 'propagat or shared or draft_feedback or missed_draft or gallery_empty or input_dialog or masked_field or settings_and_publication'
uv run --locked pytest -q e2e -k 'keyboard or large_text or navigation or without_javascript or busy_submit or retry or recovery'
make test-full
git diff --exit-code -- e2e/screenshots
```

Record the exact head, local results and hosted checks in the PR. The
[workflow](../.github/workflows/ci.yml) runs ownership in `source`, Python
groups including `tooling`, and eight Chromium groups. Live probes run
in the corresponding Chromium groups.
`make test-ui-replay` is a separate local audit. It reuses HTTP tests in
one process outside the normal CI matrix. Check `verify` for that commit,
then repeat on main after merge. Parent #420 stays open for maintainer review.

## Browser comparisons

Each row describes a change at the owner, the observations expected in
Chromium and the comparison control. Run at **390 and 1280 px in light
and dark**. Read arrows as baseline, changed and restored. A temporary
marker, outline or wording change must be absent before and after the
edit. The tests compare the same unrelated control in each phase.
The [probe helper](../e2e/ui_probe.py) builds disposable CSS with Tailwind.
Template overlays and local script responses isolate edits from the checkout.
Each changed pass starts from the original owner sources. The field, picker,
Progress, publication and timer journeys isolate individual edits. Other
journeys can mark several distinct properties in the same source file.
They run each template, script and stylesheet separately so an edited
caller cannot supply a missing change in a different file.

| Owner and route to the consumer | Observation and independent control | Chromium evidence |
| --- | --- | --- |
| [Frame](ui.md#page-frame) and [Main](ui.md#main-navigation) | Header and Discover content span 92% → 84% → 92% with unchanged ink and action fill. Five labels lowercase and revert on Settings, destinations and 404. Account and theme screenshots stay equal. Guest, embedded and active views keep Main absent or hidden. | `test_shared_frame_change`, `test_main_navigation_propagation` |
| [Collection headings](ui-guide.md#collection-headings) | Library, Discover, Sessions and Progress include the added ! in the breadcrumb, including detail and preview paths where the title is removed. Dashboard and a Discover card retain their images. | `test_collection_heading_propagation` |
| [Collection search](ui.md#collection-search), [result count](ui.md#result-count), [empty state](ui.md#library-empty) | Programs, Workouts and Exercises each use Unarchived, Archived, Saved, Published and Discover. Clear the query locally to reveal Search → Find → Search. In separate passes zero gains ◆ and No matches grows 23 → 29 → 23 px. Empty Saved titles follow the same size change. Section titles and reset actions keep their labels. | `test_empty_collection_propagation` |
| [Tiles](ui-guide.md#collection-results) and [preview](ui-guide.md#preview-navigation) | The same 15 views plus the Discover alias show marked titles in Grid and List. A failed next page leaves 12 Exercises. The retry response and DOM add two marked cards and focus the first. Page headings and the separate unavailable Program stay unchanged. Floating credits gain an outline, inline credits stay plain. | `test_collection_card_propagation`, `test_preview_propagation`, `test_bookmark_propagation` |
| [Draft prompts](ui.md#draft-empty) | Both editors show 18 → 26 → 18 px titles, with the Library miss unchanged. A separate ◆ title edit reaches New Program, standalone Workout, embedded Workout, Add Workout in an existing Program and both gallery variants. New workout and Add exercises retain their labels and styles. Add, remove and Undo toggle the prompt. | `test_shared_empty_draft_change`, `test_gallery_empty_drafts`, `test_empty_draft_transitions` |
| [Panels](ui.md#surfaces) | Raise the shared padding by 6 px in four Settings panels, three Program sections and two sections each in Workout and Exercise. Recovery starts at 14 px vertically. At 375 px builder padding is 12 px and Exercise stays at 16 px. At 390 and 1280 px all three start at 16 and 25 px respectively. Brand padding stays zero. All measurements revert. | `test_shared_panel_padding` |
| [Fields](ui-guide.md#change-field-spacing) | Settings, all three editors, nested frames, placement fields and generated prescriptions measure 10 → 22 → 10 px, desktop draft 12 → 24 → 12 px and fitted selects 0 → 4 → 0 px. Save time zone retains its padding and radius. Editor focus rings change 2 → 6 → 2 px while the brand retains 2 px. | `test_shared_field_spacing`, `test_shared_draft_focus` |
| [Draft actions](ui.md#draft-actions) and [feedback](ui.md#feedback) | Mark the submit label in Program, standalone and embedded Workout and Exercise forms. Separately underline rejection messages there, in all four Settings forms and on four Program publication errors. Editor labels and heading styles stay unchanged. An invalid Settings POST returns 422 and restores the saved selection. | `test_draft_feedback`, `test_settings_and_publication_feedback`, `test_publication_propagation` |
| [Picker rows](ui-guide.md#choose-draft-items) | The ★ suffix reaches JavaScript-created rows after search, source changes and retry. A separate count mark occurs only on Workout rows. Title color, size and weight remain unchanged. A late response cannot replace the newest query. | `test_picker_propagation`, `test_latest_picker_query` |
| [Sign-in](ui.md#sign-in) | Add ◆ to the public header, landing hero and 403 recovery sign-in. The 404 retains Browse Exercises and the 403 retains Go Home. Private navigation stays absent. | `test_sign_in_propagation` |
| [Exercise](ui-guide.md#create-a-private-exercise), [Workout](ui-guide.md#edit-a-workout) and [Program](ui-guide.md#edit-a-program) | Marked field groups, covers, cloned targets and reorder actions reach standalone and embedded editors. Rejection, retry, replacement and Undo preserve the draft. Save or submit styling provides a comparison. | `test_exercise_editor_propagates_shared_designs`, `test_workout_editor_propagates_shared_designs`, `test_draft_feedback` |
| [Run actions](ui-guide.md#personal-programs-and-runs), [targets](ui-guide.md#workout-details-and-next-targets) | Run and Follow markers reach Current, Dashboard, covers and history as applicable. Target inputs on direct and fetched forms change 10 → 22 → 10 px. The skip link and Main stay unchanged in the respective journeys. | `test_program_propagation`, `test_workout_propagation` |
| [Suggestions and Resume](ui-guide.md#dashboard-and-current), [schedules](ui-guide.md#schedules-and-visits) | Follow the shared Resume mark through active and paused views. Regular, paired and reminder choices share the day and order edits. Main retains its original appearance. | `test_training_propagation`, `test_schedule_propagation` |
| [Session rows and reports](ui-guide.md#sessions-and-finished-session-reports) | The same marked 682 kg attempt and inset shadow appear in Sessions, Dashboard, its day dialog and Progress lists. View all keeps its destination and style. Report deletion retains cancel focus, including after target loading fails. | `test_session_row_propagation`, `test_finished_report` |
| [Progress controls](ui-guide.md#progress-filters-and-calendar) | Overview, Program, Workout and Exercise go from 1Y to empty Custom to 4W. Each switch sends one HTMX request. Both fragments and the single rendered view show the selected period's content. The empty heading disappears at 4W. Back fetches fresh Custom HTML. Apply range → Apply dates → Apply range while the Progress heading image stays equal. | `test_progress_propagation`, `test_progress_filter_history` |
| [Metrics and attempts](ui-guide.md#progress-charts-and-attempts) | Mark and underline the metric label in full HTML, both swapped fragments and visible totals. Match 62 kg for Exercise and 682 kg of 1,162 kg elsewhere. Hold, Cardio, bodyweight and empty variants keep their units and links. Page title remains unchanged. | `test_metric_propagation`, `test_conditional_metric_propagation` |
| [Session entry](ui-guide.md#active-session-entry-and-navigation), [sets](ui-guide.md#session-set-controls), [timers](ui-guide.md#effort-timers) and [review](ui-guide.md#review-and-end-an-attempt) | Direct and fetched conflicts share heading and Resume marks. Live and cloned fields, saved measurements and Finish or discard totals follow separate edits. Compare Finish during navigation and Order during logging, timing and review. | `test_active_navigation_propagation`, `test_set_control_propagation`, `test_effort_timer_propagation`, `test_training_review_propagation` |

## Production response replay

`make test-ui-replay` runs the [replay plugin](../tests/ui_replay.py)
against 478 HTTP cases. Jinja’s debug line mapping identifies macro calls.
For CSS, a separate render adds a unique marker to each indexed class
site. It follows conditional branches and includes. Removing these markers
must recover the original HTML. The browser receives the unmarked response
and swaps in each independent Tailwind build. For a macro it receives the
actual response, a new render from the same data with only one owner
edited, then a fresh render with the original template. Neither approach
resubmits a write. Each new combination of response template, owner and
direct call line adds evidence, including indirect consumers. The check
lists missing indexed calls and rejects mismatched browser counts.

| Production owner | Indexed lines | Direct and indirect examples |
| --- | ---: | --- |
| [Action](ui.md#action) | 24 | Settings forms, Recovery, equipment and progression saves, Exercise management, cancellation and destructive confirmation, draft and preview links, publication, Follow and restore, native Progress filters, custom dates and discard |
| [Icon](ui.md#icon) | 374 | Shared actions, navigation, collection cards, preview and editor controls, Program Runs, unmatched equipment advice, Completed today, Progress by copy, repetition cues, Session reports and charts |
| [Feedback](ui.md#feedback) | 61 | Required fields, embedded Exercise retry, publication warnings and receipts, Workout search and next targets, Progress retry after a failed swap, saving status, live Session and compact timer messages |
| [Theme switch](ui.md#theme-switch) | 3 | Header icon, account menu and training options |
| [Primary](ui.md#primary-action) and [secondary](ui.md#secondary-action) | 64 and 93 | Includes direct Add existing, New workout, Add exercises and submit buttons, conditional Resume, workout rows and Pair workouts. Refresh session is live only. |
| [Surfaces](ui.md#surfaces) | 58 | Editor and report panels, dashboard, history, Progress, training and settings. The target sheet error is live only. |
| [Display type](ui.md#typography) and [field labels](ui.md#field-label) | 45 and 9 | Headings including Choose reminders in the tendon preview, Progress filters and native dates |
| [Input field](ui.md#input-field) | 66 | Includes Settings, publication, training and editor fields. Two generated draft controls are live only. |
| [Select field](ui.md#select-field), [select form](ui.md#select-form) and [entry field](ui.md#entry-field) | 4, 1 and 6 | Account preferences, Settings and draft input or textarea labels |
| [Choice group](ui.md#choice-group) and [checkbox](ui.md#checkbox) | 2 and 5 | Program role, Track by, schedule, equipment and catalog choices |
| [Sheet heading](ui.md#sheet-heading) and [confirmation](ui.md#confirmation) | 12 and 8 | Embedded and dialog headers, reset, archive and deletion |

In replay, each owner independently gains a **3 px dotted magenta outline**. At 390
and 1280 px in both themes Chromium verifies that every invocation receives
the outline and all other outlines stay equal. The skip link or page
heading, falling back to the body on fragments, retains its font and
colors. Removing only the macro probe attribute must reproduce the response
byte for byte. Restoring the template or CSS must restore every observed style.

**Caller reconciliation.** The 17 owners above cover
835 indexed owner and line pairs. The replay covers 831 template sites.
These four JavaScript sites require separate live checks at both widths and
themes. The replay prints their names and never counts them as HTML.

- `static/cardio-timers.js:248` creates Refresh session.
  `test_finish_refresh_after_another_tab_times_a_different_option` checks the
  secondary outline and restoration while Minutes keeps its original style.
- `static/session-dialogs.js:159` creates the failed targets alert.
  `test_finished_report` checks the panel outline and restoration while
  Close retains its focus outline.
- `static/workout-draft.js:123` and `:179` create target controls and coaching
  notes. `test_shared_field_spacing` changes the shared spacing in both
  editors, checks those fields and compares Save time zone through restoration.

**Outstanding sites for these 17 owners** — none after running both
sets of checks. The local replay passed 478 HTTP cases and compared 747
samples across 2,125 combinations of response template, owner and call
line. Sample totals depend on the response order. The other grouped
journeys in the browser table use their own purpose-specific checks.
A registration or screenshot alone does not count as a propagation
experiment. The broader inventory has no automatic line-by-line replay
for owners outside this table.

The audit also found an unreachable Start action in `programs/_run.html`. Neither
Python nor any caller supplied `first_workout`, so the unused branch and
its last generated truncation rule were removed.

Replay uses production CSS with scripts and external requests disabled.
It includes native fallback content. Hidden controls are checked in the
DOM. CSS probes clone inert template contents into hidden hosts. Macro
probes compare declared outlines inside inert templates. It
cannot demonstrate visibility, every data permutation or script behavior.
The live journeys above cover dialog opening, validation, generated rows,
network failures, partial swaps and restored interactions separately.

## One-line input dialogs

The [dialog inventory](ui.md#input-dialog) has **one production caller**,
Program preferences → Recovery. It accepts a scalar number. The inline
Program field, fixed-choice Equipment, Progress date pair, search pickers,
multiline notes and confirmation actions have distinct purposes. A search
of authored templates and JavaScript for native prompts and scalar entry
found no second production caller. The local gallery adds **two examples**,
Name a group (text) and Set a limit (number). Its form actions are inert.

- `test_shared_input_dialog_change` and `test_input_dialog_examples` rebuild
  the single radius rule in `create.css` and observe **20 → 32 → 20 px**
  on each caller. Invalid input keeps focus, dismissal returns it and
  reopening resets edits. Recovery saves 3, 2 and 3 days in sequence and
  reads each value after reload. Progression, Archive Workout and Choose
  exercise keep their dialog screenshots.
- `test_input_dialog_dismissal` separately changes the native `closedby`
  default in `components/input_dialog.html`. An outside click closes all
  three dialogs, then leaves the edited field open with 17, then closes
  again after restoration. Escape and Close restore focus and discard the
  draft. Progression still closes on outside click.

## Failure rehearsals and limits

- `test_missed_draft_caller` points only Workout to a frozen template in
  a disposable loader. The unchanged CSS still gives an 18 px title.
  Program receives ◆ and the same browser assertion rejects Workout.
  `test_masked_field_diagnostic` injects the old editor padding override
  and reports 10 px where 22 px was expected. Neither changes the checkout
  or registry. The tests require the failures and verify restoration.
- In [ownership fixtures](../tests/test_ui_check.py), insert a control
  inside a registered macro or JavaScript renderer, or target a child by tag,
  attribute or pseudo-class from its parent. Cases include uppercase and
  escaped tags, selector lists, :required, :read-write and :focus. Both fixture bases reject the changes even
  when the containing source is registered. CI runs the same checks as local verification.
- Client state covers immediate focus, unsubmitted edits, pending locks,
  timer display and navigation. `test_busy_submit_once` prevents a second
  POST, `test_account_keyboard_and_saved_values` verifies the server's
  actual values after submission and reload, and the Progress comparison
  verifies Back against the server. A network failure must leave retry
  available. No persisted training data comes from the gallery.
- The index points to 664 browser verification references and five HTTP
  references (weight step, hold preferences, recovery actions, report dose
  and report sets). These are registrations, not distinct experiments.
  One-use markup and private descendants are checked through their owning
  journeys. The comparisons cover the listed consumers and representative
  data states. They cannot establish semantic uniqueness for arbitrary new
  callers or certify every possible data combination.
