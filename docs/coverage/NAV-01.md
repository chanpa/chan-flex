# NAV-01

## Current browser evidence

The #386 account sheet and Training preferences dialog were compared with the study at 320, 390 and 1280 px in both themes. The signed-in name, account time zone, Settings link and Log out replace the demo identity and calendar. `test_weekly_goal_and_day_links` checks the saved summary, countdown and cues after reload, then Back and Escape through both sheets. `test_account_preferences_keep_settings_context` submits an invalid increment on a short phone, corrects the draft and checks focus return, an unsaved time zone, the updated summary and navigation to Saved Programs. `test_account_links_without_javascript` opens Settings from a signed-in 404 at 320 px.

For #386, `test_all_library_views_keep_search_and_fit` checks the Library heading and Clear search on all twelve collection views. `test_library_reveals_twelve_at_a_time_and_restores_result` opens the thirteenth Program in list view and verifies the expanded list and focus on return. `test_catalog_draft_count_and_empty_reset` checks all three Discover catalogs for a draft zero before navigation and Clear filters in the empty panel. `test_official_program_discovery_from_programs` checks two draft results after changing frequency. `test_catalog_workout_actions` reveals more Workouts before opening the second Full Body A/B Workout at 1280px.

`test_focused_training` checks the site banner gives way to a visible Log set action and an Order button at 390 and 1280 px.

