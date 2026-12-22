# Night Shift baseline

See the [updated side-by-side comparisons for #388](verified.md) with the same training history on both sides.

[Port #358](https://github.com/chanpa/chan-flex/issues/358) · [Baseline #359](https://github.com/chanpa/chan-flex/issues/359) · [Product outcomes](../product-spec.md)

[See the verification map](matrix.md) for all 54 outcomes and the post-port comparisons. The [rollback rehearsal](rollback.md) describes the schema constraint on application recovery.

## Before the port

Each Chromium strip reads left to right. The first two panels are the landing page and the Dashboard after local sign-in at `eb6db6e`. The third is the pinned reference Dashboard. The new account has no Followed Programs. The study starts signed in with simulated training. Compare layout and affordances across those states, never the counts or dates.

| Viewport | Dark | Light |
|---|---|---|
| 390 × 844 | [Phone](390-dark.webp) | [Phone](390-light.webp) |
| 1280 × 900 | [Desktop](1280-dark.webp) | [Desktop](1280-light.webp) |

- Phone shows a header menu today. Replace it with five labeled bottom destinations for thumb access. In training and editing, give that space to the next action with an exit, including above the keyboard. Desktop keeps the full-width horizontal header.
- Both widths show a gym backdrop behind signed-in content. Move photography onto monochrome covers with dark overlays and white type so surrounding text sits on a stable plain canvas. Retain the visitor hero and real Google entry point for privacy. The study has no signed-out equivalent.
- Move the count tiles into a summary. Lead with Resume or training choices, then recent activity. Put the week, trend and shortcuts alongside on desktop and stack on phones. Preserve the empty account’s planning links and access to the full activity calendar. Keep production breadcrumbs, time zone and account actions even where the study omits them.

### Reproduce the comparison

Keep `prototype/dashboard-redesign` at `c093222dcd657e37d526258b707b393af899f9d3` through merged verification. The following creates an independent copy without changing checkouts.

```sh
reference=$(mktemp -d)
git archive c093222dcd657e37d526258b707b393af899f9d3 app/frontend | tar -x -C "$reference"
printf 'file://%s/app/frontend/prototype.html?theme=light\n' "$reference"
```

Opened that copy with both `theme=light` and `theme=dark`. At each size use a fresh Chromium context, set the website’s browser preference `theme` before navigation and use the isolated `browser_app` fixture. Capture the initial viewport after fonts load at /, after Sign in with Google reaches Local, then on the reference. Reviewed all four strips. These are review images, separate from the deterministic Linux regression baselines.

Ran the following against the original application. All four passed.

- `e2e/test_application_journeys.py::test_landing_page_offers_google_sign_in` checked HTTP 200 and /auth/login.
- In `e2e/test_access_and_dashboard.py`, `test_local_sign_in_sign_out_navigation_and_theme` checked local sign-in, link order, Settings, time zone and light theme after reload, existing mobile menu and logout.
- `test_dashboard_shortcuts_and_empty_state` checked New Program, no sessions and Library access.
- `test_contextual_progress_shortcuts_and_return_navigation` checked Progress destinations and returns to Exercise, Program and Workout pages across widths and themes.

## Comparison checklist

Each owning issue supplies post-port screenshots at both sizes in both themes and extends the named suite under `e2e/test_*.py`. Rows describe pending checks against real route families in [app/routes](../../app/routes), including forms on those pages. Numbers in the second column refer to #358. All personal pages require the current account and owner checks. Shared previews require sign-in and expose only reviewed public data. Exercise every row with keyboard and touch, long names, empty or unavailable data and failed submissions where applicable.

| Owner | Outcomes | Story IDs | Entry and checks beyond the study | Evidence suite |
|---|---|---|---|---|
| #360 | 1–9 | ACCESS-01–02, NAV-01–02 | /, /auth/login, /auth/callback/google, /u/dash, /settings and logout. Check protected links, error pages, visible focus, dialog exit, saved theme, time zone and warm reload. | access_and_dashboard, application_journeys |
| #361 | 10–13, 15–16 | HOME-01, PLAN-01–02, SESSION-01 | / and /programs (Current). Resume first, deduplicate today and Next Workout, show recovery and early start, every Run including paused, Supplementary-only and empty plans. | dashboard_training |
| #362 | 5, 14 | HOME-01, PROGRESS-01–02 | / → day, session or /progress and /settings. Check local week boundaries, multiple finishes, cardio, selected date and completed today. | access_and_dashboard, progress_visuals |
| #363 | 7, 9, 16–18 | NAV-01, EX-01, PLAN-05–06, CATALOG-01 | /programs/mine, /workouts, /exercises and each collection’s /archived, /saved and /published. Check counts, empty search, legacy /exercises/mine, archive redirects and return position. | library_navigation |
| #364 | 7, 9, 19–22 | EX-01, PLAN-08, NAV-01 | /discover chooser and /discover/{programs,workouts,exercises}. Keep old /programs/discover and /workouts/discover links. Check source, feasibility, goals, equipment, tendon and activity filters, chips, paging and grid/list return. | catalog_journeys, equipment_setups |
| #365 | 7–8, 27–30 | EX-02–03 | /discover/exercises/{id} and private /exercises/{id}. Check same names, reviewed instructions, missing video, role names, retired bookmarks and cardio without anatomy. | application_journeys |
| #366 | 24–31, 41 | PLAN-04, EX-02, SESSION-01 | /discover/workouts/{id}, /workouts/{id} and Program placements. Check cover, attribution, alternatives, units, notes, strongest roles versus personal choices, 32 paths and forearms, legend and names. Check mixed and no-data cases, independent start, add, copy and Saved return. | catalog_journeys, exercise_alternatives |
| #367 | 23, 30–31 | PLAN-08–09, PLAN-11 | /discover/programs/{id}. Expand repeated Workouts, inspect revision, schedule, totals and progression. Go Back twice through nested details with expansion, names, focus and filters intact. Follow or open existing copy. | library_navigation, catalog_journeys |
| #368 | 32 | ACCESS-02, EX-03, PLAN-10–11 | Personal details → publish preview and confirmation, Discover → report. Verify author credit, private choices, rejected submissions and confidential reports with two accounts. | community_reports, workout_publication |
| #369 | 18, 31–32 | NAV-01, PLAN-09–11 | Published → update, withdraw or republish. Compare skipped revisions and verify bookmarks, unavailable listings, aggregate counts and independent adoption. | catalog_journeys, workout_publication |
| #370 | 33, 39–40 | EX-03 | /exercises/new or nested picker. Check primary muscle requirement, equipment, cardio, duplicate recovery, cancellation and private save. | application_journeys |
| #371 | 33, 37–41 | PLAN-03–04, EX-03 | /workouts/new and /workouts/{id}. Check template replacement, mixed order, undo, alternatives, sides, per-choice targets and retry. | workout_creation, exercise_alternatives |
| #372 | 33–36, 40–41 | PLAN-01–03 | /programs/new and /programs/{id}/workouts/new. Check schedule, setup, recovery and progression. Preserve draft when adding Library, Discover or nested Workouts and commit children with parent. | workout_creation |
| #373 | 12, 18, 34–36, 41 | PLAN-01–06, PLAN-09 | /programs/{id} and /programs/{id}/workouts/{id}. Pause, resume, stop, restart, change role, remove, archive and restore without mutating sources or prior Runs. | run_journey, workout_order |
| #374 | 4, 6, 10, 42, 47–48 | SESSION-01, SESSION-05–06 | /workouts/{id}/start → /sessions/{id}. Check minimize, reload, conflicts, withdrawn source, unfinished review, finish or explicit discard. | active_session_js, application_journeys |
| #375 | 42–45, 47 | SESSION-02–04, SESSION-07 | Active Session → choose, order, log or edit set. Check locked choices, previous values, zero, notes, discomfort, rest, retries and stale saves. | active_session_js, workout_order |
| #376 | 45, 47 | SESSION-10 | Active Session → sets/{id}/timer. Check separate sides, preparation, cues, pause, overtime, reload and corrected seconds. | hold_timer |
| #377 | 46–47 | SESSION-08–09 | Active Session → cardio/{occurrence}/{action}. Check activity units, distance, pace, pause, resume and finish with pending timer. | cardio_session |
| #378 | 13, 36, 48 | PLAN-12–13, SESSION-11 | Dashboard → placement reminder or visit → /visits/{token}/start or end. Verify overdue order, upcoming, manual, deferral, before/after/omit, interruption and separate finishes. | dashboard_visit, tendon_health |
| #379 | 49–50 | HISTORY-01–03 | /sessions → /sessions/{id}. Filter by status, date, Workout, Exercise and note. Expand incomplete results, comparisons, notes and records. Confirm deletion and recomputation. | application_journeys |
| #380 | 41, 49, 54 | PLAN-04, HISTORY-02, PROGRESS-12 | Finished Session → editable Workout. Confirm or cancel future targets. Reject stale or archived changes and recheck next start and historical prescription. | progress_workout_journey |
| #381 | 14, 51–53 | PROGRESS-01–02, PROGRESS-07–09 | /progress Overview → point, row and Sessions → Back. Check local weeks, missing periods, first baseline, true records and selection. | progress_visuals, ui_regressions |
| #382 | 51–54 | PROGRESS-03–04, PROGRESS-07–12 | /progress/exercises. Check grouping, range, units, holds, cardio, incomplete data and resistance review. | hold_progress, cardio_exercise_progress |
| #383 | 51–54 | PROGRESS-05–11 | /progress/workouts and /progress/programs. Check Run boundaries, repeated attempts, metric and comparison returns. | progress_workout_journey, cardio_plan_progress |
| #384 | 1–54 | All above, PLAN-07, OPS-08 | Repeat inventory with fixtures and packaged assets. Add short phones, tablet transitions, landscape, zoom, keyboard, reduced motion, Firefox and WebKit. Check warm cache and clean build. | ui_regressions and full suite |

## Storage and compatibility checks

The reference keeps settings in memory except appearance. Production already stores the account time zone and active timer state. Keep them authoritative. The following choices fill gaps in the current models.

- #360 keeps browser key `theme` with light or dark, dark when missing, invalid or inaccessible. Apply before paint. Remember grid/list per collection in the URL or browser with grid fallback (#364). Preserve filters and return context in links and browser history.
- #362 stores a whole weekly goal on the account, 1–7 inclusive, default 4. Count Qualifying Sessions independently of this target. #375 stores the account increment as exact grams, one of 250, 500, 1000, 1250, 2000, 2500 or 5000, default 2500. Never round an existing load to that step.
- #376 stores preferred preparation (0, 3, 5 or 10 seconds, default 3) and boolean cues (default off) per account. Keep the existing per-effort override and running timer. Missing device support leaves visible controls usable.
- #371 and #372 store an optional cover index 0–5 on the owned Workout and Program respectively. Reject paths and unknown indices. Use cover 0 for unset legacy content and a plain dark field if the asset fails. Copy the resolved choice independently. Freeze shared covers at explicit publication so private edits cannot leak.
- Each owner tests old rows and new accounts on SQLite and PostgreSQL. Add nullable or server-defaulted fields so previous writers still work. Validate submissions server-side, preserve valid inputs and previous values on error, and verify isolation across accounts and persistence across reloads. Upgrade a populated database, verify defaults and edits, then run the earlier application on the expanded schema and upgrade again. Verify old writes, preferences, copies, revisions, sessions and history survive. Back up before any destructive downgrade. Keep new data during application rollback.
