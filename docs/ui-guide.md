# Changing the interface

Start in the [component index](ui.md). Search by what the person wants to do.
For example, “ask for one value” leads to the Recovery dialog, the fixed-choice
Equipment alternative and the existing return-date preview. Search “picker” to
compare it with accepting a search result. Search a filename for that screen’s
remaining work, or an issue number to follow the same work across screens.

## Choose an owner

1. Reuse a current component when its purpose fits. Follow its source, example
   and verification reference. Check the listed consumers before changing it.
2. Extend the owner with a named variant for a genuine difference. Keep wording,
   destinations and values as data. Avoid page-specific presentation overrides.
3. For a new purpose, including a one-off, add a stable `[component.id]` table
   in [ui.toml](ui.toml) with its first real caller. Copy the fields from a
   similar registration. Use a unique literal class or call token as
   `consumer`. Explain the closest alternative and the reason for the choice
   in review. Mark migrating or deprecated registrations with that status and
   name the replacement in `alternatives`. Avoid new uses of retired designs.

The source ledger uses inclusive line numbers under `app/frontend`.
An `@id` assigns a range to a registration. A numbered item describes
existing work for that rollout issue. It can describe an existing shared
implementation awaiting registration. Keep it in place if it works.
Split the range for a distinct purpose, preserving coverage on either side.
Move migrated lines to their owners, adjust shifted boundaries and remove
obsolete entries. Never add a new exception or cover a page with one range.
A component can own several ranges. Totals count outstanding ranges, so two
copies of the same design remain visible until both migrate.

## Reproduce the inventory

From the repository root, run the following commands. Generation reads the
registry and working tree without importing the application or opening a database.

```sh
python3 scripts/ui_index.py > docs/ui.md
uv run --locked pytest -q tests/test_ui_index.py
git diff -- docs/ui.toml docs/ui.md
```

The tests regenerate twice and compare the checked-in output, reconcile
every source line, and compare issue counts with the registry. To check a
single area independently, count matching records, for example
`grep -c '= "#432 ' docs/ui.toml` for pickers. Direct consumer links show
the first matching line per template or script. Template references also
trace literal route names, imports, inheritance and includes. Follow those
links through the shared templates to find indirect consumers.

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
live in the Progress header and Active Session order controls. The original
audit found no direct callers for `programs/_totals.html` or
`programs/_official_attribution.html`, and no reference to `static/rubber.svg`.
Check for indirect use before removing them.

Line coverage cannot judge whether a label describes the right purpose,
whether two designs are duplicates, or whether a same-size edit changed
behavior. Review those decisions and run the [focused journeys](testing.md#focused-checks).
Enforcement and the local gallery follow in #422 and #423.
