# Chan Flex product specification

On main, these stories describe the website’s current capabilities. Read each row as a user goal followed by the outcomes a person can observe. The [glossary](../GLOSSARY.md) defines the training terms. A Workout is the reusable plan. A Workout Session is one attempt to perform it.

## Enter and navigate

| ID | User story | Acceptance criteria |
|---|---|---|
| ACCESS-01 | As a visitor, I want to sign in so I can reach my training plans. | Home shows a gym photo alongside Google sign-in. Successful sign-in opens my personal dashboard. Opening a protected planning page while signed out shows a login prompt. |
| ACCESS-02 | As a signed-in person, I want to sign out and keep my training private. | The visible username opens an obvious account menu containing Settings, a theme switch, and Log out. Signing out returns me to the landing page. Other users cannot open or change my Programs or Workout Sessions using their addresses. |
| NAV-01 | I want to move between training activities on my phone or desktop. | From signed-in navigation I can reach Exercises, Programs, Sessions, Progress and home. Section pages use a slash-prefixed breadcrumb as the visible section label. The visible username opens an obvious account menu containing Settings, a theme switch, and Log out. On a narrow screen I can open the navigation menu. An unavailable page gives me a way back. |
| NAV-02 | I want a readable color scheme. | The account menu provides an action-labeled theme switch between light and dark. Reloading in the same browser retains my choice. Navigation, cards, form controls and primary actions share a consistent visual style across training pages. Signed-in pages show a subdued gym backdrop around opaque cards with distinct headers and spacing between cards in both themes. |
| HOME-01 | I want to pick up training from my dashboard. | I see Program, Workout and Exercise counts. I can open my recent Program, open or start its available Workouts, create a Program or browse Exercises. Recent sessions show their status and open their details. An empty dashboard offers a way into planning. |

## Discover and contribute exercises

| ID | User story | Acceptance criteria |
|---|---|---|
| EX-01 | I want to find an Exercise suited to my equipment and training goal. | I can search the catalog by name, apply muscle, equipment and category filters, clear filters and page through results. An empty result offers a way to adjust my search or add an Exercise. |
| EX-02 | I want to understand an Exercise before adding it to a Workout. | Opening a catalog result shows its classification and equipment. Where supplied, I can read its description and instructions, see its muscle groups and roles on the anatomy view and follow its video link. |
| EX-03 | I want to contribute a movement to the shared catalog. | I can enter a name, category and equipment, add optional details and add or remove muscle assignments with primary, secondary or tertiary roles. A successful submission returns to the catalog and another user can find the Exercise. A missing name or duplicate submission shows an error. For a duplicate name my entries remain available to correct. |

## Build and retire training plans

| ID | User story | Acceptance criteria |
|---|---|---|
| PLAN-01 | I want to organize training into a personal Program. | From Programs or the dashboard I can create a named Program with an optional description and duration in weeks. Valid input opens its detail page. Invalid input shows validation feedback. I can reopen my Program from the active list. |
| PLAN-02 | I want to plan successive training days. | From my Program I can add a named Workout with optional notes. New Workouts appear in day order. Submitting a blank name leaves the Program unchanged. |
| PLAN-03 | I want to prescribe exercises in the order I will perform them. | From Workout detail I can search for and select a catalog Exercise, enter positive target sets and reps, and optionally enter nonnegative rest seconds and notes. Adding appends it to the prescription. Removing an entry preserves the order of the others and retains past Session Sets. |
| PLAN-04 | I want to see what a Workout involves and how I have performed. | Workout detail shows the ordered prescription, exercise links, sets, reps and available rest instructions, notes and progress comparisons. I can start an available Workout from this page. |
| PLAN-05 | I want to retire a Workout or a whole Program without losing my training record. | Archiving hides the plan from active planning and prevents new starts for affected Workouts. An affected Active Session blocks archiving until I finish or abandon it. Finished Sessions remain readable with their Workout names and logged sets. |
| PLAN-06 | I want to bring a retired plan back into use. | I can browse archived Programs and archived Workouts and restore them. Restoring a Program makes previously available Workouts available again. A separately archived Workout stays archived until I restore it. |

## Perform a workout

