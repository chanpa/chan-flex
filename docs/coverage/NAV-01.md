# NAV-01

## Current browser evidence

`test_dashboard_visit` checks at 390px and 1280px that the Dashboard breadcrumb comes first when retrying an abandoned Workout and when returning between sessions. Reloading the Finished Session also shows the Sessions breadcrumb first with the next Workout still offered.

`test_local_sign_in_sign_out_navigation_and_theme` checks Dashboard, Library, Progress, Sessions and Discover in order at 1280px and 390px. At both widths it verifies that the visible `/ Dashboard` breadcrumb comes first in the page content. `test_exercise_bookmark_and_filtered_return` saves and removes a bookmark on filtered Discover detail, switches catalogs and returns from New Exercise and a result with search, type and limit preserved at both widths.

`test_dashboard_trains_across_two_programs` checks the Program breadcrumb comes first on phone and desktop. `test_past_programs` follows Find another Program to Discover on phone and desktop. `test_pause_resume_current_programs` verifies Current retains paused Programs separately from Saved and the Programs archive at both widths. `test_local_sign_in_sign_out_navigation_and_theme` checks both main menus omit Settings and opens it from the account menu. Manual verification pending: confirm Progress shows `/ Progress` as its visible section breadcrumb with no separate page title, and the username menu opens on desktop/mobile with a visible chevron. Existing `test_local_sign_in_sign_out_navigation_and_theme` follows the signed-in navigation on desktop/mobile; `test_contextual_progress_shortcuts_and_return_navigation` verifies related Progress and return links at desktop/mobile sizes in both themes. `test_community_revision_withdraw_and_republish_on_phone_and_desktop` checks the preview shows only the author’s revision 1 and 3 Workout notes without horizontal overflow at 390px and 1280px.

## Other evidence and remaining checks

`test_equipment_correction_keeps_exercise_filters` and `test_new_exercise_keeps_catalog_filters` verify search, type and limit survive validation errors, corrected submissions and redirects. The latter also checks that New Exercise tells users the Exercise is private both on opening the filtered form and after a validation error. `test_report_returns_to_original_collection` verifies that the report confirmation links back to filtered Discover results or Saved, depending on where the preview opened. These form submissions have HTTP coverage.

In `tests/test_http_errors.py`, `test_signed_in_person_sees_navigation_on_not_found_page` checks the 404 shows the account name and logout action and releases the lookup session. `test_method_not_allowed_page_preserves_allow_header` checks a signed-in POST to `/healthz` still renders 405 with `Allow: GET` when the database is unavailable. Error-page navigation has HTTP coverage only.

`test_official_program_discovery_from_programs` checks New Exercise in the Create menu, reloads all five Library destinations at both widths, checks the active breadcrumb and uses Back from Published to Saved. The same journey restores Discover search and weekly frequency on return from a preview.  The browser journey also opens Saved from Library, reopens a bookmark, removes it, and returns to Discover from the empty state at both widths. `test_followed_revision_comparison_survives_skipped_updates_and_withdrawal` checks identical published changes in preview and restart, including empty goals becoming Endurance, zero rest days and unchanged experience omitted. `test_partial_revision_uses_saved_plan_details` checks that both screens recover the name, description and duration from revision 1 when the snapshot is incomplete or absent. These metadata cases have HTTP coverage only.

`test_create_and_inspect_private_exercise` checks the Library breadcrumb on a phone publication preview, the Published link on republication and the return to Saved Exercises after bookmark removal.

Independent Workouts and additional bookmark and publication types await their respective releases in the [Library design](../library-design.md).

`test_leaving_inline_creation_discards_workout_but_keeps_filters` checks over HTTP that the inline form retains the alternative, the Exercises breadcrumb keeps only collection filters, and saving from New Exercise in that collection returns to the filtered Library.

`test_creation_resets_catalog_offset_in_library` checks that saving from a later catalog page opens the first Library page with type and page size intact. `test_private_alternative_before_first_publication` and `test_private_alternative_blocks_preview_and_confirmation` check the Library breadcrumb on blocked preview and stale confirmation, with a Published link only for an existing listing.

In Chromium at 390 and 1280 pixels, `test_catalog_workout_actions` returns to the same search, source and setup URL after saving, and opens the listing from Saved Workouts. Local catalog checks use SQLite. PostgreSQL remains unverified locally.

`test_reports_and_copies_across_workout_revisions` submits the rendered Workout report form over HTTP and follows the confirmation redirect. Revision 1 retains the search, Community source, dumbbell setup and selected destination Program. Revision 2 links back to Saved Workouts.
