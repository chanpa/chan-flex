# PLAN-10

## Current browser evidence

### Publication review (#431)

At 390 and 1280 px in both themes, `test_publication_propagation` compares
the original, edited and restored designs. The public name appears in all three workflows. An unchecked private
alternative blocks confirmation and receives focus. Approval reveals the
reviewed instructions with source credit. Cancel returns to the draft.
Live cards offer revision-bound withdrawal and withdrawn cards offer review.
`test_publish_preview_journey_on_phone_and_desktop` checks correction of
invalid goals without losing experience or frequency.
The shared confirmation and withdrawal actions keep their accessible
names, announce Saving and prevent a repeat POST while the first is held.
A rejected Program preview shows four distinct alerts and an enabled
confirmation action.

`test_community_revision_withdraw_and_republish_on_phone_and_desktop`
creates Day One with a note through New Workout at both widths. The test
checks the saved note on the Workout and then checks that the follower’s
update preview compares it with the author’s revision three note. The restored copy still shows its edited name and Personal tempo during withdrawal and after republication.

`test_publish_preview_journey_on_phone_and_desktop` checks the publication form stacks below the Program review at 390px and sits alongside it at 1280px, with a visible gap and no horizontal overflow.

`test_publish_workout_variation_on_phone` copies Full Body A, reviews Chan Flex credit and a private swimming alternative, confirms publication, archives the source, checks that Published replaces Preview update with an archived Workout link, withdraws, follows that link to restore the source and republishes at the original address with frequency advice intact.

`test_program_exercise_approval` checks two private alternatives at phone width, requires both approvals, cancels and opens the replacement editor, then confirms and finds both listings under Published → Exercises.

`e2e/test_catalog_journeys.py::test_publish_preview_journey_on_phone_and_desktop` checks the author sees zero recommended rest days in the preview and can publish at 390px and 1280px. `test_update_withdraw_and_republish_community_listing_on_phone_and_desktop` opens the original without creating another Current entry and checks the stable public URL at both widths. In a second tab it follows the conflict links from a stale withdrawal to Published and from a stale update to the republish preview. The author sees that the Program will return to Discover and selects Republish Program. The Official follow journey and author listing journey check that Save and the primary preview action share a row. `test_community_revision_withdraw_and_republish_on_phone_and_desktop` covers two accounts at both widths: Save and follow, revision 1 → 3 comparison after skipping revision 2, withdrawn direct preview denial, unavailable Saved without content, a still accessible personal copy, and republishing revision 4 under the same bookmark/listing without replacing private edits. The test seeds the viewer’s private Program name through SQLite because current plan UI has no edit control.

## Other evidence and remaining checks

### Publication review (#431)

`test_publication_excludes_personal_selections_and_training` checks the
snapshot boundary. `test_published_statistics_count_distinct_saves_and_current_copies`
checks aggregate counts. `test_update_and_withdraw_require_current_review`
rejects stale changes. `test_private_workout_alternative_requires_current_consent`
checks substituted or changed choices.