| ID | User story | Acceptance criteria |
|---|---|---|
| SESSION-01 | I want to start or resume training without duplicating my session. | Starting creates an Active Session with numbered sets from the prescription and an elapsed timer. Starting the same Workout again reopens it with saved progress. Starting another Workout, even from another Program, offers to resume the active one. Concurrent starts allow at most one new Active Session. Any pre-existing active sessions remain accessible to resolve individually. |
| SESSION-02 | I want previous performance to help me choose what to lift. | The active view presents available prior weight and rep suggestions for the exercise and set. I can use a suggestion or enter my own values. |
| SESSION-03 | I want to record a set as I complete it. | Logging marks the numbered set complete and retains entered weight in kg, completed reps and notes. Zero is distinguishable from an omitted value. Invalid negative values are rejected. Repeated clicks or retrying an accepted save leave one recorded result. |
| SESSION-04 | I want to correct a recording mistake before finishing. | Editing a logged set updates its saved values and preserves its completion time. A delayed retry of the original log preserves the correction. If Finish saved first, I see the finished result and the correction cannot change it. |
| SESSION-05 | I want to finish even if I skipped some sets. | I can confirm Finish with optional session notes. The Finished Session shows the saved notes and distinguishes completed and incomplete sets. Retrying Finish preserves the first saved notes and finish time. |
| SESSION-06 | I want to discard an attempt I will not keep. | Confirming Abandon on an Active Session discards that attempt and frees me to start another Workout if I have no remaining Active Sessions. A delayed abandon cannot erase an already finished record. |
| SESSION-07 | I want to reorder Exercises in an Active Session around my progress. | A new Active Session starts in prescribed order. When all Session Sets for an Exercise are complete, its card moves below all unfinished Exercises and becomes immovable; completed cards remain in completion order. I can drag unfinished cards among themselves, and the Active Session retains unfinished order and completion order on reload or resume. Editing a completed Session Set preserves its status and card position. Session changes do not alter the reusable Workout prescription. |

## Review training history

| ID | User story | Acceptance criteria |
|---|---|---|
| HISTORY-01 | I want to find an earlier attempt or return to an unfinished one. | Sessions lists my attempts with their status. Selecting an active attempt opens recording. Selecting a finished one opens its summary. Empty history points me to Programs. |
| HISTORY-02 | I want to understand what I accomplished in a Finished Session. | Detail shows elapsed minutes, completed sets, total reps and total kg lifted, with exercise and set details. Totals reflect recorded work. Comparisons use only earlier attempts. Removing an Exercise from the prescription or archiving the plan preserves the record. Finished sets are read-only. Exercise groups follow the saved Workout Session order: unfinished Exercises first, then completed Exercises in completion order, including when every Exercise is complete. Finished Session order cannot be changed. |
| HISTORY-03 | I want to remove a Finished Session deliberately. | Confirming deletion from its detail returns me to history. The deleted attempt disappears and its former detail address no longer opens it. |

## Review training progress

| ID | User story | Acceptance criteria |
|---|---|---|
| PROGRESS-01 | I want to see how regularly I train. | Progress opens on Overview. A year of daily activity and a weekly or monthly bar chart count my Finished Sessions with at least one completed Session Set. Two sessions on one day count twice. Empty periods show zero. The activity-scale legend shows a visible swatch for each session-count level. Only the hovered or focused date cell is emphasized; hovering the dashboard calendar link does not emphasize every cell. Archived plans contribute, deleted sessions disappear and active, abandoned and empty attempts never count. |
| PROGRESS-02 | I want my training calendar to reflect my local time. | I can choose and save a time zone from a prepopulated dropdown of IANA time zones. My current preference is selected, initially Europe/Helsinki. Local finish dates determine the day and Monday-based week. I see average sessions per week, my current streak and longest streak. An empty ongoing week does not break a streak. |
| PROGRESS-03 | I want to see how an Exercise has changed across plans. | I can search for an Exercise and narrow its history by Program and Workout. Each qualifying session contributes at most one point per metric across all occurrences of that Exercise. I can switch between maximum weight, maximum reps, best estimated 1RM and total volume. I can inspect the individual sets and open the session. Summary cards show best weight, best estimated 1RM where applicable and session count. |
| PROGRESS-04 | I want chart values to reflect recorded performance. | Use completed sets only. Sum weight in kg times reps for sets with both fields. Keep recorded zero distinct from missing data. For positive loads use the actual single or the Epley estimate weight × (1 + reps / 30) for 2–10 reps. Omit other estimates. Bodyweight exercises default to reps, show recorded extra weight when available and omit estimated 1RM. The Exercise chart shows visible scale values and the selected metric unit on its left axis. No assumed body mass. |
| PROGRESS-05 | I want to compare repeat attempts at a Workout. | Each attempt shows training volume, completed sets, total reps and duration as selectable series with session history. Flag known changes to the prescription since the preceding qualifying attempt, even if it falls outside the displayed period. New sessions retain their starting prescription through resume and editing. Unknown historical targets remain unknown. |
| PROGRESS-06 | I want to see how training develops through a Program. | For the selected Program I can compare weekly qualifying sessions, volume, completed sets and training time, and inspect contributing sessions. Archived plans remain selectable. |
| PROGRESS-07 | I want to recognise personal records. | Across my entire remaining history for each Exercise, the first available value for each of the four exercise metrics is a baseline. Only a strictly higher value earns a record. Chart markers, recent achievements and Finished Session indicators agree on the date, value and improvement. Filters never create records. |
| PROGRESS-08 | I want to compare periods and inspect the underlying data. | Each tab offers 4 weeks, 3 months by default, 6 months, 1 year, all history and custom dates. Overview summarises sessions, volume, duration and record count with changes against the preceding equivalent period where available. Never divide by zero. The activity calendar retains its year. Frequency chart date labels remain legible on long ranges. Each chart has a table alternative. Hover or focus reveals values, and tapping or selecting a point opens its session or contributing sessions, shows the selected date or range, and brings that session list into view. Unknown values show gaps. |
| PROGRESS-09 | I want to reach relevant progress from my training pages. | Signed-in desktop and mobile navigation link to Progress. The dashboard has a compact activity chart. Exercise, Workout and Program details link to the corresponding filtered tab. Finished Sessions link to each Exercise’s progress. All views and linked details respect account boundaries. Overview, Exercises, Workouts and Programs use canonical paths (`/progress`, `/progress/exercises`, `/progress/workouts`, `/progress/programs`) and share one tab strip beneath a breadcrumb that shows `/ Progress` or `/ Progress / <current tab>`; the selected tab is indicated consistently and no duplicate tab strip appears in the page content. Existing query-based tab links continue to open the corresponding view. |

