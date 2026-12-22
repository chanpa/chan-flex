# Night Shift comparison after the page audit

See the [updated side-by-side comparisons for #388](verified.md) with the same training history on both sides.

[Issue #386](https://github.com/chanpa/chan-flex/issues/386) extends the focused Active Session work to the [remaining pages at 9d9c191](parity-audit.md). Each row below follows that audit. See [SESSION-02](../coverage/SESSION-02.md) for recording in the focused Active Session.

Open a sheet to compare the site on the left of each pair with the [pinned study](https://github.com/chanpa/chan-flex/tree/c093222dcd657e37d526258b707b393af899f9d3/app/frontend/prototype) on the right. Chromium viewports are 390 × 844 and 1280 × 900, dark above light. Images are scaled. Some show a whole page or a scrolled section. These are implementation samples taken during #386. Shared navigation, catalog backgrounds and controls can vary across captures as changes were integrated.

The two fixtures have different names, schedules, totals, artwork and training histories. A screenshot demonstrates a selected state. See the linked story coverage for behavior, including return paths, permissions and failed saves. The sheets do not establish device, cross-browser or hosted parity.

## Navigation and discovery

| Audit row and comparison | Result and distinctions |
| --- | --- |
| [Shell and account](parity/shell-menu.webp) | The account sheet shows Saved Programs and a training summary. Time zone, Settings and logout replace study-only controls. |
| [Settings](parity/shell-preferences.webp) | One preferences form saves goal, weight step, hold countdown and cues. The separate Settings page remains available for account controls and direct links. |
| [Dashboard](parity/home-resume.webp) | Counts link to their personal collections. Resume shows elapsed time, Program or Independent and saved effort counts. |
| [Up next](parity/home-featured.webp) | The featured Workout leads with Preview, Start and workload. Estimates depend on available targets. Rest advice, completed training, alternate starts, paused and empty plans depend on account state. |
| [Week and shortcuts](parity/home-featured.webp) | The full page shows week, activity, recent results and Discover totals. The site also retains the annual calendar, account-local day links and followed plans, so the week can sit lower on phones. |
| [Current](parity/home-current.webp), [Resume](parity/catalog-current.webp), [schedule](parity/home-schedule.webp) | Short weeks and a weekday editor keep scheduling in context. Other available starts remain accessible. |
| [Personal collections](parity/catalog-mine.webp) | Programs illustrates the shared Library heading, tabs and controls. Twelve views retain search recovery and owner actions. Collections reveal more cards in batches. |
| [Discover entry](parity/catalog-discover.webp) | Discover opens Programs directly. |
| [Programs and filters](parity/catalog-filters.webp), [Workouts](parity/catalog-workouts.webp), [Exercises](parity/catalog-exercises.webp) | Draft counts use the catalog query. Empty results offer reset and Exercises can append server pages. Equipment and muscle options make filters longer. Explicit page links still work. |

Checks include linked totals and scheduling in [HOME-01](../coverage/HOME-01.md), shell and Library navigation in [NAV-01](../coverage/NAV-01.md) and catalog search, live counts and pagination in [EX-01](../coverage/EX-01.md).

## Details and previews

| Audit row and comparison | Result and distinctions |
| --- | --- |
| [Program](parity/program-plan.webp), [recovery](parity/program-rest.webp) | Edit the plan, order, roles and schedule together. Progression and preferences open separately. Rest uses Run history, equipment uses available inventory and archived Workouts expand in place. Individual prescriptions stay with each Workout. |
| [Standalone](parity/proof-standalone.webp) and [placed Workout](parity/workout-placed.webp) | Start and Progress sit on the cover. Muscle focus sits beside the desktop order when targets are available. Last session requires a qualifying finish on this Workout. Pair workouts requires eligible reminders. Neither due extras nor muscle assignments appear in the placed sample. Edit workout opens a draft for the whole order. The site keeps individual position corrections and source review. |
| [Personal Exercise](parity/exercise-reading.webp) | Progress sits with Archive or Restore. Equipment and publication details still lengthen the reading view. |
| [Exercise preview](parity/exercise-preview.webp) | Copy creates an independent private Exercise. Open or Restore uses the existing copy. A bookmark is separate. The sample compares Copy with an already owned study item. |
| [Workout preview](parity/workout-preview.webp) | Add and Progress sit by the summary. Progress opens the independent Workout for the current revision when available. Otherwise it opens the only active Library copy, offers a choice among copies or links to Workout progress when there is no copy. Start and Copy stay in the footer when available. |
| [Program preview](parity/program-sheet.webp), [direct link](parity/program-preview.webp) | Follow is prominent. The direct URL also works as a page. Attribution, setup, bookmark and applicable restoration options remain. |

See [PLAN-02](../coverage/PLAN-02.md) for whole-plan saves and stale revisions, [PLAN-04](../coverage/PLAN-04.md) for prescriptions, [PLAN-08](../coverage/PLAN-08.md) for catalog choices and [EX-02](../coverage/EX-02.md) for copy identity, private changes and withdrawal.

## Creation and drafts

| Audit row and comparison | Result and distinctions |
| --- | --- |
| [Exercise creation](parity/exercise-roles.webp) | Role buttons and labeled regions update live anatomy. The grid spells out roles and retains validation input in nested builders. |
| [Workout draft](parity/picker-workouts.webp) | Illustrated empty order and inset actions. A nested draft retains its own Keep and Cancel behavior. |
| [Add Exercise](parity/picker-pick.webp) | Library and Discover support ordered multi-selection, type filters and anatomy. Private creation stays available. Alternatives and replacements choose one position. |
| [Program draft](parity/picker-programs.webp), [Add existing](parity/picker-existing.webp) | Workouts can be selected in order across sources. The site keeps role, weekday, target and revision controls and previews rest days. |
| Templates for [Programs](parity/templates-programs.webp) and [Workouts](parity/templates-workouts.webp) | Search either source, inspect the [Program](parity/templates-programs-preview.webp) or [Workout](parity/templates-workouts-preview.webp), Replace draft or Undo. Personal templates yield independent drafts. Regular weekdays and supported interval rules transfer. Other reminder types and reminder history do not. |

See [EX-03](../coverage/EX-03.md) for live role selection and nested retries, [PLAN-01](../coverage/PLAN-01.md) and [PLAN-03](../coverage/PLAN-03.md) for ordered choices, preview return, undo and independent saves.

## Visits, history and recovery

| Audit row and comparison | Result and distinctions |
| --- | --- |
| [Reminders](parity/proof-reminders.webp) | Current shows due rows with estimates, Start and options. Upcoming and on-demand choices have separate disclosures. Pair workouts belongs to the eligible Regular Workout. |
| [Plan this visit](parity/home-visit.webp) and handoff | The planner previews order and estimated time. Placement numbers disambiguate copies. Continue, Retry and End use the remaining queue. The [earlier handoff sample](sheets/378-handoff.webp) supplements the current browser checks. |
| [Conflicting start](parity/history-conflict.webp) | A dismissible dialog offers Resume for each blocker. Direct form submission retains a full-page 409. |
| [Sessions](parity/history-list.webp), [empty account](parity/history-empty.webp) | Records, month counts and persistent search controls. Active, Finished and Standalone remain, so phone filters wrap. |
| [Finished Session](parity/history-report.webp), [finish state](parity/history-finish.webp) | Awards, prior results, next steps, Show all and Workout progress sit with results. Missing historical targets stay absent. The finish sample replays a seeded finish. A browser journey checks first Finish and Done. |
| [Next targets](parity/history-targets.webp), [confirmation](parity/history-confirmation.webp) | Review proposed values over the originating screen. Back and explicit Apply remain available. Standalone routes still support direct navigation. |

See [PLAN-12](../coverage/PLAN-12.md), [SESSION-11](../coverage/SESSION-11.md) and [SESSION-01](../coverage/SESSION-01.md) for reminder decisions, visit order, retry and blocked starts. [HISTORY-01](../coverage/HISTORY-01.md) and [HISTORY-02](../coverage/HISTORY-02.md) cover search return, records and comparisons.

## Progress

| Audit row and comparison | Result and distinctions |
| --- | --- |
| [Overview](parity/progress-overview.webp) | Range shortcuts and in-chart weekly and monthly controls put the graph before phone summaries. Daily activity remains in the calendar. |
| [Exercises](parity/progress-exercises.webp) | Thumbnail selector, compact phone filters and in-chart measures retain combined scopes, units and point details. |
| [Workouts](parity/progress-workouts.webp) | Cover picker and metric cards share the report with the graph and records. Attempt links preserve drill-down. |
| [Programs](parity/progress-programs.webp) | Program selection, Run scope, summaries and measures stay together. Records identify the qualifying attempts. |

The two seeded qualifying attempts leave sparse charts. They do not demonstrate long-series density. The site keeps full measure names and data tables. See [PROGRESS-01](../coverage/PROGRESS-01.md), [PROGRESS-03](../coverage/PROGRESS-03.md), [PROGRESS-05](../coverage/PROGRESS-05.md), [PROGRESS-06](../coverage/PROGRESS-06.md) and [PROGRESS-08](../coverage/PROGRESS-08.md) for range, selection, records and return checks.

## Production-only behavior

The rated stale or withdrawn Program report now uses the themed error layout with status 409 and a Discover recovery link. See [PLAN-08](../coverage/PLAN-08.md) for the withdrawn report test and [PLAN-11](../coverage/PLAN-11.md) for report submission. There is no matching study screen.

The [original audit](parity-audit.md#production-only-screens-and-decisions) separately covers visitor entry, authentication, error recovery, publication, reporting, restoration and adoption. Their account and revision decisions remain specific to the site. No external login or paired study equivalent was assumed.
