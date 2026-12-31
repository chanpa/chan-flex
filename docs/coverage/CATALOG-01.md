# CATALOG-01

## Current browser evidence

### Integrated verification (#447)

`test_empty_collection_propagation` compares an empty Saved Programs
view with a filtered miss. Both titles change size and revert. Discover Programs
remains available in the empty collection.

### Publication review (#431)

At 390 and 1280 px in both themes, `test_publication_propagation` compares
the original, edited and restored designs. The reader opens Community results by keyboard, expands each report and
returns to the originating card with Escape. `test_publish_workout_variation_on_phone`
checks that Saved shows Unavailable on withdrawal and recovers after
republication.

### Previews and bookmarks (#430)

`test_bookmark_propagation` saves from each Discover collection by
keyboard, checks the pressed button in both sources and their fetched
and direct previews, then removes the bookmark from Saved. It repeats
the journey in both themes at both widths with a temporary icon edit
and after restoration.

`test_bookmark_round_trip` saves from each preview, reloads, removes from
a Saved preview and checks the collection, source card and reopened
preview at both widths. `test_forward_restores_current_bookmark` checks
Forward after toggles and a pending removal. `test_collection_card_propagation`
reloads withdrawn items and removes each unavailable bookmark.

### Collection results (#429)

`test_collection_card_propagation` compares a reader’s available and
withdrawn bookmarks in Grid and List. Saved Workouts and Exercises keep
the withdrawn name on an unavailable tile. Saved Programs keep a separate
unavailable row. `test_discover_source_bookmark_and_position` verifies
bookmark state after reload and removal on Program and Workout cards.

### Collection headings (#455)

`test_collection_heading_propagation` saves and publishes all three kinds
of listing. Direct previews retain Library and the item title. Each fetched
response and dialog carries the changed Library breadcrumb. The dialog
omits the section label and Escape restores card focus.
`test_library_layout_and_saved_search` checks the nested Exercise,
filtered return, selected layout and removal of the Program bookmark.

`test_discover_source_bookmark_and_position` bookmarks the last Official Program and Workout at 390 and 1280 px. It checks that the same card’s Bookmark button stays pressed after reload and is no longer pressed after removal.

`test_author_removes_legacy_bookmark` removes an older bookmark on the author’s own Workout or Exercise from the card after Back and from the open preview at 390px. Neither path shows a retry alert. The card and preview lose both bookmark actions, including after Forward, and Saved omits the listing.

Library collections (#363) — `test_library_layout_and_saved_search` opens a saved Official Program and returns to the matching result with its search, focus and list layout intact.

`test_publish_workout_variation_on_phone` checks the author sees Open your Workout pointing to the original and no Save for later or Create personal copy button. `test_create_and_inspect_private_exercise` checks Open your Exercise returns to the private source and Save Exercise is absent for the author.

`test_program_exercise_approval` opens Manage publication from Published Exercises, checks its breadcrumb, opens View listing and follows the breadcrumb back to Published Exercises.

`test_create_and_inspect_private_exercise` saves another author’s Exercise, sees Unavailable under Saved → Exercises and opens the republished listing from the same bookmark. Removing it there returns to Saved Exercises. `test_exercise_bookmark_and_filtered_return` removes a bookmark in Discover and follows the breadcrumb to the same filtered results on mobile and desktop.

`test_official_program_discovery_from_programs` checks Saved and Published are both available under Programs, opens a saved listing, removes it and follows Discover Programs from empty Saved at 390px and 1280px.

## Other evidence and remaining checks

### Publication review (#431)

`test_exercise_bookmarks_and_reports` follows a second account’s saved
Exercise through update, 404 during withdrawal and republication at the
original address. The reader’s Workout retains the older instructions.

`test_saved_programs_are_private_and_independent_of_personal_programs` checks account isolation and `test_saved_orders_each_source_by_name_then_shows_unavailable` checks unavailable bookmarks.

`test_saved_orders_each_source_by_name_then_shows_unavailable` follows the removal redirect for a withdrawn Program and checks the remaining Saved listings are unchanged.

`test_reports_and_copies_across_workout_revisions` rejects direct author saves and personal copies while allowing a reader to save and copy. `test_exercise_bookmarks_and_reports` rejects author saves through the Discover and legacy Exercise routes and checks a reader can still bookmark.

`test_saved_programs_are_private_and_independent_of_personal_programs` checks repeated saves and removes, cross-account isolation, current publication content, and independence from the personal Programs list. `test_official_program_discovery_from_programs` checks save and remove controls and return to filtered Discover at 390px and 1280px. `test_update_and_withdraw_require_current_review` sees Unavailable on Saved during withdrawal and opens the republished plan from the original saved link. `test_saved_orders_each_source_by_name_then_shows_unavailable` checks interleaved names in Saved. Official links precede live Community links, each sorted by name ignoring case. After withdrawal the bookmark appears below them with its name, author and Remove action but no description or preview link. Mixed-source order has HTTP coverage only. `test_saved_community_listing_opens_latest_and_can_be_removed` checks Save and Remove on fresh SQLite connections after commit failure, lost redirects and retries. PostgreSQL failure injection remains untested.

`test_update_and_withdraw_require_current_review` checks the same listing across three separate HTTP requests during withdrawal. Discover omits it, Saved retains a Remove action with no preview link, and Published shows the author a republish link, one save and one follower. After republication, the original bookmark opens the updated listing and links to the follower’s prior copy. The Program Catalog derives the author’s counts independently of public visibility. The exact counts during withdrawal have SQLite HTTP coverage only.

`test_official_upgrade_review_preserves_history` saves Beginner 5×5 before upgrading, checks the same saved link after two upgrades and finds Goblet Squat at that address while the personal Workout remains unchanged.

`test_exercise_bookmarks_and_reports` checks separate accounts, Official and Community bookmarks, updated cues, withdrawal, republication and removal.

`test_official_workout_can_be_copied_independently` checks a direct copy opens in Library Workouts. `test_reports_and_copies_across_workout_revisions` keeps the original title through republication. Local Workout publication checks use SQLite. PostgreSQL remains unverified locally.

`test_reports_and_copies_across_workout_revisions` checks repeat saves, owner isolation, an updated bookmark, withdrawal, republication and removal while an editable copy retains the original title. `test_catalog_workout_actions` saves and copies Official Workouts at both widths. Local catalog checks use SQLite. PostgreSQL remains unverified locally.
