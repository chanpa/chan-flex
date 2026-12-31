# ACCESS-02

## Current browser evidence

### Integrated verification (#447)

`test_main_navigation_propagation` compares the account control before,
during and after the navigation edit, opens Log out and restores focus on Escape.

### Private Exercise editor (#433)

`test_private_editor_keeps_parent_targets` creates a Personal Exercise in a
Workout, opens it in Library and checks that Archive and Restore remain available
to the owner.

### Publication review (#431)

At 390 and 1280 px in both themes, `test_publication_propagation` compares
the original, edited and restored designs. A reader submits a confidential report for each kind of listing. The
author cannot see the reason or the report form on any of the three pages.

### Previews and bookmarks (#430)

`test_publish_workout_variation_on_phone` checks a second account gets 404
for the original Workout. The public listing omits the owner's link and
credits the author on the alternative. `test_exercise_bookmark_and_filtered_return`
checks signed-out access.

### Collection results (#429)

In `test_choose_official_and_legacy_contribution_by_attribution`, an
Official Exercise, a shared contribution and an unreleased private draft
share a name. Discover returns exactly the two public links. Each heading
leads to its own identity and attribution. `test_exercise_bookmark_and_filtered_return`
also checks that signed-out access to the Exercise returns 403.

### Site shell and account controls (#428)

`test_account_links_without_javascript` saves a weekly goal, follows
Settings from a missing page, checks Saved Programs and Training preferences
and signs out by keyboard. Main disappears. With scripts enabled,
`test_account_keyboard_and_saved_values` checks Close receives focus and
Escape returns it to Training preferences, then to the account trigger.

### Shared form controls (#425)

In `test_shared_form_controls`, the time zone select exposes IANA guidance,
Enter submits Asia/Tokyo and the redirected page retains that value.
`test_busy_submit_once` checks one accepted native submit and a stable
accessible name while saving.

`test_theme_and_account_keyboard_navigation` opens the account menu with Enter, tabs to Settings, dismisses with Escape, checks focus restoration and signs out with the keyboard at 320, 390, 781 and 1280 px.

`test_local_sign_in_sign_out_navigation_and_theme` opens Settings and switches themes from the account menu at 1280 and 390 px. After logout at 390 px, Sign In reappears, the main navigation disappears and `/programs` returns HTTP 403 with a sign-in link to `/auth/login`. `test_exercise_bookmark_and_filtered_return` checks signed-out Exercise details return 403 at both widths.

## Other evidence and remaining checks

### Private Exercise editor (#433)

`test_personal_exercises_are_isolated_by_owner` posts through Library and the
embedded picker. Both keep the private identity out of another account’s search,
Library and Progress. Direct view, edit, equipment, archive and restore requests
return 404. Creating the same name returns a different identity.

### Publication review (#431)

`test_publication_preview_is_snapshot_and_published_is_owner_only` checks
the Published boundary and private account information.
`test_exercise_bookmarks_and_reports` rejects a reader’s withdrawal and
denies the author access to that reader’s Workout. `test_reports_have_no_author_or_ordinary_account_read_routes`
checks that neither account can read private reports.

### Previews and bookmarks (#430)

`test_publication_excludes_personal_selections_and_training`,
`test_workout_publication_is_independent_and_private` and
`test_personal_exercises_are_isolated_by_owner` check the HTTP boundaries
for Program, Workout and Exercise data.

### Shared form controls (#425)

Over HTTP,
`test_person_can_save_valid_timezone_and_invalid_value_keeps_previous`
checks that an invalid zone returns 422 with both help and error references
and retains the previous zone. The account sheet remains under #428.

`test_login_and_session_are_isolated_between_apps` gets 403 on Programs when the second app receives the first app’s signed-in cookie. `test_oauth_state_is_bound_to_its_session_and_signing_key` rejects a different signing key or session. `tests/test_community_publication.py::test_publication_excludes_personal_selections_and_training` selects an alternative, logs a private set note and finishes a Session. The preview keeps the prescription and excludes the note. Confirming again stores the same snapshot as before training. Web flows check cross-user plan and session access at HTTP level. `test_official_previews_are_available_without_personal_copies` checks signed-out denial for Discover and all four direct previews and verifies an unrelated signed-in account still gets 404 for private Program and Workout URLs.  `test_saved_programs_are_private_and_independent_of_personal_programs` verifies that the Saved URL rejects signed-out visits, shows an empty list to another account, and restores the original account’s bookmark on sign-in. `test_update_and_withdraw_require_current_review` denies another account both publication and withdrawal with the author’s current form data. A delayed update leaves the withdrawn preview unavailable. `test_reports_have_no_author_or_ordinary_account_read_routes` checks that the author and another reader see no reporter identity, reason or confirmation even with the confirmation URL. `test_author_cannot_report_own_listing` verifies a 403 and no stored report. These privacy checks use HTTP only. `test_public_actions_recheck_withdrawal_after_preview` verifies that another account cannot see the withdrawn plan in Discover or Published. Direct preview, Save and Follow return 404 without Workout details, a bookmark or a copy. This check uses separate SQLite connections over HTTP.

`test_saved_programs_are_private_and_independent_of_personal_programs` checks HTTP 403 for signed-out visits to all Library collections and both catalogs. The owner sees Full Body A/B in Current and Programs, Upper / Lower in Archived after archiving it, and the saved preview in Saved. A second account gets HTTP 200 on all four pages without the owner’s links. `test_publication_preview_is_snapshot_and_published_is_owner_only` checks that Published returns HTTP 200 to both accounts and shows the author name and management link only to the owner.

`test_personal_exercises_are_isolated_by_owner` creates matching names under distinct accounts. Another person cannot find the private Exercise in Library, picker or progress, open its detail, prescribe it by ID, edit, archive or restore it. Forged writes have HTTP coverage only.

`test_workout_publication_is_independent_and_private` checks that another account can read the original notes but cannot open the publication form, withdraw, see the management link or read later edits. Signing out blocks the listing. `test_public_workout_excludes_placement_and_preserves_history` excludes the private Program, schedule, placement, session link and recorded weight from preview and listing. Local Workout publication checks use SQLite. PostgreSQL remains unverified locally.

[Before Night Shift](../night-shift/README.md) records the passing access and Dashboard journeys and both themes at 390 and 1280 px. The comparison checklist tracks pending redesign checks by issue.

For #368, `test_publish_workout_variation_on_phone` signs a reader into another browser context. The personal Workout URL returns 404, the public listing has no owner link, and the author sees neither the report reason nor its acknowledgement after reload. `test_reports_have_no_author_or_ordinary_account_read_routes` also checks reporter email and reason isolation over HTTP.
