# NAV-01

## Current browser evidence

### Integrated verification (#447)

`test_main_navigation_propagation` follows all five destinations with
lowercased labels, then verifies the original links and active state.

### Active Session entry and navigation (#443)

`test_training_options_and_resume` minimizes to Dashboard and reopens the
same attempt on phone and desktop. `test_focused_training` checks the hidden
banner, reachable Log action and keyboard return from Reorder.
`test_keyboard_moves_stay_in_view` checks that the focused Down action
stays fully visible through six keyboard moves in a short phone dialog.

### Progress filters and calendar (#441)

`test_progress_header_matches_library_and_discover` compares the heading,
tab geometry and period controls from 320 to 1934 px.
`test_progress_filter_history` keeps Overview marked and the keyboard
on the selected grouping after two replacements.

### Dashboard and Current (#438)

`test_resume_from_training_pages` advances the Current clock from 59:59 to
01:00:00 and follows the original attempt across Library, Discover, Sessions
and Progress. At 390 and 1280 px it verifies the New Program and New Workout
breadcrumbs and the Exercise editor’s My exercise heading before checking
that each omits the strip.
`test_library_tabs_stay_put_with_long_names` checks that the shell shows
01:00:00 while results.js is delayed. Programs, Workouts and Exercises keep
the same tab position through script completion at 320, 390 and 1280 px.
`test_training_propagation` dismisses Create by keyboard on Dashboard and
Current and verifies that focus returns to its trigger.

### Draft pickers (#432)

`test_picker_propagation` verifies Back restores the query and focused
result after both Discover and Library previews in New Program, New Workout
and the nested Workout editor. `test_template_return` checks nested Exercise
Back and Forward, scroll position, focus and unsaved name and targets.

### Previews and bookmarks (#430)

`test_nested_exercise_from_direct_preview` opens Goblet Squat from
Beginner 5×5 and Overhead Press from Shoulder Press and Raises at 390
and 1280 px. Chromium reports the Exercise as the dialog name on entry
and Forward. Back and Escape return focus to the Exercise link at the
original Program or Workout address.

`test_nested_program_return` and `test_nested_workout_exercise_return`
restore the nested link, expanded muscles and outer result. The first
also reloads without an opener and follows the filtered breadcrumb.
`test_discover_source_bookmark_and_position` measures click-time and
return scroll at both widths and requires a difference below three pixels.

### Collection results (#429)

`test_all_library_views_keep_search_and_fit` checks the search and clear
actions in each collection view. `test_collection_card_propagation` uses
the keyboard to select Grid and List in all twelve Library views and the
three catalogs. `test_program_filters_keep_multiple_goals_and_equipment`
checks the previous selection after Escape. `test_library_layout_and_saved_search`
checks the saved layout and focused result on return.
`test_workout_editor_breadcrumb_keeps_template_reachable` checks that
Use template stays fully visible at 390 and 1280 px when creating and
editing a Workout under an unbroken Program name and creating a standalone
Workout.

### Collection headings (#455)