`tests/test_community_publication.py::test_publication_preview_is_snapshot_and_published_is_owner_only` checks snapshot contents, absent source credit on originals, stale rejection, metadata and owner-scoped Published results across accounts. `test_publish_followed_variation` opens Publish from each followed Community and Official copy, checks source and author credit in preview, storage and Discover, and confirms each on the first attempt. Changing a shared note returns 409 and preserves revision 1. The credited 422 preview keeps the same digest. Correcting only the frequency publishes the reviewed note as revision 2. In Chromium, the Official copy’s Publish link opened a preview crediting Full Body A/B by Chan Flex at 390px and 1280px. Publication on mobile and the update on desktop both reached Published. Community variation credit and invalid frequency recovery have HTTP coverage only. `test_community_follow_creates_one_independent_copy` checks repeat follows create one personal copy. Hosted PostgreSQL migration remains unverified. `test_publication_preserves_choices_until_follower_starts_fresh` verifies the preview and publication of updated alternatives. `test_concurrent_metadata_updates_keep_reviewed_revision` races two author tabs changing only display name and frequency. Both commit orders give one redirect and one 409. Published shows the winning name and revision. A fresh confirmation keeps both earlier snapshots and their metadata. `test_update_and_withdraw_require_current_review` checks both commit orders against withdrawal and reloads the history, revision and visibility on a fresh connection. It checks the conflict links and confirms that an invalid frequency preserves the republish warning, action and digest. The races use separate SQLite connections over HTTP. The browser tabs submit in sequence. Concurrent PostgreSQL writes remain unverified. `test_author_can_review_a_withdrawn_listing` checks that after withdrawal on a second SQLite connection, Published links to Review and republish without a public link and the author’s preview offers Republish Program. This cross-connection check has HTTP coverage only. `test_publication_preview_displays_cardio_alternative_units` checks 20:00, 5 km and average heart rate in bpm. `test_cardio_choices_match_across_previews_and_follow` verifies that publication keeps missing distance units unspecified. Older personal copies with null unit metadata remain indistinguishable from newly planned targets. `test_editing_followed_walk_adds_only_new_target_units` checks the confirmation after an edit shows 5 km for a new distance, preserves saved miles and leaves an unknown distance unit unspecified. `test_publication_changes_rollback_and_retry` interrupts each commit and checks revision history and withdrawal through a fresh SQLite connection. Update and withdrawal persist if redirect delivery fails. `test_published_statistics_count_distinct_saves_and_current_copies` checks the separate Published request rolls back both counts on failure and persists them on retry. PostgreSQL failure injection remains untested.

`CommunityPublications.confirm` now validates and normalizes the public details and checks the reviewed digest before returning corrections or committing a revision. The HTTP handler passes submitted values and renders the result. It no longer decides when to recheck the preview or which metadata may be published. Restart review still uses the shared plan snapshot to compare private edits.

All 29 tests in `tests/test_community_publication.py` passed locally. `test_publication_metadata_errors_require_a_current_preview` checks all four errors, an unchanged digest, and a 409 when resubmitting invalid details after a successful correction. `test_publish_followed_variation` reloads the corrected listing as a second account and checks both source credits and the reviewed note after a private edit. `test_publication_excludes_personal_selections_and_training` checks that the second account’s saved link becomes unavailable and returns at the same URL with revision 3. It checks the public author and alternative note, absence of the private set note, and identical snapshots before training, after republication and in retained revision 2 on a fresh SQLite connection. The combined correction and privacy checks are HTTP-only.

`test_cardio_choices_match_across_previews_and_follow` checks the same walking, swimming and cycling targets and notes on confirmation, in the published listing and in a follower’s preview. The snapshot records machine for Walking, resistance band for Swimming and other for Cycling. Discover accepts a machine or resistance band alongside the bike equipment and rejects each alone. This HTTP check covers saved equipment differing from the original catalog. It does not exercise browser filter controls.

`test_publication_preserves_choices_until_follower_starts_fresh` checks the first option stays unknown and a custom alternative retains both dumbbells and a bench in its published preview after the catalog changes. `test_cardio_choices_match_across_previews_and_follow` checks equipment appears alongside the copied targets and notes and each published option retains its own activity type.

`test_publication_excludes_personal_selections_and_training` compares publication snapshots across a completed choice, update and republication. The author sees a remembered choice while a follower starts without one. Snapshot equality is checked in the integration suite.

`test_publication_excludes_personal_selections_and_training` sets a private Dumbbell preference and verifies unchanged publication digest and snapshots through update and republication. A follower starts without that preference. Covered over HTTP.

`test_publication_keeps_reviewed_exercise_after_rename` checks the preview, public listing and follower’s Workout keep the original cue and Exercise link after a rename. `test_follow_choose_resume_and_switch_options` checks the same bench press instructions on the author preview, follower preview and copied Workout at phone and desktop widths.

