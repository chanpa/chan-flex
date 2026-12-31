# Changing the interface

Start in the [component index](ui.md). Search by what the person wants to do.
For example, “ask for one value” leads to the Recovery dialog, the fixed-choice
Equipment alternative and the existing return-date preview. Search “picker” to
compare it with accepting a search result. Search a filename for a screen’s
controls and follow the ledger links back to its routes.
See [the reconciliation](#reproduce-the-inventory) for changes by issue.

## Choose an owner

1. Reuse a current component when its purpose fits. Follow its source, example
   and verification reference. Check the listed consumers before changing it.
2. Extend the owner with a named variant for a genuine difference. Keep wording,
   destinations and values as data. In review explain why the existing
   variants cannot serve the interaction. Avoid page-specific presentation overrides.
3. For a new purpose, including a one-off, add a stable `[component.id]` table
   in [ui.toml](ui.toml) with its first real caller. Copy the fields from a
   similar registration. Use a unique literal class or call token as
   `consumer`. Explain the closest alternative and the reason for the choice
   in review. For deprecated components name the replacement in
   `alternatives` and remove the remaining uses before retiring the owner.

The source ledger uses inclusive line numbers under `app/frontend`.
Assign every line once to an `@id`. One component can own several ranges.
Update ranges and source links with the implementation. A label cannot
grant an exception, even on an unchanged line.

Add a control by calling its registered owner. Put new rendering code
in a separate registered macro or function. Existing ranges cannot absorb
extra native controls, DOM creation calls or clones. Keep an existing
compound selector at its owner. New rules must be rooted at their
component and leave nested controls to their own owners.

## Check ownership

Run `make check-ui` against HEAD before committing. For the whole integrated
branch use `make check-ui BASE=origin/main`. The commit hook checks the
staged snapshot against HEAD. CI compares the checkout to the PR base,
the previous main revision or the tag's parent on a full tag run. A change
to `docs/ui.md` alone selects normal verification.

Point `source` to an owned definition, `example` to the actual call and
`verify` to a test as `path.py::test_name`. For a renderer whose internal
function differs from the public token, supply the literal `definition`.
Use `fragment` for its supporting template path under `app/frontend`.
Keep a macro and its private markup in a single owned range. In callers
use registered calls, named options and data. For class-only components,
use a single native element with the registered class. Keep styles rooted
at that class or declare a single `selector` such as `#rest-preview`.
Register JavaScript renderers separately. Supply text as data and constrain
numeric styles in the component. Avoid caller classes, free-form markup
and string-built HTML.

The check follows literal tokens, renamed Jinja imports, ranges and references.
Review computed calls, selectors and dynamic content by hand. Compare
overlapping purposes and record deliberate behavior differences. Run
the relevant journeys to check what the browser renders.

## Change a shared visual rule

Search [theme](ui.md#theme) for the palette and
[page-frame](ui.md#page-frame) for responsive alignment. The site header and
collection content use one frame. A panel adds its own padding and depth.
Use [icon](ui.md#icon) for a named symbol and keep the accessible label on
the action. The muscle illustration accepts region data and has a separate
[anatomy](ui.md#anatomy) owner.

Change the [surface](ui.md#surfaces) value `--panel-padding` to adjust
ordinary panels and editor sections together. Use `data-density="builder"`
on Program and Workout sections. These retain standard corners and compact
at 375 px. Exercise's `draft` density has 17 px corners and compacts at
365 px. The Program recovery section keeps a shorter vertical inset.
Use `test_shared_panel_padding` to check all three editors and Settings.

Change a value at its linked source. Keep chart values, image choices and
measured dimensions in the feature. The account menu and editor fields
have distinct focus offsets and colors. Compare those uses when changing the shared ring. The check preserves
existing global selectors at their owner. It also checks the startup markup,
CSS import sequence and anatomy fragments against the base verbatim.
Changing their structure requires a matching ownership check.

Run `make css`, stage the updated stylesheet and run `make check-css`.
With browser dependencies installed, run
`uv run --locked pytest -q e2e/test_ui_regressions.py`. The frame test edits
a disposable copy of the source and rebuilds it with Tailwind. It compares
the header and Discover heading before, during and after that one change.

## Compose a page

Extend `base.html` with a title and registered calls in the content block.
The [site header](ui.md#site-header) selects public sign-in or Main and
account controls from the signed-in user and active destination. A
[breadcrumb](ui.md#breadcrumbs) accepts ordered label and URL pairs.
Pass no URL for the current page. For a section title and its actions, use
[collection-heading](#collection-headings).

Use [sign-in](ui.md#sign-in) for the header, landing hero and login recovery.
The hero has a larger action over a dark photo. Recovery links use full
padding for the stacked layout. Keep these options at the action owner.
The account menu starts as a disclosure so links and logout work without
scripts. The [account sheet](ui.md#account-sheet) uses the shared choice
sheet and a history-backed heading. Its combined preference fields need
unit labels and compact spacing. Settings and training reuse those
choices in independent forms. Adopt saved values from the server and keep
the browser theme local.

Run `uv run --locked pytest -q e2e/test_main_navigation.py` to change only
the visible navigation labels in a temporary template loader, then
restore them. The test compares account controls, active destinations,
editor exclusions, the training view and signed-out entry.

## Collection headings

Use [collection-heading](ui.md#collection-heading) for a section label,
breadcrumb and optional action. Breadcrumbs alone have no title or action
layout. Main navigation selects the section across the entire site.

Pass a section and its root URL, then the remaining label and URL pairs.
Omit URLs on the current item. The default page variant supplies the h1.
Use detail when the item or report has its own level-one heading. Preview
also marks the navigation for transfer into a dialog. Only the breadcrumb
and optional return link travel with the loaded content.

The index lists ten calls. Follow the four list calls to 21 collection views.

| Caller | Route and composition |
| --- | --- |
| programs/_navigation | Current at /programs opens Create. Programs, Workouts and Exercises each show New on Unarchived, Archived, Saved and Published. The three list templates also serve Archived. Programs and Workouts have separate Saved and Published templates. exercises/collection serves both. |
| components/collections through components/discovery | Programs, Workouts and Exercises inherit the same catalog at /discover/{collection}. New Exercise carries the query string. /discover opens Programs. Older /programs/discover, /workouts/discover and /exercises/mine links share the current destinations. |
| sessions/list | /sessions keeps Progress above the history filters. |
| progress/_header | /progress and /progress/programs share overview.html. /progress/workouts and /progress/exercises have separate bodies. Period swaps replace only the results. |

The other six calls serve the following detail paths.

- programs/detail includes the archived Workouts view. workouts/detail covers
  standalone and nested Workouts. Both show Edit only when available.
- exercises/detail covers private and archived Exercises, publication
  management and shared Library previews. Edit opens the private disclosure.
- programs/preview, workouts/publication and the shared Exercise path use
  Library for Saved and authorized Published links. Workout previews have a
  compact return action because the same link must fit beside the breadcrumb
  inside the dialog. Plain Discover previews keep their own navigation.
  [preview.js](../app/frontend/static/preview.js) transfers marked navigation
  only. Nested personal Exercise previews leave the page heading behind.
- sessions/detail labels reopened reports. [Collection links](ui.md#collection-links)
  restore the referring view where available and open Exercise editing.
  A just-finished report and active training use their own controls.

Run `UPDATE_UI_SCREENSHOTS=0 uv run --locked pytest -q e2e/test_collection_heading.py`.
The propagation check edits the section label inside the breadcrumb so the
change remains visible after a dialog removes the title. To rehearse a copy,
point only sessions/list at a temporary copy of the unchanged collections
template in the overlay. The Sessions assertion must fail with unchanged CSS.
Six synthetic gallery states are separate from the route count.

## Collection results

Start with [collection-tabs](ui.md#collection-tabs) for destinations within a
section. Only Library has a segmented second row. Both sections use
[collection-search](ui.md#collection-search) and [result-count](ui.md#result-count).
Library submits a native GET with its own reset URL. Discover submits the
search and filter dialog together. Its choices need an All option, submitted
values distinct from display labels and dependent fields that can disappear
without submitting. Use [catalog-choice](ui.md#catalog-choice) for one value
or [multi-filter](ui.md#multi-filter) for several checkboxes. Entry fields and
ordinary preference selects have different submission rules.

Follow [collection-tile](ui.md#collection-tile) through these wrappers.
Each row covers Programs, Workouts and Exercises in both Grid and List.

| Views | Route to the shared title |
| --- | --- |
| Unarchived and Archived | Each list calls personal_grid. Programs use personal_program for copy status, outcomes and guidance. |
| Saved | saved_grid calls listing_card with the Saved return path. Unavailable Workouts and Exercises keep a title with no preview link. Unavailable Programs are separate removal rows under their own heading. |
| Published | Program and Workout management pages call published_tile. The Exercise collection calls it through published_exercises. Withdrawal falls back to management or a non-link. |
| Discover | Each catalog calls catalog_grid and listing_card. The /discover alias shares Programs. Show more inserts the server-rendered Exercise cards. |

[Collection paging](ui.md#collection-paging) reveals twelve results at a time
and remembers the originating link and position. Explicit Exercise pages keep
Prev and Next. [Filter chips](ui.md#filter-chips) remove one criterion while
preserving the others. The shared [empty state](ui.md#library-empty) resets
Library search or Discover filters and keeps the separate creation link for
Exercises. See [preview navigation](#preview-navigation) for dialog and bookmark behavior.
See [publication review](#publication-review) for author controls and reports.

Run `UPDATE_UI_SCREENSHOTS=0 uv run --locked pytest -q e2e/test_collection_cards.py`.
The test changes the visible title once in an isolated template loader,
checks 15 views and one alias, and restores the original. It compares
unrelated headings and the separate unavailable Program row, verifies
a failed Exercise fetch and retries it by keyboard. To rehearse a copy,
give saved_grid a temporary import of the unchanged catalog card template.
Saved titles must fail the comparison even with identical CSS.

## Preview navigation

Use [preview-sheet](ui.md#preview-sheet) with the matching route context.
A choice sheet closes with its form. A preview has an address, a scrollable
body, independent actions and a history entry for each nested Exercise.
The direct page and fetched dialog use the same response. Leave Library
navigation with collection-heading. Only its marked trail and return link
travel into the dialog. Discover uses [preview-return](ui.md#preview-return)
with its filter query. Direct previews hide dialog-only controls.

| Entry | Content and return |
| --- | --- |
| Discover, Saved and Published Programs | programs/preview calls program-overview. Its summary and sequence also serve the catalog template in the Program editor. The template omits the bookmark. Revision notice and archived copies have separate owners. |
| Discover, Saved and Published Workouts | workouts/publication calls workout-overview. Use workout-links for focus jumps and Progress, catalog-actions for scheduled starts and copies, and workout-start for an independent attempt. |
| Shared and private Exercises | exercises/detail uses exercise-factsheet, exercise-anatomy, exercise-author and exercise-actions. Only private Exercises show the private label and management controls. Cardio supplies measurements instead of a muscle map. |
| Nested choices | Both sequences and standalone Workouts use preview-position, including publication review and draft templates. Review expands guidance without a link. Draft Exercise links open above the picker. Personal Workout details also use the preview dialog. |
| Result controls | bookmark-button serves listing-card, remove-bookmark and preview-bookmark. bookmark-sync reads the returned form, including removal of an author’s last legacy bookmark. Saved uses native redirects. Removing a Program there leaves its preview open with a Saved link. Withdrawn Programs have a separate removal row. |

Run `UPDATE_UI_SCREENSHOTS=0 uv run --locked pytest -q e2e/test_preview.py`.
The title probe adds a star where preview-title captures the name, then
restores the original loader. At 390 and 1280 px in both themes it checks
nine source links and their direct addresses, the private Exercise, a
Program template and its nested Exercise. It checks the unmodified card
names, URLs and keyboard return separately. All are production paths with
synthetic data. To rehearse a copy, import an unchanged copy of the title
in the banner only. The direct Program and Workout comparisons must fail.
For a repeated same-file definition or a parent CSS override, run the
disposable registry rehearsals in `tests/test_ui_check.py`.

The separate bookmark probe replaces the save icon in bookmark-button
with a star. For each collection it checks the Discover card before and
after saving, the Saved removal button and the fetched and direct previews
from both sources. It checks Back and the result link independently, then
repeats with the original icons. To rehearse a copy, point the imports in
catalog_card.html at an unchanged copy of bookmark.html in the temporary
loader. The Discover card must fail the star check.

## Publication review

Start with [public-author](ui.md#public-author) for the name people will
see in Discover. Keep it separate from account preferences. A Program can
show help and errors or lock the approved name. Workout preparation and
private Exercise consent ask for the name before review. Exercise details
offer the field inline beside Preview publication.

| Consumer | Shared design and distinct decisions |
| --- | --- |
| Program and Workout Published lists | [Published plans](ui.md#published-plans) uses published-tile and Library actions. Programs expose aggregate saves and current followers. Workouts use the Workout summary and link to restoration when the source is archived. |
| Exercise management | Published Exercises link to the private movement for review. The live listing and both plan cards call [withdraw-listing](ui.md#withdraw-listing) with the revision on screen. Withdrawal leaves the source available for republication. |
| Program and Workout containing private choices | [Private decisions](ui.md#private-decisions) presents required consent for every movement, replacement links to individual options and a cancel route. The review grid also pairs a Program snapshot with its audience form. |
| All three confirmation forms | [Publication heading](ui.md#publication-heading) identifies preparation or review. Workout review already has a cover title, so it uses the smaller publication-kind label. [Exercise release](ui.md#exercise-release) appears alone and in both plans through exercise-releases. Publication-proof carries the digest and approved identities. Publication-actions submits or leaves without saving. |
| Source and advice | [Variation credit](ui.md#variation-credit) serves author and reader views of both plans. Workout advice also appears in both draft template previews. [Published rest](ui.md#published-rest) serves Program review, preview summary and both template sources, including an explicit zero. |
| Existing copies | [Revision changes](ui.md#revision-changes) lists published changes and each private restart comparison. Only the latter can describe personal edits. The action row also serves Keep my copy on a Workout placement. |
| Other accounts | [Private report](ui.md#private-report) owns the disclosure, reason, revision and receipt in each direct and fetched preview. A Program receipt uses the redirect query and the stored report. A query alone never confirms submission. |

Use [feedback](ui.md#feedback) for the four Program validation messages,
revision warnings and private receipts. Plain errors retain the field text
color. A conflict needs a separate highlighted block and a receipt replaces
the disclosure with a spaced status. Confirmation, withdrawal and reporting
keep the submit label and announce pending saves in the form.

Run `UPDATE_UI_SCREENSHOTS=0 uv run --locked pytest -q e2e/test_publication_controls.py`.
The test adds one distinct visible marker per shared template design in
an isolated loader. Separate dotted outlines identify six style rules in
a disposable Tailwind build. Compare the indicated controls, original text
and Main navigation at both widths and themes, then repeat with the original
loader and CSS. All cases use production routes with synthetic records.
The template checks inspect both fetched responses and open dialogs. To
rehearse a copy, import an unchanged copy of public-author in Exercise
management only. The first changed review must fail for a missing marker.

The credit alignment rule spans result cards and previews. Run
`test_collection_card_propagation` and `test_preview_propagation` with
the same settings. Only Grid cards and preview credits should gain the
temporary outline. List resets the badge to inline text.

## Compose a form

Use [action](ui.md#action) for labeled controls. Inside a form a native
button with no type submits by default. The macro defaults to
`type="button"` so opening a picker never submits the form.
Pass `mode="submit"` for a native save or `href` for a link, including
Cancel when it navigates away. A confirmation has a separate cancel
button with `formmethod="dialog"` and a destructive submit. Supply
the destination and consequences as data. Use the existing primary and
secondary classes directly for native controls with their own behavior.

Use [select-form](ui.md#select-form) for a single required selection with
guidance and a native POST. For larger forms use select-field, entry-field
or choice-group. A radio group has one selected value and a legend.
Checkboxes can have multiple independent values. Program and Workout
basics compose different field sets. Both reuse entry-field for names
and multiline input. Both explicitly request the draft density.
See [field spacing](#change-field-spacing) for the other controls.

Use [draft-items](ui.md#draft-items) for the item count, add controls and
[draft-empty](ui.md#draft-empty) prompt. Its adjacent list controls prompt
visibility as rows change. Library empty states offer different navigation
and search actions. Use [draft-actions](ui.md#draft-actions) for the sticky
footer with Undo, validation feedback, a save label and a Cancel destination
or embedded dismissal. Exercise creation shares the footer without Undo.
See [draft pickers](#choose-draft-items) for selection and the
[Workout editor](#edit-a-workout) for targets and ordering.
See [Edit a Program](#edit-a-program) for placement details and scheduling.

Run `test_shared_empty_draft_change` in `e2e/test_ui_regressions.py` to
rebuild with a larger title, check both editors and a Library no-match
result, then compare the restored design. Run `test_empty_draft_transitions`
in `e2e/test_workout_creation.py` for focus, count and restoration.

Use [feedback](ui.md#feedback) for a status or an alert.
Keep the action label while saving. A native save uses data-save-once.
An asynchronous handler checks disabled before starting and calls
setSaving on entry and recovery. Provide a live data-saving region in
the form. The account script loads these helpers on signed-in pages.
Run `test_shared_field_change` in `e2e/test_ui_regressions.py` to
compare the same style change in Settings and New Program.

## Change field spacing

Use [input-field](ui.md#input-field) on a native control or let
[entry-field](ui.md#entry-field) render a labeled text, number or multiline
value. Set `draft=true` on entry-field for the draft density and stacked
label gap. A one-value dialog keeps the default. For native fields use
`data-stacked` when the field needs that gap and scroll clearance.
The editor location never selects a density.

| Production use in the spacing check | Field input and reason | Top padding at 390 / 1280 px |
| --- | --- | --- |
| Settings → Time zone, Weekly goal, Weight increment and Default hold preparation | select-form and preference-fields call select-field with default spacing | 10 / 10 |
| Program name, Weeks, Description, Rest days, Progression and the reminder interval after switching a cloned placement to Supplementary | entry-field or native `data-density="draft"` with `data-stacked` for space below the label | 10 / 12 |
| Equipment setup and the cloned Program role | `data-choice="stacked"` keeps the select on its own row with an 8 px gap | 10 / 10 |
| Workout name and Notes on their own, in a Program frame and on Add Workout for an existing Program | entry-field with `draft=true` | 10 / 12 |
| Existing Program → Add from Library → Library Workout and Program role | `data-choice="inline"` keeps a 6 px gap. The role alone on a catalog copy uses the default. | 10 / 10 |
| Standalone and nested Workout → Add exercises → generated sets, reps or seconds, rest, load, side, duration, distance, incline, heart rate, calories, resistance, power, floors and jumps | [draft-targets](ui.md#draft-targets) selects `data-density="target"` with `data-stacked`. Narrow grid cells need compact spacing and larger numbers even on desktop. | 10 / 10 |
| Coaching notes for each of the four added choices in each Workout | Native draft textarea with `data-stacked` outside the target grid | 10 / 12 |
| Exercise name, Description, Instructions and Video URL in Library and in both Workout frames | Native draft controls without the gap because labels already provide spacing | 10 / 12 |
| Set target, Equipment, Category and the Activity select revealed by choosing Cardio in all three Exercise editors | `data-density="fitted"` aligns 46 px selects in narrow columns. Inline space contracts at 415 and 365 px. | 0 / 0 |

Picker searches, weekday scheduling, checkboxes and radios have separate
interactions and layouts. Keep these out of the text and select variants.
The account sheet uses compact preferences outside this editor check.
Gallery examples are separate from the production measurements.

Run with screenshot updates disabled.

```sh
make check-ui BASE=origin/main
UPDATE_UI_SCREENSHOTS=0 uv run --locked pytest -q e2e/test_ui_regressions.py -k 'shared_field or masked_field or shared_draft_focus or shared_form_controls or screenshots_training'
uv run --locked pytest -q tests/test_ui_check.py -k field_accepts
```

On the original branch base, changing 0.625rem to 1.375rem moved Time zone
from 10 to 22 px. Program name, Weeks, Description, Workout name, Notes
and Exercise name stayed at 10 / 12 px. Restoring the source returned
Time zone to 10 px.

In both themes the disposable Tailwind build now changes one base spacing
value from 0.625rem to 1.375rem. Desktop draft fields add 2 px to that
value. The independently fitted selects get one edit from 0 to 4 px.
Chromium measures 10 → 22 → 10, 12 → 24 → 12 or 0 → 4 → 0 across the
table, including after returning to the original stylesheet. Save time zone
keeps its padding and radius. `test_masked_field_diagnostic` adds the old
ancestor override in isolation and catches “Program name padding-top:
expected 22px, got 10px”. The disposable registry accepts a named density
and rejects the override even with an input-field ledger entry.

## Choose draft items

Use [picker-search](ui.md#picker-search) to switch source and query.
A one-line input dialog accepts the value typed. These dialogs accept
one or more results, so typing must leave the draft alone.

| Production journey | Selection and return |
| --- | --- |
| Program → Add existing | [Workout picker](ui.md#workout-picker) filters local option data by source and text. Library and Discover have separate keys. Add appends copies in selection order. |
| Standalone or nested Workout → Add exercises | [Exercise picker](ui.md#exercise-picker) fetches All, Strength, Holds or Cardio, pages and retries by offset. Selection survives a search. New private Exercise passes the query into creation. |
| Either Workout → Add alternative or Replace exercise | The single variant commits immediately. Cancel keeps the current choices. |
| Program or either Workout → Use template | [Template picker](ui.md#template-picker) filters Library and Discover, then fetches the chosen revision for preview. Back restores the result. Replace and Undo act on the unsaved draft. |

[Picker-result](ui.md#picker-result) renders the title, artwork, details
and indicator for all four interactions. Template rows carry a Preview
prefix. [Picker-row](ui.md#picker-row) clones the same markup for fetched
Exercises and local Workout results. Use the ID as the key even when
labels match. Workout detail’s inline finder and Progress selection have
separate return and filtering behavior. Use [Progress picker](ui.md#progress-picker) to replace a history subject.

Run `UPDATE_UI_SCREENSHOTS=0 uv run --locked pytest -q e2e/test_draft_pickers.py`.
At 390 and 1280 px in both themes the isolated loader adds ★ to result
titles, ✦ to Workout metrics, ◆ to headings, ● to Replace and ◉ to Undo.
Search placeholders start with Find. The disposable CSS build outlines
the dialog. Compare every visible row, the unchanged Use template opener
and Cancel, then restore and repeat. These are production callers with
synthetic data. The separate gallery demonstrates one ordered picker.
To rehearse a copy, import an unchanged picker_result in draft_picker.html
only in the disposable loader. The first Library Workout must fail the
star assertion even with identical styles.

## Create a private Exercise

Use [exercise-builder](ui.md#exercise-builder) with the private return header.
It composes the same form for Library, New Workout, New Workout inside a
Program and Workout detail. [Private-editor](ui.md#private-editor) opens a
separate document for the last three paths. Validation replaces that document
and leaves the parent history intact. A successful response supplies the saved
identity to the parent. The draft picker only finds existing results.

Use [choice-group](ui.md#choice-group) for Track by and Program role.
[Classification](ui.md#exercise-classification) keeps fitted selects alongside
each other. The name and [guidance](ui.md#exercise-guidance) have separate
labels and draft fields without the stacked gap. Use the draft panel density
for the identity preview and fields so both have room on small screens.
[Equipment requirements](ui.md#equipment-requirements) shows standard choices
in management and compact wrapping checkboxes in creation, where they share
the narrow panel with Other measurements. [Muscle assignment](ui.md#muscle-assignment)
adds editable roles to the read-only anatomy map. The guide, role buttons and
both live diagrams use the same role palette.

Run `UPDATE_UI_SCREENSHOTS=0 uv run --locked pytest -q e2e/test_exercise_editor.py`.
The original, changed and restored runs exercise all four production paths
at 390 and 1280 px in both themes with synthetic data and no gallery callers.

| Disposable change | Observed result |
| --- | --- |
| Add ◆ to each shared heading or label in the isolated template loader | Private, identity, name, classification, guidance, role guide, muscle choices, requirements and Other measurements change in every editor. The requirement hint also changes in management. Both Workout role legends and every Track by legend change. |
| Mark compact checkbox labels and add 2 px letter spacing | Every visible requirement and Other measurement in creation changes. Management checkboxes stay unchanged. |
| Outline draft panels, give the frame dialog a dotted border and space radio groups by 1 px | Both panels change in all four paths. Only the three embedded paths have a dialog. Program role and Track by both change. |
| Change input corners from 10 to 21 px and alert spacing to 3 px | Strength fields, revealed Activity and retained guidance change, including after rejected input. Missing primary muscle, activity and name alerts receive focus and the new spacing. Save keeps its markup, colors and corners. |
| Change Secondary from yellow to magenta in the editor script | Both Forearms diagrams, the role button and the guide change after rejection. The original guide kept a separate yellow constant, which failed this comparison. All four return to yellow on restoration. |

Escape returns focus to the opener. Correcting the errors appends the new
choice without losing earlier order, notes or load. Workout detail retains its
duration and notes. Run the separate [spacing check](#change-field-spacing)
for base density changes. The [draft disclosure](ui.md#draft-disclosure) aligns the summary and open arrow in both equipment and recovery.

## Edit a Workout

[Workout layout](ui.md#workout-layout) places the form and shared sticky
actions together. The only other form, [assignment sources](ui.md#assignment-sources),
adds a Library copy directly to an existing Program. It stays outside the draft
because the two actions submit different data. Use the picker to add a placement
to an unsaved Program.

| Production path | Inputs and behavior |
| --- | --- |
| New and Edit Program, New and Edit Workout | [Draft heading](ui.md#draft-heading) adds a template action to the plan breadcrumb except on Edit Program. [Draft hero](ui.md#draft-hero) presents the name, counts and [cover choices](ui.md#draft-covers). The same six radios also serve both Workout settings views. |
| Library, Add Workout in an existing Program, placement edit and embedded creation or update | [Workout form](ui.md#workout-form) keeps the draft identity and edit revision. Only placements have a role. Embedded validation returns the unsaved choices to the parent. Final submission belongs to the Program. |
| Initial, restored and browser-created rows | [Workout position](ui.md#workout-position) groups [targets](ui.md#draft-targets), coaching notes and the replacement action by occurrence. The read-only preview cannot edit or reorder choices. [Draft order](ui.md#draft-order) serves Program placements and the cloned position and choice controls. Moving an option keeps its fields. Moving a position carries every option. |
| Rejection, retry, template replacement and Undo | [Workout save](ui.md#workout-save) uses shared saving and draft feedback. A rejected option opens for correction. [Workout recovery](ui.md#workout-recovery) restores draft data and template origin together. |

Run `UPDATE_UI_SCREENSHOTS=0 uv run --locked pytest -q e2e/test_workout_editor.py e2e/test_workout_creation.py e2e/test_ui_regressions.py::test_ui_screenshots_training`.
The propagation test adds visible ◆ markers to shared content, changes
the cloned symbols and outlines the hero, cover choices, rows and target
labels in a disposable build. It checks all four theme and width combinations
before, during and after the edit, including saved and freshly added positions.
Submit labels and styling stay unchanged. These are production paths with
synthetic data. To rehearse a copy, import an unchanged copy of
`components/workout_editor.html` in `components/program_editor.html` only. The Program hero
must fail its marker check even with shared CSS.

## Edit a Program

[Program form](ui.md#program-form) submits ordered copies with the draft
identity or edit revision. [Placement template](ui.md#placement-template)
composes role and reminder fields with the same order controls as the Workout
editor. A placement needs a role, Regular sequence number or Supplementary
marker and schedule. A Workout position instead groups Exercise options.
Only unsaved child prescriptions reopen inside the [nested Workout](ui.md#nested-workout)
frame. A Library selection carries the source revision until the server
creates an independent placement. [Draft rotation](ui.md#draft-rotation)
tracks days by placement even when names repeat. [Program replacement](ui.md#program-replacement)
restores those rows alongside the captured fields.

Run `UPDATE_UI_SCREENSHOTS=0 uv run --locked pytest -q e2e/test_draft_feedback.py`.
Three direct [draft actions](ui.md#draft-actions) calls cover twelve production
paths with synthetic records and no gallery examples.

| Editor | Paths checked |
| --- | --- |
| Program | Create and edit |
| Workout | Library create and edit, saved Program create and edit, nested add and update |
| Exercise | Standalone, saved Workout, unsaved Workout and nested Workout |

In an isolated loader the first edit adds ◆ beside the changeable submit label,
so the marker also survives the child switching to Update workout. The second
edit underlines [feedback](ui.md#feedback) alone. The retry variant starts
hidden because an interrupted embedded Exercise request has no server-rendered
response. Ordinary validation alerts remain available for server messages.
Each route shows the marker and then the underline in its respective run
at 390 and 1280 px in light and dark. Name inputs keep their original label and
appearance. Restoring the loader removes both edits. To rehearse a copy,
import an unchanged footer in the Program form. Its first changed label
must fail even when the stylesheet is shared.

The #435 comparison against 4b2efdf used the same saved long-name Program
with Regular and Supplementary rows, a Monday assignment and two days of
rest. Compare the header, placements and main content after opening recovery.
All twelve comparisons met the existing screenshot tolerance. This comparison
used disposable captures and left the checked-in baselines unchanged.

## Personal Programs and Runs

Use [Program totals](ui.md#program-totals) for the actual placements,
positions and duration. Official guidance in Current also uses training
level and frequency. The former unused totals template has been removed.
[Program placement](ui.md#program-placement) preserves the Library search
on Workout and reminder links. The archive fetch extracts that same list.
Weekly scheduling stays above [preference-list](ui.md#preference-list).

Recovery uses [input-dialog](ui.md#input-dialog). Equipment needs a fixed
choice associated with the Follow form even when its options sit outside
the form. Progression needs a multiline field. Both settings use
[preference-sheet](ui.md#preference-sheet), sheet-heading and preference-save.
The [choice sheet](ui.md#sheet-heading) gives Equipment the default 520 px
for coverage rows. Progression requests `data-compact` for 460 px lines of
notes. The common 94vw cap keeps both at 366.6 px on a 390 px phone.
The setup meter counts positions once. Alternatives identify the exact
Workout and prescription. The inventory in Discover compares all setups.

Use [confirmation](ui.md#confirmation) to end a Run. For restart,
[restart-options](ui.md#restart-options) submits the selected named button
and any checked reminder defaults. Native-save locks both choices after
the browser takes the chosen value into the form data. Cancel stays a link.

Run `UPDATE_UI_SCREENSHOTS=0 uv run --locked pytest -q e2e/test_program_controls.py`.
At 390 and 1280 px in both themes, the test changes each named source
once in a temporary loader or Tailwind build. Baseline and restored pages
lack the markers and dotted outlines. The skip link retains its label,
width, font, outline and color. All paths use synthetic records in the
running app. No gallery examples count toward these comparisons.

| Temporary change | Observed consumers |
| --- | --- |
| Mark Run labels and pause control | Dashboard, Current, Program, paused nested Workout and ready catalog copy |
| Mark Follow and placement titles | Retained Program, Run history and nested Workout. Regular, Supplementary and archived rows, including the response and reopened list |
| Mark setting labels, sheet heading and save | Three launchers and the Equipment and Progression dialogs. Recovery uses the separate input-dialog probe |
| Mark setup selection and inventory | Equipment, filtered direct and fetched previews, and Discover filters for inventory |
| Outline cover, counts and story | Program and Workout covers and totals, description and Workout notes |
| Change compact choice sheet width to 320 px | Progression narrows at both widths. Equipment retains its original width. |
| Increase [plan-link](ui.md#plan-link) type from 15 to 23 px | Program and Workout details, creation and next targets, Assign days and Edit week, both template launchers, [Add alternative](../app/frontend/static/workout-draft.js#L458) in populated standalone and nested Workout drafts, placement editing, last Session details, history, training instructions and demonstration links, and direct and fetched Exercise previews. Compact variants change from 14 to 22 px. |
| Outline badges and assignment close | Program and Workout details, next targets and assignment |
| Outline Run actions | Run history, completion, Remove from Program, archive a standalone or placed Workout and archive a private Exercise. Cancel returns focus to the opener in each Workout and Exercise confirmation. |

To rehearse a copy, point the Workout import of follow_personal at the
unchanged template in the temporary loader. Only that cover should miss
the Follow marker. The registry rehearsal in `tests/test_ui_check.py`
also rejects a copied cover selector or an added parent override.

## Workout details and next targets

Start with [routine-cover](ui.md#routine-cover) for a personal Workout.
The Library source has assignment and publication actions. A Program
placement can save a new copy, review its source or leave the Program.
Both compose the same order, option, settings and prescription controls.

| Journey | Owners and boundaries |
| --- | --- |
| Review the plan | [Routine option](ui.md#routine-option) pairs an Exercise link with targets, actions, reviewed guidance and previous efforts. Move a whole position, then restore focus only if the person stayed on a move control. [Workout anatomy](ui.md#workout-anatomy) distinguishes preferred choices from a template’s full set. |
| Add one Exercise | [Exercise search](ui.md#exercise-search) supplies the result template. [Exercise match](ui.md#exercise-match) fills it with text and binds the returned identity. The draft picker stages several choices before acceptance. Here a single choice immediately reveals applicable fields. The private editor covers both entry points. |
| Review a change | [Source version](ui.md#source-version) compares two complete prescriptions. Exercise labels, private tags, reviewed details and compact strength targets also serve planning, training, history, publication or Progress. Only explicit adoption replaces the placement. |
| Inspect next targets | [Next targets](ui.md#next-targets) supplies the same form to direct navigation and the fetched dialog. A review needs the previous effort, measurement fields, per-option validation, a comparison and a separate confirmation. A single-value dialog cannot express this interaction. Save with the reviewed revision. |
| Save once | Use data-save-once on native submit buttons and feedback with kind saving inside the form. It announces the pending state without changing the action name. Fetched review uses setSaving after collecting the submitter. Movement keeps its focused direction button enabled for the return journey. |

Run `UPDATE_UI_SCREENSHOTS=0 uv run --locked pytest -q e2e/test_workout_details.py`.
At 390 and 1280 px in both themes the test adds visible stars in a temporary
template loader and dotted outlines in a disposable Tailwind build. Compare
the Library source, its Supplementary copy, source review, personal settings,
direct and fetched previews, a template, Active and Finished Sessions and
Progress. Search buttons appear after typing. Check both the returned form
and its rendered confirmation. The shared field spacing change from 10 to
22 px reaches direct and fetched target inputs. Review density keeps 12 px
at the sides for the narrow columns. Set the shared field background to
magenta and check Edit Workout and Suggested schedule. Both use
`data-aligned` for regular text under bold labels and a 44 px minimum
height across mixed controls. Fitted selects have a fixed height that
would prevent notes from growing. My schedule uses the 46 px schedule
variant of the shared field. Main navigation must keep its text, font,
color, outline and width. Repeat with the original loader and CSS.
These are production routes with synthetic records and no gallery examples.
To rehearse a copied renderer, have only the placement import an unmodified
copy of the search template. Its result must fail the match marker comparison.

## Dashboard and Current

Start with [training-suggestions](ui.md#training-suggestions). Current supplies
Library navigation and requests a grid. Dashboard uses a stack beside the
weekly goal, activity, Discover and recent history. A collection tile lacks
the Run controls, scheduled day, rotation and independent starts of a
[training card](ui.md#training-card). Keep these together through
`home/_training.html` and `home/_choices.html`.

| Shared purpose | Production uses |
| --- | --- |
| Create | Training counts and the Library Current heading use one disclosure. Its three original links move to the sheet when scripting is available. |
| Resume | The active cover and shell share elapsed time. The same action also serves suggested Workouts and the blocked pause or archive dialog. The shell serves Library, Discover, Sessions, Progress and detail pages. Editors and active training omit it. |
| Program summary | Both lists share the heading, empty choices, Run and totals, completion link, Schedule, Other Workouts and View program. A featured Program exposes the same summary through Program options. |
| Start | A lead, next or scheduled Workout and an additional Regular Workout use the same suggestion. Only recommended rows share compact emphasis with Resume. Both covers use the taller primary action. Fetched starts release saving feedback on failure and restore keyboard focus after dismissal. |
| Suggested return | Featured and inline recommendations and the personal Workout detail use the same advisory date. |

Run `UPDATE_UI_SCREENSHOTS=0 uv run --locked pytest -q e2e/test_training_propagation.py`.
At 390 and 1280 px in light and dark themes, the test adds fourteen visible
markers in an isolated template loader. In a disposable Tailwind build,
three dotted outlines distinguish the shared cover, cover action and compact
row action. The program size in [typography](ui.md#typography) lets a
single title expand on desktop while the grid stays compact. The probe
sets all Program titles to 29 px, including the single Current result.
The [secondary action](ui.md#secondary-action) uses a compact Run variant
for icon-only Pause and Resume. Both grow from 42 to 48 px while the
labeled Program detail button keeps its size.
The test checks empty, ready, active and paused plans, including
expanded choices and dialogs, and repeats after restoring both sources.
Main navigation and secondary starts keep their baseline. These are
production routes with synthetic accounts and no local gallery examples.
To rehearse a copy, import an unchanged copy of Resume only in the Workout
row. The row marker comparison must fail even with unchanged styles.
Run `test_retry_training_start` for busy feedback and focus on retry.

## Schedules and visits

Use [Personal schedule](ui.md#personal-schedule) for a Program’s Regular
weekday assignments. [Reminder fields](ui.md#reminder-fields) belong to
one Supplementary placement. Its publication advice shares the cadence
and weekday options, while the first date and Program scope stay private.
The field and action variants in base.css leave room for date controls
and wrapping actions in narrow sheets. Both private forms call
[schedule-save](ui.md#schedule-save). The reset decision needs a named
submitter, so it uses the reset variant of [confirmation](ui.md#confirmation).

Run `UPDATE_UI_SCREENSHOTS=0 uv run --locked pytest -q e2e/test_schedule_propagation.py e2e/test_dashboard_visit.py e2e/test_program_controls.py::test_program_propagation`.
Compare the baseline, changed sources and restoration at 390 and 1280 px
in both themes. These use production routes with synthetic accounts and
no gallery examples.

| Disposable change | Expected and observed uses |
| --- | --- |
| Mark the finish time in the day variant of [history-link](ui.md#history-link) and change shared photo width and row gap | The completed Dashboard day alone shows the time marker. Today and Recent Sessions both move from 46/9 to 40/7 px on phones and from 72/14 to 64/18 px on desktop, then revert. |
| Mark day names and the private Save label | Dashboard, Current and Program details share all seven days. My schedule shares Save. The suggested schedule keeps its separate action. |
| Mark the choice hint | Create on Dashboard and Current, Dashboard day links, Program runs and the due and upcoming reminder menus. |
| Mark the row, disclosure counts and dialog description | Due, upcoming and manual entries on both lists. Menus and My schedule move the original controls into the dialog. Manual entries open the placement directly. |
| Mark summaries, cadence labels and weekday choices | My schedule and Suggested schedule, including all seven choices after changing frequency. The confirmation heading also changes on reset and the existing archive, removal and Run decisions. |
| Add dotted outlines at the field, primary action, compact start, weekday, description, action row, reset link and options owners | Assigned weekdays, private reminder fields, deferral date, visit picker and their actions change. Check the manual edit link and all three start states. Main navigation and the suggested frequency and Save controls keep their baseline. |
| Outline the defer form and change the training title hover outline | The form appears for a due placement. On Dashboard and Current, hovering the Program header, Regular suggestion and all three reminder states shows the same 12 px dotted outline during the edit. |
| Mark the shared Regular name, Before, After, Omit, Start visit, order and next Workout | Dashboard, Current and Workout details, including no-script pairing on both lists and the handoff on the report and both lists. Change the generated Program separator to a star and the preview arrow to a double arrow. Omit and restore an item to recompute the order. |

A regular start alone cannot express the ordering or individual destinations
of a visit. [Visit order](ui.md#visit-order) supplies both radio and native
select choices. [Visit handoff](ui.md#visit-handoff) appears before the
[report grid](ui.md#report-grid). The grid opening shared the former handoff
range, so its layout is registered independently of the remaining report content.

Run `test_reminder_open_before_enhancement` with the schedule script delayed
to check that Reset stays unavailable until confirmation is ready. Cancel
keeps the in-progress edits and sends no request. Without scripting, the
warning appears alongside the native Reset button. Use `data-training-start`
on intercepted starts so the error sheet restores focus and permits retry.
Run `test_dashboard_visit` for the reminder, visit planner and handoff.

In the ownership fixtures a second
`previewVisit` or a local `.reminder-sheet .input-field` rule must fail.

## Sessions and Finished Session reports

Start with [history filters](ui.md#history-filters) for a local search over
rendered attempts. Library’s GET search cannot restore a local reveal limit.
[History behavior](ui.md#history-behavior) matches the saved browser entry
to the account. It restores the filter, query and count before focusing
the selected attempt without scrolling. Without scripts, every month and
attempt is already present.

Follow [history link](ui.md#history-link) from the five template callers
below. Select the spacing and date variant on the row. Keep the cover,
gap and name at their shared sources.

| Caller | Check in Chromium |
| --- | --- |
| sessions/_history | The full searchable row distinguishes Resume and completed attempts. |
| home/_recent | Compact recent results retain the top divider. |
| home/_week | Open Today to see a local finish time and a link for that attempt. |
| progress/_history | Change the chart measure twice on Exercises, Workouts and Programs. Open Session history after each swap. Selecting an Exercise or Workout point also copies its row into the in-page attempt details. |
| progress/_focused | Select a period in Overview or a training week in Programs. The date describes the link. |

The Progress sheet lists attempts. Its link and the in-page details link
open the same [report](ui.md#report-frame) at the session address.
Back returns to the selected attempt. [Next targets](ui.md#target-review)
opens a separate sheet from the report. The completion view uses
[finish navigation](ui.md#finish-navigation) and Done. Reopening the report
uses the shared collection heading and contextual return link.

Use [report sets](ui.md#report-sets) for strength sides and holds.
[Saved measurements](ui.md#saved-measurements) keeps editable Cardio, legacy
read-only Cardio and finished occurrences together. Only editable results
need destinations for live updates. Pass the saved units through unchanged.
[Confirmation](ui.md#confirmation) with `delete_finished=true` gives Cancel
initial focus and submits the required intent with the shared save guard.

Run `UPDATE_UI_SCREENSHOTS=0 uv run --locked pytest -q e2e/test_session_history.py e2e/test_cardio_exercise_progress.py::test_saved_result_propagation e2e/test_ui_regressions.py::test_ui_screenshots_finish`.
Use both themes at 390 and 1280 px. These checks use production routes
with synthetic attempts and no gallery examples.

- Mark the Workout name once in the row and add a magenta inset shadow
  to the visible row rule in a disposable build. Check all rows above,
  including the returned HTML and inserted results. Dashboard’s View all
  and the chart history entries keep their text, destinations and shadow.
- Mark the confirmation heading as in the Program and schedule probes.
  Delete session gains the marker. The report values stay unchanged.
- Mark the measurement, target, recorded result, total label and record
  summary once each in the loader. Check both Active Session variants,
  the three Finished Session occurrences and the corresponding chart
  point name and tooltip. The Workout heading stays unchanged.

Repeat after restoring the loader and styles. To rehearse a copied row,
point only the focused period include to an unchanged copy in the temporary
loader. The focused result must fail the name check even with identical CSS.

## Progress filters and calendar

Follow [Progress header](ui.md#progress-header) to the collection title,
tabs and period switch. The period variant keeps four destinations above
the results and leaves room for the separate range control. The header
loads [navigation](ui.md#progress-navigation) once. A direct URL and an
HTMX GET render the same response fragment for the chosen tab. Only
`#progress-view` changes. Keep history snapshots disabled for these
requests. The Back and Forward paths reload the server selection.

| Production fragment | Shared controls and state |
| --- | --- |
| [Overview](ui.md#overview-response) | Frequency and measure, local calendar, empty period and focused sessions |
| [Programs](ui.md#programs-response) | Program picker, Run scope, weekly results and focused sessions |
| [Workouts](ui.md#workouts-response) | Workout picker with placement context and attempt results |
| [Exercises](ui.md#exercises-response) | Search results, Exercise picker and Program and Workout scope |

[Progress filters](ui.md#progress-filters) owns the GET form, return
destination and native fallback. [Custom dates](ui.md#custom-dates) supplies
both date fields to the native form and required pair to the separate
[range dialog](ui.md#custom-range). A one-value dialog cannot express this
pair. Use the embedded [sheet heading](ui.md#sheet-heading) to avoid a
nested form in a picker. The draft picker stages additions. The Progress
picker applies one history subject immediately. A failure restores the
applied values and keeps the existing chart available for retry.

Run `UPDATE_UI_SCREENSHOTS=0 uv run --locked pytest -q e2e/test_progress_propagation.py e2e/test_progress_visuals.py`.
At 390 and 1280 px in both themes, compare the baseline, edits in an
isolated Jinja loader and the restored sources. These are four production
views. The gallery separately offers two synthetic states each for date
fields, the switch and scope field.

- In `progress/_controls_script.html` change Apply range to Apply dates.
  In `progress/_controls.html` change From to Starts on. Each full page
  and both HTMX responses carry the action once and the date label twice.
  Open the dialog after loading one year, applying 3–9 January 2000 and
  switching to four weeks. Check the applied dates, Escape and focus.
  The Progress heading screenshot stays identical for each selection.
- Underline switch labels once. Period and grouping or measure labels
  change together. Mark the empty heading on all four tabs. Change Choose
  to Pick in all three subject dialogs and Filter to Scope on phones
  for Programs and Exercises. The desktop toggle stays hidden.
- Mark the selected period heading in `progress/_focused.html`. Both
  Overview and Programs show it. Restore the loader and check each
  original label and heading again.

The ownership rehearsal rejects a copied date dialog inside a response,
a local field mask and duplicate filter behavior. For a manual negative
check, point only one fragment at an unchanged copy in the temporary
loader. Its response must fail the Apply dates comparison.

## Progress charts and attempts

Start with [metric card](ui.md#metric-card). It can select a measure,
jump to details or display a read-only total. The [period plot](ui.md#period-plot)
groups results into bars, including empty intervals. The
[attempt plot](ui.md#attempt-plot) draws a line through contiguous
measurements and leaves gaps. Both use the same scale guides, selection
target, tooltip and [legend](ui.md#plot-hint). Pass coordinates, ordered
samples and tick labels from the selected series. The templates bound
plot width and derive hit areas from the number of samples.

| Production view | Card callers | Chart and table path |
| --- | --- | --- |
| Overview | Overview cards in the training and optional Cardio sections | Frequency and its table link to the same filtered period. |
| Programs | Plan totals and More totals | Weekly bars and training weeks link to contributing sessions. |
| Workouts | Plan totals and More totals | Attempt points and prescription diamonds link to Workout rows. |
| Exercises | Exercise summary for strength, holds or Cardio | Dots and record stars link to recorded sets or efforts. |

The [attempt renderer](ui.md#attempt-selection) copies saved result nodes
from the table and links from the history dialog. Without JavaScript the
same fragment reaches the actual row. The [record amount](ui.md#record-amount)
shows the improvement on the individual effort and in highlights.
The [comparison tag](ui.md#comparison-tag) compares performance with
the preceding attempt on Workout details and Finished Sessions.
An eligible hold review links to the existing confirmation journey.

Run `UPDATE_UI_SCREENSHOTS=0 uv run --locked pytest -q e2e/test_progress_propagation.py e2e/test_progress_visuals.py e2e/test_ui_regressions.py::test_ui_screenshots e2e/test_ui_regressions.py::test_ui_screenshots_training`.
The propagation probe uses four production views with synthetic data,
no gallery examples and a temporary Jinja loader. At 390 and 1280 px in
both themes it compares each initial one-year response and the returned
and inserted four-week and three-month fragments. For read-only Overview
cards, keep an empty custom range and change the interval from Day to
Week to Month so all three responses retain the empty state.

- Underline and prefix the label once in `metric_card`. Every card,
  including expanded totals, takes the change. The Progress heading
  screenshot stays identical. The Exercise point and row show 62 kg.
  On the other views, 682 kg in the latest week or attempt contributes
  to 1,162 kg overall. Follow the table toggle both ways and compare the
  row link with the session or period selected by the chart.
- Repeat the label edit for timed holds (35 seconds), bodyweight
  results (5.5 kg added) and Cardio (1.25 km). Check the same distance
  in Overview alongside 10 min and 85 kcal. In the empty range, all
  four Overview cards retain zero values and have no buttons.
- In a separate pass, thicken the guides, mark tick labels, switch
  Select to Choose in the legend and mark the chart links and record
  improvements. History values change on the three subject views and
  the attempt result changes for Exercise and Workout. Mark comparison
  tags on the Workout and report while leaving their headings alone.
- Restore the loader and repeat. The ownership fixtures reject a copied
  card in plan totals, a local card padding rule and a second attempt
  renderer. For a live negative check, use a pristine copy of the card
  for just one caller. Its returned fragment must fail the marker check.

## Active Session entry and navigation

Start from [start-request](ui.md#start-request) for Workout and visit POSTs.
Keep the native destination. [Start conflict](ui.md#start-conflict) renders
the same attempts for a direct response and the fetched sheet. Its Resume
variant includes the Workout name because older accounts can have more than
one attempt. An availability guard protects changes to a plan.

[Training frame](ui.md#training-frame) positions the sticky header, logger
and queue. [Training heading](ui.md#training-heading) handles Close in the
regular and scrollable Exercise dialogs. The latter use autofocus and
delegated dismissal because switching replaces the contents of a card.
The account switch has a training row variant for the options icon and
color sample. Keep the two independent preference forms.

Use [Exercise choices](ui.md#exercise-choices) for prescribed alternatives.
The catalog picker searches outside the prescription. Use [queue row](ui.md#queue-row)
for live jump links, badges and permitted moves. The same list moves into
the dialog. [Order save](ui.md#order-save) serializes moves and restores the
last accepted order on rejection.

Run `UPDATE_UI_SCREENSHOTS=0 uv run --locked pytest -q e2e/test_active_navigation.py e2e/test_training_propagation.py`.
At 390 and 1280 px in both themes the production journeys use synthetic
accounts with no gallery examples. Compare baseline, isolated edits and
restoration. Each shared design gets one change in the temporary build.

| Change | Expected and observed uses |
| --- | --- |
| Mark sheet Close, conflict heading and Resume | Loading, next targets, failed start and fetched conflict share sheet Close. The direct 409 and fetched conflict show the same marked heading and named Resume. The Dashboard return stays on the page. The same Resume edit in test_training_propagation covers the shell, cover, suggestions and guard. |
| Outline the header control variant in base.css | Minimize and options gain a dotted outline, then lose it. The Workout title and Finish retain their text, color, size and outline. |
| Mark training Close and the option title | Switch, instructions, options, preferences, discard, Finish, saved result and order share Close. The four dialog launchers share a title. The theme sample changes separately. |
| Mark the option dose, art, target, instructions and source | Both pending and switch forms show two changed doses and pictures. The replacement shows the selected target, illustration, source and guide. |
| Mark the generated link title in active-session.js | All three rows change in the desktop sidebar and at both widths in jump and reorder modes. Only unfinished neighbors allow moves. |

`test_training_frame_cannot_add_controls` rejects a button inserted in the
layout. `test_workout_renderer_cannot_be_duplicated` rejects a copied queue
or start renderer. Compare the restored production view with the unchanged
training and Finish screenshots.

## Session Set controls

Start with [set fields](ui.md#set-fields) for the paired load and count.
[Effort stepper](ui.md#effort-stepper) uses the centered effort density
of the native input. It fits two adjustment buttons and a legible value
in half a phone row. The planning field has no such buttons. Use the
saved weight increment for kg and one unit for reps or seconds. Keep
the previous result and the target outside the editable value.

[Log](ui.md#set-save) and [corrections](ui.md#correction-dialog) share
the same save handler. The dock uses the primary action’s Log variant to
fill space beside Order. Correction actions span the dialog. Keep the
[private rating](ui.md#discomfort) independent of result retries. Use
[rest actions](ui.md#rest-actions) for time between efforts and the hold
timer for time under load.

Run `UPDATE_UI_SCREENSHOTS=0 uv run --locked pytest -q e2e/test_set_controls.py e2e/test_focused_training.py e2e/test_ui_regressions.py::test_ui_screenshots_training`.
The production journey uses synthetic data and zero gallery examples.
At 390 and 1280 px in both themes compare the original, disposable edits
and restored sources. The Order screenshot stays identical.

| Single edit | Expected and observed uses |
| --- | --- |
| Prefix the stepper label in _sets.html | Weight and Reps on both sides, Weight and Seconds for the hold, then each cloned correction. Increase weight in the dialog and cancel. |
| Mark Notes & discomfort | Both sides and the hold, including their corrections. More details in Rowing stays unchanged. |
| Mark No rating | Both sides, hold and Cardio in entry and correction, then each Exercise review. |
| Change saved to recorded in lastResultText | All four accepted efforts in the last-result bar. |
| Mark the result line beside the pen icon | The two side buttons, one hold and one Cardio result created on opening review. |

Restore the loader and script and repeat the same interactions.
`test_set_stepper_rejects_local_field_override` checks a local padding rule.
The training frame and renderer rehearsals also reject copied controls.
See [Effort timers](#effort-timers) for holds and Cardio. See [review and Finish](#review-and-end-an-attempt) for the final decisions.

## Effort timers

Use [effort-timer](ui.md#effort-timer) for work under load and Cardio.
The [session clock](ui.md#attempt-clock) tracks elapsed time independently.
Pass a set and preparation seconds for a countdown with side identity and
overtime. Pass a Cardio time target or no target for a stopwatch. Only a
running Cardio effort can record its duration directly from Finish.

Reuse native primary and secondary actions for the controls. Timer actions
need room to wrap beside the clock. [Cardio fields](ui.md#cardio-fields)
use the shared input with Cardio density and centered duration segments.
Ordinary number fields cannot validate hours and minutes separately.
Use compact-status feedback for the neutral, local timer messages. Hold
uses the set status so logging and timer errors have one destination.
[Correction](ui.md#correction-dialog) uses the same fields and focuses
Retry changes after a failed request. [Refresh session](ui.md#timer-refresh)
appears when the running choice has no matching controls in this tab.

Run `UPDATE_UI_SCREENSHOTS=0 uv run --locked pytest -q e2e/test_effort_timers.py e2e/test_hold_progress.py e2e/test_hold_timer.py e2e/test_cardio_session.py e2e/test_exercise_alternatives.py`.
Use the production journeys with synthetic accounts and no gallery examples.
At 390 and 1280 px in both themes, compare the original sources, disposable
template loader, script and Tailwind build, then restored sources.

| Single source edit | Expected and observed result |
| --- | --- |
| Mark the clock beside the digits in effort_timer | Both Side Plank sides and Rowing gain the star. The targets remain 30 and 120 seconds. |
| Prefix the live value in updateClocks | Both stopped holds and the stopped Cardio clock gain the prefix. |
| Add an inset marker to timer actions | Start, Pause, Resume and Stop change on all three efforts. Keyboard focus follows the available action. Order retains its original screenshot. |
| Enlarge compact-status from 14 to 20 px | An interrupted Start, an interrupted Finish and a zero duration each show the larger message. Keep training returns to the timer. |
| Mark the Duration legend and More details separately | Both the active entry and cloned correction change. A separate inset mark on Cardio density reaches the duration, distance, optional fields and notes. |
| Prefix the term and append ★ after `{{ row.display }}` in measurement | The live two-minute result, corrected three minutes and reloaded result show marked labels and values, including 500 m. Warmup stays unchanged. Run `test_saved_result_propagation` for the same suffix on legacy results, finished efforts and their targets. |
| Widen the gap in training-disclosure from 4 to 13 px | Both Review resistance and the unfinished list in Finish change. Notes & discomfort stays at 8 px. |

Restoration removes the marks and restores both sizes. For a negative
check, give only Hold a pristine copy of the timer in the disposable loader.
Its first changed clock must fail. The ownership fixtures reject a second
clock, refresh or result renderer and a Cardio field padding override.

## Review and end an attempt

Use [review totals](ui.md#review-totals) for both All exercises logged and
Finish. [Review values](ui.md#review-values) reads accepted results, updates
both totals and counts saved results for Finish and discard. Keep the
[unfinished list](ui.md#skipped-efforts) and draft warning visible on early
review. [Session notes](ui.md#session-notes) uses one multiline field across
Workout options and Finish. Done dismisses it without submitting.

[Training decision](ui.md#training-decision) pairs Keep training with Finish
or discard. The ordinary confirmation submits its own form and cancels via
the dialog method. Here dismissal must work outside a form too. Finish uses
the header form so it can also submit a reviewed timer decision. Discard
uses the shared destructive action inside the attempt’s own POST form.
Keep [timer decision](ui.md#timer-decision) separate for the third choice,
recording elapsed Cardio time. The [report](ui.md#report-grid) and
[visit handoff](ui.md#visit-handoff) read the saved outcome.

Run `UPDATE_UI_SCREENSHOTS=0 uv run --locked pytest -q e2e/test_training_review.py e2e/test_ui_regressions.py::test_ui_screenshots_finish`.
The rehearsal uses production paths with synthetic records and zero gallery
examples. At 390 and 1280 px in both themes compare the original build,
the temporary template loader, script and Tailwind build, then restored
sources. Order keeps the same screenshot throughout.

| Single source edit | Expected and observed result |
| --- | --- |
| Mark Duration in review_totals | Early Finish, All exercises logged and completed Finish show the star. The last two show 80 kg. |
| Mark the logged entry template | The cloned Goblet Squat button gains the mark. Escape returns focus after inspecting 10 kg × 8. Jump from Order, then Back to review focuses the summary and rebuilds the marked button. |
| Prefix the Session notes label | Workout notes and both Finish openings change. The edited draft survives cancellation. |
| Append a mark to the saved count in refreshTotals | Early Finish shows zero results. Discard and completed Finish show one. |
| Prefix Keep training and outline the action row separately | Both Finish states and discard show both marks. Keyboard dismissal restores focus to the header, dock or options. |

Restoration removes all marks. To rehearse a copy, import a pristine copy
of training_decision only in _options.html in the temporary loader. The
discard text check must fail even when the outline still applies.

## Ask for one value

Use [input-dialog](ui.md#input-dialog) for a single typed value with a
native POST. Give the dialog and field distinct, unique identifiers. Open
it with `showModal()` from a button outside the dialog. Keep the dialog
outside other forms. The heading handles Close independently of validation.
The field accepts text by default or a bounded whole number. Pass the
Program return preview through the named recovery option only.

Keep the rules for a private selector together in one stylesheet. Change
[the shared rule](../app/frontend/create.css#L83) for all callers.
Run `test_shared_input_dialog_change` in `e2e/test_ui_regressions.py`
and `test_input_dialog_examples` in `e2e/test_ui_gallery.py` to compare
production and synthetic callers separately. The tests rebuild in a
temporary directory, serve the changed CSS and restore the original.
The [inventory](ui.md#input-dialog) links the production call and gallery.

## Reproduce the inventory

From the repository root, run the following commands. Generation reads the
registry and working tree without importing the application or opening a database.

```sh
python3 scripts/ui_index.py > docs/ui.md
make check-ui
uv run --locked pytest -q tests/test_ui_index.py tests/test_ui_check.py
git diff -- docs/ui.toml docs/ui.md
```

The tests regenerate twice and compare the checked-in output, reconcile
every source line and follow the generated links. Direct consumer links
show each matching line, including repeated calls within one file. Follow
`Referenced by` links through macro imports, includes, inheritance, script
loads and stylesheet imports to reach an entry point. The current inventory
has 46 templates named in Python responses. Following their references
reaches 178 templates and 21 scripts. The CSS entry point reaches 13 other
stylesheets. The [ledger](ui.md#source-ledger) maps all 213 authored files
to 1,679 ranges and 669 current owners.

### Reconcile the original records

[The first index](https://github.com/chanpa/chan-flex/blob/c4bc065/docs/ui.toml)
listed 800 unowned ranges and eight registered ranges.
[The reviewed inventory](https://github.com/chanpa/chan-flex/blob/14bed35/docs/ui.toml)
split ranges by selector purpose and registered primary disclosures.
It contained 919 unowned ranges and nine registered ranges across the
same 164 files. All five original component IDs remain. The gallery and
verification changes left those counts unchanged.

Each link below opens the integrated change. Compare its `docs/ui.toml`
diff with the preceding ledger. Decreases and increases are net changes
per issue, including range splits, partial replacements and reassignment
to a later issue. For instance, #455 registered the shared heading and
split surrounding work across five issues. Every remaining range had to
match unchanged original lines in order until it was replaced or deleted.

| Change | Fewer ranges by issue | More ranges by issue | Unowned after | Owners |
| --- | --- | --- | ---: | ---: |
| [#424](https://github.com/chanpa/chan-flex/commit/9933b684860c68e224cf38cc38f3c8f51b20bc70) | #424 × 21 | — | 898 | 13 |
| [#425](https://github.com/chanpa/chan-flex/commit/0b41a967737bf01a72899c65448d0399f75b8f7c) | #425 × 12, #434 × 1, #435 × 1, #436 × 1 | — | 883 | 30 |
| [#426](https://github.com/chanpa/chan-flex/commit/817f19b7c93e5bc7f97f8ab56104688251a7cfe0) | #426 × 17 | #432 × 1, #434 × 9, #435 × 3 | 879 | 36 |
| [#427](https://github.com/chanpa/chan-flex/commit/b9146b91e03b610d5c4b4296feba2a87d1346c37) | #427 × 2 | — | 877 | 38 |
| [#428](https://github.com/chanpa/chan-flex/commit/36514612314eadf00d362c623aba648c78ad41ff) | #428 × 47 | #430 × 1 | 831 | 60 |
| [#455](https://github.com/chanpa/chan-flex/commit/3d45366c091662b5aa83ade6bdc47a1d7c5943e5) | — | #429 × 4, #430 × 4, #436 × 1, #437 × 1, #440 × 1 | 842 | 63 |
| [#429](https://github.com/chanpa/chan-flex/commit/5eb19633c0e5e8c893cb18a9af0e74c5cbcbb5f9) | #429 × 87, #430 × 4, #431 × 2, #441 × 1 | — | 748 | 102 |
| [#430](https://github.com/chanpa/chan-flex/commit/ea0209cfb42a25b4528700ac5402388edae08b5d) | #430 × 50, #431 × 2, #436 × 4, #437 × 5 | #432 × 1, #443 × 1 | 689 | 133 |
| [#431](https://github.com/chanpa/chan-flex/commit/1b1e2136f93aa0b78b150523800b91f8501d35bd) | #431 × 35 | — | 654 | 166 |
| [#432](https://github.com/chanpa/chan-flex/commit/1e42a9f8e67ca8e9156c73ac5502311fa7e5be2b) | #432 × 38 | #434 × 3, #435 × 3 | 622 | 183 |
| [#454](https://github.com/chanpa/chan-flex/commit/6dedbc16f5333fb6c67f18ee1b957207a4ec09e3) | #434 × 1, #439 × 1 | #435 × 1 | 621 | 189 |
| [#433](https://github.com/chanpa/chan-flex/commit/54eb2a0591c34ed9d04f71daa838a47e7f992ff1) | #433 × 29 | #434 × 2, #437 × 1 | 595 | 203 |
| [#434](https://github.com/chanpa/chan-flex/commit/4b2efdfcff22d25589d9d8804c4ee0b2f56ba52f) | #434 × 34 | #437 × 1 | 562 | 226 |
| [#435](https://github.com/chanpa/chan-flex/commit/5d5115f4e203eba45eec382bbaf2cb3e8fd006a7) | #435 × 27 | — | 535 | 240 |
| [#436](https://github.com/chanpa/chan-flex/commit/335dd1d181241e738c9ef6eca3b7176233410b5c) | #436 × 57 | #437 × 3, #439 × 1 | 482 | 275 |
| [#437](https://github.com/chanpa/chan-flex/commit/49e5b30df64b5bbb5cc72a1659a6091b9c805b39) | #437 × 77 | #439 × 5 | 410 | 330 |
| [#438](https://github.com/chanpa/chan-flex/commit/e428200217089a02e34aa1e6ed65b5a24d7bb31a) | #438 × 47, #439 × 2 | #443 × 2 | 363 | 368 |
| [#439](https://github.com/chanpa/chan-flex/commit/7ae33f32c86366e53e9df79fc8c1615b06156be4) | #439 × 57 | #440 × 3 | 309 | 403 |
| [#440](https://github.com/chanpa/chan-flex/commit/bcdf123700a5fb3c5f8aa977bfce25e30a806edc) | #440 × 35, #442 × 1, #443 × 3, #445 × 1 | — | 269 | 438 |
| [#441](https://github.com/chanpa/chan-flex/commit/5cc262b6103102136f084086d904abaddea90ef1) | #441 × 46, #442 × 2 | — | 221 | 481 |
| [#442](https://github.com/chanpa/chan-flex/commit/8e86fa0580b7965571381aa09790de8f88b982c0) | #442 × 77 | — | 144 | 545 |
| [#443](https://github.com/chanpa/chan-flex/commit/0e37bbb1f9c28135225e7f8d3195dd005855b58d) | #443 × 57 | — | 87 | 593 |
| [#444](https://github.com/chanpa/chan-flex/commit/061e8ff80bf693f8c2e625b9334975bb89acdcda) | #444 × 46, #446 × 1 | #445 × 1 | 41 | 625 |
| [#445](https://github.com/chanpa/chan-flex/commit/583f4f658f9e31c36b6e9737f12f81d3442fa90d) | #445 × 25, #446 × 2 | — | 14 | 653 |
| [#446](https://github.com/chanpa/chan-flex/commit/3cc60e79e706a338ec742f932d8e9c90aa7f9c65) | #446 × 14 | — | 0 | 669 |

Use `git log --first-parent --reverse -p 14bed35..3cc60e7 -- docs/ui.toml`
to replay each change. Compare `git diff --name-status 14bed35..HEAD -- app/frontend`
with the ledger. Of the original 164 sources, 157 remain. The 56 new sources
include 48 templates and eight scripts. Seven templates retired.

| Removed template under `app/frontend/templates` | Disposition |
| --- | --- |
| programs/_catalog_cards.html | Library and Discover share [collection tiles](#collection-results). |
| programs/_save_action.html | [Bookmark controls](#preview-navigation) serve cards and previews. |
| programs/_official_attribution.html | No caller remained. See [publication review](#publication-review) for current credit. |
| programs/_totals.html | [Program totals](ui.md#program-totals) belong to the detail presentation. |
| progress/_return_to.html and progress/_tabs.html | [Progress navigation and filters](#progress-filters-and-calendar) preserve the return link and share collection tabs. |
| progress/_attempt_script.html | [Attempt selection](ui.md#attempt-selection) in progress.js runs after replacements. |

The initial overlap review covered eight purposes. The two editor prompts
share [draft-empty](ui.md#draft-empty). Library and Discover share
[library-empty](ui.md#library-empty) while history offers a different Library
destination. [Actions](#compose-a-form) and [account fields](#compose-a-page)
share native controls and document their variants. Empty history and move
actions use [icon](ui.md#icon). See [related components](ui.md#choosing-between-related-components)
for the remaining picker, confirmation and navigation choices.

Run `uv run --locked pytest -q tests/test_ui_check.py -k 'new_control_inside or parent_cannot_mask'`
to rehearse a new native button inside an existing macro, a button created
inside an existing renderer and a parent rule changing input padding by
tag, descendant attribute or direct-child attribute.
Each disposable repository regenerates the index, runs `make check-ui BASE=HEAD`,
commits the defect and repeats the CI command with `BASE=HEAD^`.
Both checks must reject each defect at the affected source.

## Review a journey

Start from [product stories](product-spec.md), then follow the response
handler through templates, CSS and client-side updates. Compare these paths.

| Journey | Branches to inspect |
| --- | --- |
| Entry and navigation | Signed out and signed in, protected and missing pages, account and preference sheets, both themes, mobile actions and Resume |
| Library and Discover | Current, all three collections, archived, Saved and Published, no results, paging, filtered previews, bookmark return, publication and revision review |
| Planning | Empty, populated and recovered drafts, picker retry, template response and undo, embedded Exercise selection response, Program preferences, Runs, schedules and paired reminders |
| Sessions | Start conflict as page or sheet, Exercise switching, timer recovery, pending and failed writes, correction, Finish, discard, report, history filters and deletion |
| Progress | Overview, Program, Workout and Exercise full responses and HTMX partials, calendar, empty selection, point and table views, history and Back |

Inspect inline scripts, template clones, SVG, pseudo-elements, responsive
rules and generated controls. For scalar dialogs, look for native prompts
and dialog openings, including content moved from disclosures. Count
distinct production callers separately from alternate paths to one caller.
Compare the result with the dialog section in the index.

The ledger records authored sources. Generated CSS is traced through
`input_styles.css`. The two vendored scripts are libraries. Their UI hooks
live in the Progress header and Active Session order controls.
The source and asset review found no consumers for
`static/rubber.svg` or the `.home-schedule` and `.workout-settings` branches
of the plan action selector. All three are removed. The production replay
also exposed a dormant Start form and label in `programs/_run.html`.
No server or template supplies `first_workout`. Removing them retired
the last `.truncate` utility from the generated CSS. Check dynamic uses
before removing a token. The Workout Progress filter ID is assembled in
`progress/_filters.html`, and `sheetError` sets `data-sheet-error` through
the JavaScript dataset API.

Line coverage cannot judge whether a label describes the right purpose,
whether two designs are duplicates, or whether a same-size edit changed
behavior. Review those decisions and run the [focused journeys](testing.md#focused-checks).

## Preview registered components

Run `make gallery` and open [the gallery](http://127.0.0.1:8023/).
Search by purpose or follow a Local gallery link in the index.
Bookmark [a component](http://127.0.0.1:8023/#rest-preview) by its ID.
Source, test and index links point to GitHub on main. The live preview
uses this checkout. Restart after editing templates or the registry.
For CSS changes run `make css` and reload. Stop with Ctrl+C.

Select light or dark and a 390 or 1280 px frame. Scroll across the frame
if the desktop example is wider than your window. Tab from Width into the
preview to inspect focus. In picker-row, select Retry, retry the search,
choose a Workout and add it. In rest-preview, choose Validation error,
correct the number and press Escape. Compare Program and Workout in
[draft-empty](gallery/draft-empty.html). Entries without an example show
their metadata only.

To add a live example, include `gallery = ["Ready", "Disabled"]` with
appropriate state names in the component registration. Add
`docs/gallery/<id>.html` with the production call and deterministic inputs
selected by the Jinja variable `state`. Use a native element for CSS-only
controls. Import the app macro, include a real partial or call the real
JavaScript with a synthetic loader. See [picker-row](gallery/picker-row.html)
and [Program Recovery](gallery/rest-preview.html). Keep scenario data
outside the app. Never use account data, credentials or live endpoints.
The loopback server only serves the gallery and production static assets.
Sandboxed previews block outgoing connections and form writes.

Regenerate the index and run `make check-ui` to check registration and render
every state with strict Jinja variables. Run
`uv run --locked pytest -q e2e/test_ui_gallery.py` for script errors, missing
resources, keyboard and interaction checks. Add a focused journey for new
behavior. The generic render check cannot tell whether the result makes sense.
