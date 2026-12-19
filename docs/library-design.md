# Library and Discover

[Tracking issue #291](https://github.com/chanpa/chan-flex/issues/291) records the agreed journeys. The issues below track the agreed design. Implementation follows the release order below. See [Workout copies](adr/0010-copy-workouts-into-programs.md) and [Exercise privacy](adr/0011-keep-new-exercises-private-by-default.md).

## Navigation

Dashboard · Library · Progress · Sessions · Discover

Library opens on Current with a Create menu for Program, Workout or Exercise. Programs includes archived plans through a filter. Workouts and Exercises show personal items. Offer the corresponding New action in each collection. Saved holds bookmarks and Published holds the person's listings, each filterable by content type. Discover opens on Programs with Workouts and Exercises as peers. Preserve existing links, filtered returns, mobile navigation and current-section breadcrumbs.

In #292, Library’s Create menu offers New Program. Saved and Published show Programs as their only supported type. New Exercise still creates a shared contribution, so it remains in Discover alongside the Exercise catalog. Add personal Exercise creation in #294 and Exercise bookmarks and publications in #295. Add personal Workouts in #296, publishing in #298 and Workout discovery and bookmarks in #299.

## Release order

| Key | Outcome to verify | Requires | Stories to review |
| --- | --- | --- | --- |
| [A #292](https://github.com/chanpa/chan-flex/issues/292) | Introduce Library and Discover. Preserve legacy entry points, filters and account boundaries. Expose destinations as their content becomes available. | — | ACCESS-02, NAV-01, HOME-01, PLAN-01, PLAN-05–06, PLAN-08–09, CATALOG-01 |
| [B #293](https://github.com/chanpa/chan-flex/issues/293) | Preserve Exercise identity and reviewed details in published choices, including alternatives. Resolve old name-only snapshots from verified shared content. Verify upgrades, repeat follows, renames and historical progress. | — | EX-01–03, PLAN-06, PLAN-08–11, HISTORY-02, PROGRESS-03 |
| [C #294](https://github.com/chanpa/chan-flex/issues/294) | Create, edit, archive and restore private Exercises. Preserve shared contributions and prevent private data leaking through previews, search, URLs or publication. | A, B | ACCESS-02, EX-01–03, PLAN-03, PLAN-10 |
| [D #295](https://github.com/chanpa/chan-flex/issues/295) | Publish, revise, withdraw, report and bookmark Exercises. Verify shared copies, two users with identical private names and independent adoption. | [C #294](https://github.com/chanpa/chan-flex/issues/294) | EX-01–03, CATALOG-01, PLAN-09–11 |
| [E #296](https://github.com/chanpa/chan-flex/issues/296) | Build personal Workouts and editable Program placements. Support Save to Library, alternative groups, preserved sources and reviewed updates. Preserve existing placements and prevent library duplication. | [A #292](https://github.com/chanpa/chan-flex/issues/292) | PLAN-01–06, PLAN-09, PROGRESS-05 |
| [F #297](https://github.com/chanpa/chan-flex/issues/297) | Train a personal Workout independently. Verify resume, finish, abandonment, deletion, records and progress without a Program Run. | [E #296](https://github.com/chanpa/chan-flex/issues/296) | HOME-01, SESSION-01–09, HISTORY-01–03, PROGRESS-01–11 |
| [G #298](https://github.com/chanpa/chan-flex/issues/298) | Publish Official and Community Workouts. Review every shared choice, source credit and equipment requirements. Verify report, revision, withdrawal and existing copies. | D, E | ACCESS-02, PLAN-08–11, CATALOG-01 |
| [H #299](https://github.com/chanpa/chan-flex/issues/299) | Discover, save, copy, add or directly start a published Workout. Verify all paths on mobile and desktop, including withdrawal during a session. | F, G | NAV-01, HOME-01, PLAN-02, PLAN-08–09, CATALOG-01, SESSION-01 |
| [I #300](https://github.com/chanpa/chan-flex/issues/300) | Publish the six official routines independently. Verify each can be added to an unrelated Program with its own schedule. | H, #285, #288 | PLAN-08–09, PLAN-12–13 proposed in the tendon roadmap |

Use E as a blocker for [#286](https://github.com/chanpa/chan-flex/issues/286) and I for [#290](https://github.com/chanpa/chan-flex/issues/290). Keep the Program role on the placement. Update stories first on each implementation branch and add coverage for new story IDs.

## Publication and scheduling decisions

- Keep names unique within each person’s own Exercises. Allow matching private names across people and display public author attribution for shared results. Preserve a stable identity across compatible revisions. Changes to movement or measurement create a distinct Exercise.
- Offer explicit publication of the private Exercise, substitution with a catalog movement or cancellation before sharing any containing plan. Check every alternative. An unpublished Workout can still appear as reviewed content inside a Program without a separate Workout listing.
- Keep existing reviewed snapshots usable after withdrawal. Require a live replacement before sharing a new revision that would redistribute a withdrawn Exercise or Workout.
- Keep a Standalone Session independent of all Program schedules, even if it matches a placement. Show matching Programs and offer the specific scheduled copy or independent training. Never choose between matching placements silently.