Library collections (#363) — `test_all_library_views_keep_search_and_fit` checks all twelve search boxes, zero counts, selected links and legacy redirects at 320px. `test_library_search_and_return_on_short_phone` checks typed search, a single matching Program, breadcrumb return, focused result and clearing. `test_library_tabs_stay_put_with_long_names` checks keyboard navigation, vertical tab position and page width at 320, 390 and 1280px. Compared populated Programs, Saved Programs, Saved Workouts and personal Exercises at 390 and 1280px in both themes. Kept the production breadcrumb as the section label, training controls on followed plans and explicit View and Remove actions on saved Workouts. The production cards use cover 0 until cover selection is available.

In Chromium at 390 px, `test_forward_restores_current_bookmark` saves and removes bookmarks on Discover cards for Programs, Workouts and Exercises. Forward restores each preview with the current button label, pressed state and form action. Going Back during a preview removal updates the result and leaves an enabled Save button on Forward. The removed item stays out of Saved.

In Chromium at 390 and 1280 px, `test_discover_source_bookmark_and_position` switches from Community to Official Programs and Workouts, toggles a bookmark, reloads and returns through the breadcrumb to the same focused result and scroll position. `test_discover_scopes_and_return` checks that the Exercises list view and Strength scope survive the return. The #364 comparisons with the reference in both themes retain the production breadcrumb as the section label, real authors and the New action.

Night Shift (#360) uses the same five links at both widths. `test_local_sign_in_sign_out_navigation_and_theme` checks their order and the bottom placement and minimum 44px height of the phone links. `test_theme_and_account_keyboard_navigation` checks menu dismissal, focus return and Settings page width across the breakpoint. Compared the shell against the reference at 390 and 1280 px in both modes. Kept the production breadcrumb and used the signed-in name with an initial. The smallest widths omit the avatar for space. Physical safe-area insets remain a device check.

`test_dashboard_trains_across_two_programs` checks the full Library / Programs / Program name path on New Workout and the saved Workout at 390px and 1280px. Selecting Programs opens the Unarchived collection at `/programs/mine`.

`test_official_program_discovery_from_programs` opens the landing page at 390px and 1280px. The new account clicks Sign in with Google at each width and sees the Local heading. The main Discover link opens Programs, the Discover breadcrumb in each catalog opens searchable Programs, all three choices reach the matching catalog, and the Programs breadcrumb restores the filtered results.

`test_official_program_discovery_from_programs` and `test_catalog_workout_actions` verify that Discover and Saved breadcrumbs end with the Program or Workout name on phone and desktop and that return links preserve the originating view.

`test_official_program_discovery_from_programs` checks all three Library Create links for left alignment, no borders and the correct destinations. It compares the positions of all three Discover tabs across Programs, Workouts and Exercises at 390px and 1280px. Across all four Library destinations and three Discover destinations it checks that the active link is fully visible, underlined and transparent. For Programs, Workouts and Exercises it selects each of the four Library views and verifies the active link is fully visible with a distinct fill, semibold text and no underline. It verifies the + prefix and matching creation form link for all three New buttons in both Library and Discover.

`test_official_program_discovery_from_programs` and `test_progress_visuals` check that Library, Discover and Progress retain the 24px mobile and 40px desktop top padding. They compare the visible gaps above and below the breadcrumb using the rendered letters, allowing two pixels for font rendering.

`test_dashboard_visit` checks at 390px and 1280px that the Dashboard breadcrumb comes first when retrying an abandoned Workout and when returning between sessions. Reloading the Finished Session also shows the Sessions breadcrumb first with the next Workout still offered.

`test_local_sign_in_sign_out_navigation_and_theme` checks Dashboard, Library, Progress, Sessions and Discover in order at 1280px and 390px. At both widths it verifies that the visible `/ Dashboard` breadcrumb comes first in the page content. `test_exercise_bookmark_and_filtered_return` checks the /discover/exercises/{exercise_id} address before and after saving and removing a bookmark on filtered Discover detail, switches catalogs and returns from New Exercise and a result with search, type and limit preserved at both widths.

`test_dashboard_trains_across_two_programs` checks the Program breadcrumb comes first on phone and desktop. `test_past_programs` follows Find another Program to Discover on phone and desktop. `test_pause_resume_current_programs` verifies Current retains paused Programs separately from Saved and the Programs archive at both widths. `test_local_sign_in_sign_out_navigation_and_theme` checks both main menus omit Settings and opens it from the account menu. Manual verification pending: confirm Progress shows `/ Progress` as its visible section breadcrumb with no separate page title, and the username menu opens on desktop/mobile with a visible chevron. Existing `test_local_sign_in_sign_out_navigation_and_theme` follows the signed-in navigation on desktop/mobile; `test_contextual_progress_shortcuts_and_return_navigation` verifies related Progress and return links at desktop/mobile sizes in both themes. `test_community_revision_withdraw_and_republish_on_phone_and_desktop` checks the preview shows only the author’s revision 1 and 3 Workout notes without horizontal overflow at 390px and 1280px.

## Other evidence and remaining checks

`test_training_preferences_are_atomic` rejects each invalid field without changing the saved values or time zone.

`test_program_detail_breadcrumb` checks the exact trail and link destinations on a Program and its Workout over HTTP. Library opens Current, Programs targets Unarchived or Archived according to the Program’s status, and the Program name opens the parent plan. `test_program_restore_keeps_independent_workout_archive` checks the link back to the parent’s Archived Workouts. `test_library_workout_breadcrumb` checks a standalone Workout stays under Library / Workouts.

`test_published_links_to_archived_source_only_for_author` checks the Published return path for the public listing and update or republication form. `test_publish_workout_variation_on_phone` follows Back to Published after private Exercise approval and republication, then reopens the listing.

`test_exercise_bookmarks_and_reports` checks legacy Official and Community links preserve repeated query parameters, private Exercises stay out of Discover and withdrawn previews return 404.

`test_official_previews_are_available_without_personal_copies` checks signed-out access to the chooser returns 403.

`test_archive_links_preserve_filters_and_use_collection_paths` checks all three archive paths, redirects from old URLs and retention of pagination parameters.

`test_collection_routes_and_legacy_links` checks each Library and Discover address, earlier catalog and personal Exercise links, and the navigation links rendered on those pages.

`test_equipment_correction_keeps_exercise_filters` and `test_new_exercise_keeps_catalog_filters` verify search, type and limit survive validation errors, corrected submissions and redirects. The latter also checks that New Exercise tells users the Exercise is private both on opening the filtered form and after a validation error. `test_report_returns_to_original_collection` verifies that the report confirmation links back to filtered Discover results or Saved, depending on where the preview opened. These form submissions have HTTP coverage.

In `tests/test_http_errors.py`, `test_signed_in_person_sees_navigation_on_not_found_page` checks the 404 shows the account name and logout action and releases the lookup session. `test_method_not_allowed_page_preserves_allow_header` checks a signed-in POST to `/healthz` still renders 405 with `Allow: GET` when the database is unavailable.

`test_official_program_discovery_from_programs` checks New Exercise in the Create menu, reloads all four Library destinations at both widths, checks the active breadcrumb and uses Back from Published to Saved Exercises. It opens Unarchived, Archived, Saved and Published under Programs, Workouts and Exercises. It checks the selected collection, archive, bookmark and publication addresses, then verifies each empty view links to the matching Discover catalog with at least 16px below the message. The same journey restores Discover search and weekly frequency on return from a preview.  The browser journey also opens Saved under Library Programs, reopens a bookmark, removes it, and returns to Discover from the empty state at both widths. `test_followed_revision_comparison_survives_skipped_updates_and_withdrawal` checks identical published changes in preview and restart, including empty goals becoming Endurance, zero rest days and unchanged experience omitted. `test_partial_revision_uses_saved_plan_details` checks that both screens recover the name, description and duration from revision 1 when the snapshot is incomplete or absent. These metadata cases have HTTP coverage only.

`test_create_and_inspect_private_exercise` checks the Library breadcrumb on a phone publication preview, the Published link on republication and the return to Saved Exercises after bookmark removal.

Independent Workouts and additional bookmark and publication types await their respective releases in the [Library design](../library-design.md).

`test_leaving_inline_creation_discards_workout_but_keeps_filters` checks over HTTP that the inline form retains the alternative, the Exercises breadcrumb keeps only collection filters, and saving from New Exercise in that collection returns to the filtered Library.

`test_creation_resets_catalog_offset_in_library` checks that saving from a later catalog page opens the first Library page with type and page size intact. `test_private_alternative_before_first_publication` and `test_private_alternative_blocks_preview_and_confirmation` check the Library breadcrumb on blocked preview and stale confirmation, with a Published link only for an existing listing.

In Chromium at 390 and 1280 pixels, `test_catalog_workout_actions` checks the Discover and Saved Workout breadcrumb links and at least 20px between the Back button and listing information. It returns to the same search, source and setup URL after saving, and opens the listing from Saved Workouts. Local catalog checks use SQLite. PostgreSQL remains unverified locally.

`test_reports_and_copies_across_workout_revisions` submits the rendered Workout report form over HTTP and follows the confirmation redirect. Revision 1 retains the search, Community source, dumbbell setup and selected destination Program. Revision 2 links back to Saved Workouts.

[Before Night Shift](../night-shift/README.md) records the passing access and Dashboard journeys and both themes at 390 and 1280 px. The comparison checklist tracks pending redesign checks by issue.

For #369, `test_missing_revision_keeps_adoption_comparison_available` checks matching Official and Community previews and restart reviews when history is missing. Both still show what adoption would replace in the current plan. `test_community_revision_withdraw_and_republish_on_phone_and_desktop` checks revision 1 against revision 3 and the unavailable bookmark through republication.

For #384, `test_template_return` checks Program and Workout editors at 390 and 1280 px in Chromium. From an Exercise, browser Back restores the expanded template, visible muscle names, focused Exercise and scroll position within one pixel. A second Back restores the focused template result and any Program search. Forward reopens the Exercise, including a two-entry jump from the results. After jumping back and pressing Escape, the name and eleven-rep target remain in standalone and nested Workout drafts. Compared both template previews with the study at both widths in light and dark. Production places Back beside Cancel above the longer prescriptions and keeps Replace draft after the details.

For #386, `test_template_return` also verifies that Replace draft is in the viewport when the preview opens, including the nested Workout editor. Back and Replace draft stay below the scrolling details. Both pickers were compared with the study at 390 × 844 and 1280 × 900 in light and dark Chromium.