`test_private_alternative_blocks_preview_and_confirmation` adds a private swimming alternative after preview. Both direct preview and stale confirmation return 409 with replacement and cancellation, while the existing listing retains the public choice and excludes the private name and instructions. The stale confirmation check uses HTTP only.

`test_private_alternative_before_first_publication` checks that a private alternative added after the initial preview blocks both a new preview and the stale confirmation, with a link back to Library.

`test_exercise_consent_across_alternatives` rejects stale Exercise consent without updating either listing and prevents a new variation from redistributing a withdrawn alternative. After the final private alternative is replaced, submitting the prior approvals returns a conflict with a fresh preview link. Concurrent PostgreSQL withdrawal remains unverified.

`test_same_name_session_choices` checks the replacement link names the reviewed author of a withdrawn alternative after a public name change.

`test_republish_legacy_machine_with_unknown_requirements` republishes an older copy with an unknown machine and a cable alternative whose reviewed rope requirement differs from the catalog. The published preview retains the rope and Full gym results exclude the variation. This case has HTTP coverage only.

`test_timed_choice_publication_and_review` checks the owner preview before each publication and verifies the 35-second alternative reaches a follower. This case has local SQLite coverage. Live PostgreSQL remains unverified.

`test_supplementary_only_publication_and_private_copy` publishes without a frequency field and updates the listing with three Regular sessions per week. Local checks use SQLite. Live PostgreSQL remains unverified.

`test_restore_one_of_two_placements` publishes two placements of one personal Workout directly with distinct intervals. `test_review_supplementary_defaults` excludes a selected Program ID and first date from the snapshot and the private cadence and date from previews. `test_private_alternative_blocks_preview_and_confirmation` covers revalidation. These checks use SQLite. PostgreSQL remains unverified locally.

`test_private_workout_alternative_requires_current_consent` rejects a substituted ID and changed instructions, then checks same-name alternatives, targets, notes, requirements and Community credit. Withdrawal blocks a pending update and new copies until replacement. `test_restore_one_of_two_placements` publishes a Program containing two placements while Published Workouts remains empty. `test_workout_publication_is_independent_and_private` checks usage and frequency survive confirmation. Local Workout publication checks use SQLite. PostgreSQL remains unverified locally.

`test_published_links_to_archived_source_only_for_author` checks live and withdrawn listings. Only the author sees the archived source link. Restoration makes Preview update or Review and republish available again. SQLite ASGI checks cover both states.

`test_retirement_preserves_community_program` keeps the author’s Published listing and original Program link. `test_retirement_keeps_training_but_blocks_distribution` keeps the author’s original Workout link. Retirement-specific checks use service and HTTP tests only.

For #368, `test_publish_workout_variation_on_phone` verifies that Exercise 01 contains the credited swimming alternative with visible instructions and no link to an unpublished Exercise. A desktop reader opens those instructions on the published listing and reports revision 1. `test_publish_preview_journey_on_phone_and_desktop` checks Program validation and retained experience and frequency. `test_published_statistics_count_distinct_saves_and_current_copies` checks aggregate counts over HTTP.

Compared Exercise, Workout and Program review screens and Published Workouts in Chromium at 390×844 and 1280×900 in light and dark. The reference shows catalog dialogs and a seeded Published card. Production uses full pages for deliberate confirmation, opens the reviewed instructions and Workout positions, and shows an empty collection for an account without publications. The cardio example has no muscle assignments.

For #369, `test_update_withdraw_and_republish_community_listing_on_phone_and_desktop` checks owner controls and the original listing identity. `test_publish_workout_variation_on_phone` verifies that the reader’s bookmark cannot open the withdrawn Workout and returns to revision 2 at the same address after republication. Compared Saved Workouts at 390×844 and 1280×900 in both Chromium themes. An unavailable card keeps the photo and removal control and explains why private copies survive. The reference shows only live bookmarks.