In both themes at 390 and 1280 px, `test_collection_heading_propagation`
checks Main and the current breadcrumb on all 38 routes in the
[heading inventory](../ui-guide.md#collection-headings). Page titles are
level one. On details only the subject has that level. Escape from all six
Saved and Published preview dialogs returns focus to the card.
`test_collection_heading_keyboard` uses Tab and Enter at 150% text to
open Create, return with Escape and follow New, Edit and Progress actions.
`test_detail_headers_match_their_collections` also checks an 80-character
Workout suffix at 320, 390, 781 and 1280 px without horizontal overflow.

### Site shell and account controls (#428)

`test_main_navigation_propagation` follows all five destinations in order
at 390 and 1280 px in both themes. Each click produces one navigation
request and the new active link matches the destination. Settings and
a signed-in 404 have no active link. The three standalone editors and
Next targets retain desktop Main only. Nested Workout and Exercise editors
and Active Session hide Main at both widths. Each check first confirms
the destination URL and a visible name field, Next targets heading or
Workout options button. `test_skip_navigation_with_keyboard`
checks keyboard skip and focus. `test_navigation_foundations` checks the mobile safe-area padding. `test_main_breadcrumb_alignment` checks the
16 px gap below the header in each section.

### One-line input dialog (#427)

`test_recovery_input_dialog` opens Recovery with keyboard focus on the
named number field and restores focus to Recovery on Close, Escape and
outside click. Only Save sends a POST. `test_shared_input_dialog_change`
also checks that closing the Progress picker inside its GET form sends
no submit event and returns focus. `test_recovery_short_viewport`
reaches Save and the input in both directions at 150% root text size
after shrinking to 390 × 340 px. A physical keyboard overlay remains
a manual check.

### Shared form controls (#425)

At 390 and 1280 px in both themes, `test_shared_form_controls` follows
the Workout Cancel link with Enter. It closes the Archive Workout dialog
with Cancel, checks focus returns to its opener, then reopens it and
dismisses with Escape. While the Archive POST is held in a child frame,
the dialog status reads “Saving…”, the disabled busy button keeps its
name and the form rejects a second submit.

### Shared foundations (#424)

At 390 and 1280 px in both themes, `test_navigation_foundations` tabs
to the brand and checks a 2px outline, five hidden decorative navigation
icons at 20px and the accessible theme action. With simulated phone insets
of 12px left, 14px right and 20px bottom it checks the dock padding and
126px clearance at the bottom of main. `test_large_text_navigation` checks
all five links fit at enlarged text sizes from 320 to 1280 px.
Physical devices and software keyboards remain manual checks.

`test_detail_headers_match_their_collections` compares the Sessions and Library list headings with a reopened Finished Session, Program, Workout placement, reusable Workout and personal Exercise at 320, 390, 781 and 1280 px. It checks each breadcrumb path, the 16 px gap below Resume, left alignment, typography, title spacing and a long Workout name without horizontal overflow. It also opens full-page Saved previews of all three Library collections.

`test_published_card_opens_listing_or_management` checks all three Published collections at 390 and 1280 px. A dialog keeps its breadcrumb without repeating the Library title. Reloading shows the full Library heading, and the Published link returns focus to the matching result.

Chromium measurements without an Active Session matched the list pages in both themes at 320, 390, 590, 640, 780, 781, 980, 1023, 1024, 1280 and 1934 px. With JavaScript disabled, archived details linked back to their archived collections. Firefox and WebKit also passed the heading comparison at 320, 390, 781 and 1280 px.

`test_main_breadcrumb_alignment` checks the left edge and 16 px gap below the header across all five main pages at 390 and 1280 px without an active session.

`test_progress_header_matches_library_and_discover` compares title position, height and font size across Library, Discover, Progress and Sessions, plus tab bounds and font size on the three tabbed pages at 320, 390, 780, 781, 1280 and 1934 px. It checks that the full period selector and Custom button remain in view and that the Sessions search field matches the Library tab bar’s left edge and width. Chromium measurements also matched on all four Progress tabs at those widths and at 590, 640 and 980 px.

`test_theme_and_account_keyboard_navigation` verifies that the account menu pairs a 46 px leading icon tile with a plain 16 px trailing arrow at 320, 390, 781 and 1280 px.

`test_active_program_offers_resume_before_changing_availability` checks Dashboard, Current and both detail pages at 320, 390 and 1280 px. Pause, Archive, Stop following, Complete run and Remove from Program keep the current page and offer the existing session without submitting. Escape restores the initiating control.

`test_responsive_icon_breakpoints` checks all five navigation icons at the mobile and desktop breakpoints and the Follow Program icon on both sides of 590 px. `test_direct_preview_keyboard_focus` tabs through direct Program, Workout and Exercise links at 320 and 390 px and checks that every focused control stays above the actions and navigation.

`test_training_controls_load_without_external_scripts` blocks requests outside the application. The main navigation still shows icons, Progress loads HTMX and the Exercise order dialog supports dragging at 320 px.

`test_draft_actions_stay_clear_of_scrollable_fields` scrolls a new Program, Workout and Exercise at 320 and 390 px. The form ends above the action bar and its submit button remains fully visible. `test_library_tabs_stay_put_with_long_names` holds the results script back and checks the one-hour Resume clock and stable tab position before and after the script loads at 320, 390 and 1280 px.

The Chromium screenshots for #388 reject empty SVG icon paths. `test_ui_screenshots_training` checks the visible Resume workout icon. `test_ui_screenshots_finish` checks the status and edit icons for both review rows and the Finish workout icon in the action bar and dialog.

`test_resume_from_training_pages` checks the same Active Session link on Library Current, Programs, Workouts, Exercises, Discover, Sessions and Progress at 390 and 1280 px in Chromium. It checks the live timer across the hour, Enter to resume, the full Dashboard card after minimizing and the missing link on an account without active training. `assert_tab_spacing` checks the 16 px gap before the breadcrumb when Resume appears and unchanged tab spacing in both states.

Compared Current against the pinned Night Shift study at 390 × 844 and 1280 × 900 in light and dark Chromium. With the same Workout name and elapsed time, Resume matched the 50 px height, width, vertical position, padding, colors and icons. At 1280 px the link aligns with the production header, 7 px left of the study. Discover, Sessions and Progress use the same link. A 100-character name wrapped without horizontal overflow at 320 px.

`test_collection_card_hover_and_list_art` checks that Program cards in Library and Discover lift 2 px and highlight the heading and arrow on hover at 1280 px and stay still with reduced motion. List view keeps the same cover beside the heading. At 390 px, `test_library_layout_and_saved_search` opens an Exercise from a saved Program, returns focus with Escape and retains the saved search and list view.

The #386 account sheet and Training preferences dialog were compared with the study at 320, 390 and 1280 px in both themes. The signed-in name, account time zone, Settings link and Log out replace the demo identity and calendar. `test_weekly_goal_and_day_links` checks the saved summary, countdown and cues after reload, then Back and Escape through both sheets. `test_account_preferences_keep_settings_context` submits an invalid increment on a short phone, corrects the draft and checks focus return, an unsaved time zone, the updated summary and navigation to Saved Programs. `test_account_links_without_javascript` opens Settings from a signed-in 404 at 320 px.

For #386, `test_all_library_views_keep_search_and_fit` checks the Library heading and Clear search on all twelve collection views. `test_library_reveals_twelve_at_a_time_and_restores_result` opens the thirteenth Program in list view and verifies the expanded list and focus on return. `test_catalog_draft_count_and_empty_reset` checks all three Discover catalogs for a draft zero before navigation and Clear filters in the empty panel. `test_official_program_discovery_from_programs` checks two draft results after changing frequency. `test_catalog_workout_actions` reveals more Workouts before opening the second Full Body A/B Workout at 1280px.

`test_focused_training` checks the site banner gives way to a visible Log set action and an Order button at 390 and 1280 px.

Library collections (#363) — `test_all_library_views_keep_search_and_fit` checks all twelve search boxes, zero counts, selected links and legacy redirects at 320px. `test_library_search_and_return_on_short_phone` checks typed search, a single matching Program, breadcrumb return, focused result and clearing. `test_library_tabs_stay_put_with_long_names` checks keyboard navigation, vertical tab position and page width at 320, 390 and 1280px.

In Chromium at 390 px, `test_forward_restores_current_bookmark` saves and removes bookmarks on Discover cards for Programs, Workouts and Exercises. Forward restores each preview with the current button label, pressed state and form action. Going Back during a preview removal updates the result and leaves an enabled Save button on Forward. The removed item stays out of Saved.

At 390 and 1280 px, `test_discover_source_bookmark_and_position` opens a Program or Workout preview from a nonzero scroll position. After following the preview’s collection breadcrumb, it checks that the activating link has focus and the page is less than three pixels from its position at the click. `test_discover_scopes_and_return` checks that the Exercises list view and Strength scope survive the return. The #364 comparisons with the reference in both themes retain the production breadcrumb as the section label, real authors and the New action.

Night Shift (#360) uses the same five links at both widths. `test_local_sign_in_sign_out_navigation_and_theme` checks their order and the bottom placement and minimum 44px height of the phone links. `test_theme_and_account_keyboard_navigation` checks menu dismissal, focus return and Settings page width across the breakpoint. Compared the shell against the reference at 390 and 1280 px in both modes. Kept the production breadcrumb and used the signed-in name with an initial. The smallest widths omit the avatar for space. Physical safe-area insets remain a device check.

`test_dashboard_trains_across_two_programs` checks the full Library / Programs / Program name path on New Workout and the saved Workout at 390px and 1280px. Selecting Programs opens the Unarchived collection at `/programs/mine`.

At 390 and 1280 px, `test_official_program_discovery_from_programs` uses the visible Main links with new and existing accounts. Library opens Current and Discover opens Programs. The Discover breadcrumb in each catalog opens searchable Programs, all three choices reach the matching catalog, and the Programs breadcrumb restores the filtered results.

`test_official_program_discovery_from_programs` and `test_catalog_workout_actions` verify that Discover and Saved breadcrumbs end with the Program or Workout name on phone and desktop and that return links preserve the originating view.

At 390 and 1280 px, `test_official_program_discovery_from_programs` opens the centered Create dialog from Current and checks the icons, accessible names, descriptions and destinations for New Program, New Workout and New Exercise. It follows New Program to `/programs/new`. On Dashboard, `test_dashboard_shortcuts_and_empty_state` opens Create with Enter, tabs from Close to New Program and checks focus returns to Create after both Escape and Close.

At 320 px with JavaScript disabled, `test_create_links_without_javascript` checks that all three links fit in the viewport on both Dashboard and Current and follows New Exercise to `/exercises/new` from each page.

The #388 Chromium comparison on Dashboard and Current checked Create at 320 × 568, 390 × 844 and 1280 × 844 in both themes. Dialog dimensions and row positions matched the prototype. The production dialog centers within the available width after allowing for the scrollbar. Dismissing from the backdrop and reopening worked at each width.

`test_official_program_discovery_from_programs` compares the positions of all three Discover tabs across Programs, Workouts and Exercises at 390px and 1280px. Across all four Library destinations and three Discover destinations it checks that the active link is fully visible, underlined and transparent. For Programs, Workouts and Exercises it selects each of the four Library views and verifies the active link is fully visible with a distinct fill, bold text and no underline. It verifies the accessible name and matching creation form link for all three New buttons in both Library and Discover.

`test_official_program_discovery_from_programs` and `test_progress_visuals` compare the visible gaps above the breadcrumb and below it to the page title within two pixels at 390 and 1280 px. `test_resume_from_training_pages` checks the 16 px gap below Resume across Library, Discover, Sessions and Progress.

`test_dashboard_visit` checks at 390px and 1280px that the Dashboard breadcrumb comes first when retrying an abandoned Workout and when returning between sessions. Reloading the Finished Session also shows the Sessions breadcrumb first with the next Workout still offered.

`test_local_sign_in_sign_out_navigation_and_theme` checks Dashboard, Library, Progress, Sessions and Discover in order at 1280px and 390px. At both widths it verifies that the visible `/ Dashboard` breadcrumb comes first in the page content. `test_exercise_bookmark_and_filtered_return` checks the /discover/exercises/{exercise_id} address before and after saving and removing a bookmark on filtered Discover detail, switches catalogs and returns from New Exercise and a result with search, type and limit preserved at both widths.

`test_dashboard_trains_across_two_programs` checks the Program breadcrumb comes first on phone and desktop. `test_past_programs` follows Find another Program to Discover on phone and desktop. `test_pause_resume_current_programs` verifies Current retains paused Programs separately from Saved and the Programs archive at both widths. `test_local_sign_in_sign_out_navigation_and_theme` checks both main menus omit Settings and opens it from the account menu. `test_contextual_progress_shortcuts_and_return_navigation` checks filtered Progress and return links on desktop and mobile. `test_community_revision_withdraw_and_republish_on_phone_and_desktop` checks the preview shows only the author’s revision 1 and 3 Workout notes without horizontal overflow at 390px and 1280px.

## Other evidence and remaining checks

`test_resume_only_my_active_sessions` checks account isolation, two legacy Active Sessions in newest-first order, captured and fallback Workout names and the start time in the account's time zone. `test_resume_link_leaves_editors_and_active_training_clear` verifies the compact link on detail pages, its absence from editors, training and Dashboard, and removal after Finish.

`test_training_preferences_are_atomic` rejects each invalid field without changing the saved values or time zone.

`test_program_detail_breadcrumb` checks the exact trail and link destinations on a Program and its Workout over HTTP. Library opens Current, Programs targets Unarchived or Archived according to the Program’s status, and the Program name opens the parent plan. `test_program_restore_keeps_independent_workout_archive` checks the link back to the parent’s Archived Workouts. `test_library_workout_breadcrumb` checks a standalone Workout stays under Library / Workouts.

`test_published_links_to_archived_source_only_for_author` checks the Published return path for the public listing and update or republication form. `test_publish_workout_variation_on_phone` follows Back to Published after private Exercise approval and republication, then reopens the listing.

`test_exercise_bookmarks_and_reports` checks legacy Official and Community links preserve repeated query parameters, private Exercises stay out of Discover and withdrawn previews return 404.

`test_official_previews_are_available_without_personal_copies` checks signed-out access to the chooser returns 403.

`test_archive_links_preserve_filters_and_use_collection_paths` checks all three archive paths, redirects from old URLs and retention of pagination parameters.

`test_collection_routes_and_legacy_links` checks each Library and Discover address, earlier catalog and personal Exercise links, and the navigation links rendered on those pages.

`test_equipment_correction_keeps_exercise_filters` and `test_new_exercise_keeps_catalog_filters` verify search, type and limit survive validation errors, corrected submissions and redirects. The latter also checks that New Exercise tells users the Exercise is private both on opening the filtered form and after a validation error. `test_report_returns_to_original_collection` verifies that the report confirmation links back to filtered Discover results or Saved, depending on where the preview opened. These form submissions have HTTP coverage.

In `tests/test_http_errors.py`, `test_signed_in_person_sees_navigation_on_not_found_page` checks the 404 shows the account name and logout action and releases the lookup session. `test_method_not_allowed_page_preserves_allow_header` checks a signed-in POST to `/healthz` still renders 405 with `Allow: GET` when the database is unavailable.

`test_official_program_discovery_from_programs` reloads all four Library destinations at both widths, checks the active breadcrumb and uses Back from Published to Saved Exercises. It opens Unarchived, Archived, Saved and Published under Programs, Workouts and Exercises. It checks the selected collection, archive, bookmark and publication addresses, then verifies each empty view links to the matching Discover catalog with at least 16px below the message. The same journey restores Discover search and weekly frequency on return from a preview. The browser journey also opens Saved under Library Programs, reopens a bookmark, removes it, and returns to Discover from the empty state at both widths. `test_followed_revision_comparison_survives_skipped_updates_and_withdrawal` checks identical published changes in preview and restart, including empty goals becoming Endurance, zero rest days and unchanged experience omitted. `test_partial_revision_uses_saved_plan_details` checks that both screens recover the name, description and duration from revision 1 when the snapshot is incomplete or absent. These metadata cases have HTTP coverage only.

`test_create_and_inspect_private_exercise` checks the Library breadcrumb on a phone publication preview, the Published link on republication and the return to Saved Exercises after bookmark removal.

`test_leaving_inline_creation_discards_workout_but_keeps_filters` checks over HTTP that the inline form retains the alternative, the Exercises breadcrumb keeps only collection filters, and saving from New Exercise in that collection returns to the filtered Library.

`test_creation_resets_catalog_offset_in_library` checks that saving from a later catalog page opens the first Library page with type and page size intact. `test_private_alternative_before_first_publication` and `test_private_alternative_blocks_preview_and_confirmation` check the Library breadcrumb on blocked preview and stale confirmation, with a Published link only for an existing listing.

In Chromium at 390 and 1280 pixels, `test_catalog_workout_actions` checks the Discover and Saved Workout breadcrumb links and at least 20px between the Back button and listing information. It returns to the same search, source and setup URL after saving, and opens the listing from Saved Workouts. Local catalog checks use SQLite. PostgreSQL remains unverified locally.

`test_reports_and_copies_across_workout_revisions` submits the rendered Workout report form over HTTP and follows the confirmation redirect. Revision 1 retains the search, Community source, dumbbell setup and selected destination Program. Revision 2 links back to Saved Workouts.

[Before Night Shift](../night-shift/README.md) records the passing access and Dashboard journeys and both themes at 390 and 1280 px. The comparison checklist tracks pending redesign checks by issue.

For #369, `test_missing_revision_keeps_adoption_comparison_available` checks matching Official and Community previews and restart reviews when history is missing. Both still show what adoption would replace in the current plan. `test_community_revision_withdraw_and_republish_on_phone_and_desktop` checks revision 1 against revision 3 and the unavailable bookmark through republication. Already following then opens the restored copy with its edited heading.

For #384, `test_template_return` checks Program and Workout editors at 390 and 1280 px in Chromium. From an Exercise, browser Back restores the expanded template, visible muscle names, focused Exercise and scroll position within one pixel. A second Back restores the focused template result and any Program search. Forward reopens the Exercise, including a two-entry jump from the results. After jumping back and pressing Escape, the name and eleven-rep target remain in standalone and nested Workout drafts. Compared both template previews with the study at both widths in light and dark. Production places Back beside Cancel above the longer prescriptions and keeps Replace draft after the details.

For #386, `test_template_return` also verifies that Replace draft is in the viewport when the preview opens, including the nested Workout editor. Back and Replace draft stay below the scrolling details. Both pickers were compared with the study at 390 × 844 and 1280 × 900 in light and dark Chromium.

### Inventory regression (#421)

Chromium passed `test_all_library_views_keep_search_and_fit` for Clear search
across collection views and `test_ordered_exercise_picker` for Retry, Show
more and selecting and deselecting a result. `test_edit_program` opened
Recovery, checked the Return preview and dismissed with Escape at 390 and
1280 px. `test_dashboard_trains_across_two_programs` saved rest days.
The HTTP test `test_signed_in_person_sees_navigation_on_not_found_page`
retained account identity and logout on a 404. The index adds no runtime
route.