## Maintaining the specification

When scoping a feature issue, identify affected story IDs and the proposed change in outcome. On its branch, update these stories before implementing a change to user-visible behavior. Keep existing IDs when refining a story and assign a new ID for a distinct goal. Merge the specification and implementation in the same PR. The specification diff against the PR base records the delta. Reviewers can see the added, changed or removed stories without maintaining a separate change log.

In the PR’s **User story validation** section, reference the affected IDs and the evidence for each changed outcome. Use Playwright for browser journeys and focused tests for rules such as concurrent starts. A story’s presence here describes expected behavior and does not certify automated coverage.

Whenever you register a story here, add one row with the same ID to the [story coverage table](story-coverage.md) in the same PR. Record existing test evidence and mark unverified outcomes as pending. Update the row when implementation or tests change its coverage.

## Operate Chan Flex

| ID | User story | Acceptance criteria |
|---|---|---|
| OPS-01 | As an operator, I want to install a tested image on a clean server and keep my data through restarts. | I supply Google credentials and storage at runtime and explicitly initialize an empty database. The site serves styles and Google sign-in through the existing proxy. A replacement container and an offline reboot preserve the installed release and saved records. |
| OPS-02 | As an operator, I want to move my existing installation to Docker without losing access or history. | I can verify the same account, Active Session with logged Session Sets and Finished Session totals before reopening traffic. Missing or empty expected storage aborts the move. The verified account anchors future upgrades. I can resume the old installation after a failed transfer without overlapping writers. |
| OPS-03 | As a maintainer, I want to release a verified image by pushing a stable version tag. | Only a trusted maintainer’s protected stable tag can publish after source and image checks pass. The release identifies the tagged commit and pullable digest. Repeated publication cannot replace a version. |
| OPS-04 | As an operator, I want to upgrade to a verified digest without losing my last write. | Only one upgrade runs at a time. Missing expected accounts block migration and acceptance. Preparation failures leave the installed release available. A checked final backup precedes migration. I can see the release identity, recovery point and outcome, with success requiring matching schema, running image and healthy service. |
| OPS-05 | As an operator, I want to recover safely from a failed upgrade and choose when to retry. | Only a compatible, healthy previous digest counts as recovered. Uncertain recovery blocks further upgrades. I can find the release identity and backup, preserve later writes and deliberately retry a failed release after a restart. |
| OPS-06 | As an operator, I want my home server to catch up automatically with verified releases. | After I opt in, outbound checks install the highest newer stable version by digest. Pauses, failures and recovery holds survive restarts. Manual and automatic deployments share immutable version records. Late builds, duplicates, changed versions and registry outages leave my running release alone. |
| OPS-07 | As a maintainer, I want to rehearse a tag push on an isolated channel before enabling updates. | The tested digest and tagged commit reach the existing address automatically. I can open my dashboard, resume the same Active Session with its logged sets and read unchanged Finished Session details and totals. |
