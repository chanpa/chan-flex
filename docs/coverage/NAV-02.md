# NAV-02

## Current browser evidence

### Integrated verification (#447)

`test_main_navigation_propagation` keeps the theme button image unchanged
in both schemes. `test_shared_draft_focus` checks the same 2, 6 and 2 px
focus sequence in both schemes while the brand keeps its 2 px ring.

### Active Session entry and navigation (#443)

`test_training_options_and_resume` changes theme without losing an unsaved
note. The chosen appearance and saved note survive Resume and reload.
`test_active_navigation_propagation` verifies the training switch in each
theme at both widths.

### Progress filters and calendar (#441)

`test_progress_filter_history` checks 150% root text at 390 px in both
themes without horizontal page overflow. `test_progress_visuals` checks
the four legend colors and active day at 390 and 1280 px.
`test_ui_screenshots_training` compares the unchanged Overview baselines.

### Editor field spacing (#454)

`test_shared_field_spacing` checks both themes at 390 and 1280 px. Draft
fields measure 10 and 12 px respectively before and after the edit. Tabbing
from Workout name reaches Notes and from Exercise description reaches
Instructions with a 2 px outline. `test_ui_screenshots_training` passed the
four original Workout editor comparisons with updates disabled.

### Collection results (#429)

At 390 and 1280 px in both themes, `test_collection_card_propagation`
checks visible, nonzero title dimensions and different computed fonts in
Grid and List. Restoring the template reproduces the original text, font,
opacity and dimensions. `test_library_tabs_stay_put_with_long_names`
exercises long labels and `test_collection_card_hover_and_list_art`
checks hover and compact artwork.

### Collection headings (#455)

At 390 and 1280 px in both themes, `test_collection_heading_propagation`
compares the restored screenshot and position of every heading and checks
the compact Workout return link inside loaded dialogs. Dashboard and card
titles stay unchanged. `test_progress_header_matches_library_and_discover`
checks title and tab alignment from 320 to 1934 px.
`test_collection_heading_keyboard` checks visible focus with 150% text.

### Site shell and account controls (#428)

`test_landing_and_shell_layout` checks light and dark at 390, 780, 781
and 1280 px, 100% and 150% text, before and after releasing delayed fonts.
The public entry and Dashboard with a long account name fit. The dock
moves into the header at 781 px. `test_theme_and_account_keyboard_navigation`
checks the next action label, Escape, theme persistence and logout.
The 390 px account trigger retains its original truncation in
`test_ui_screenshots_training` and `test_ui_screenshots_finish`.

### One-line input dialog (#427)

At 390 and 1280 px in light and dark themes,
`test_shared_input_dialog_change` measured the Recovery dialog radius
at 20px, 32px in a disposable build and 20px after restoration.
Progression, Archive Workout and Choose exercise produced identical
dialog screenshots across those three runs within each configuration.
`test_input_dialog_examples` measured the same changes separately for
Name a group and Set a limit in the local gallery.

### Shared draft editors (#426)

In light and dark at 390 and 1280 px, `test_empty_draft_transitions`
checks both editors keep Undo in view and the last empty-state content
clear of the footer. `test_draft_actions_stay_clear_of_scrollable_fields`
checks scroll clearance on 320 and 390 px phones, including Exercise
creation. Both draft footers keep empty alerts out of layout.
`test_ui_screenshots_training` compares the Workout editor
with the four existing baselines with updates disabled.

### Shared form controls (#425)

At 390 and 1280 px in both themes, `test_shared_form_controls` checks
solid 2px keyboard outlines on Save time zone, Weeks and the invalid
Time zone select after the server rejects an unknown zone.
`test_shared_field_change`
rebuilds Tailwind in a temporary directory, changes the shared field border
from 1 to 7 px in Settings and New Program, then restores it. The brand
link stays at 0 px. The existing screenshot checks passed without baseline
changes. Feature-specific editor spacing and focus rules remain in the ledger.

### Shared foundations (#424)

`test_navigation_foundations` checks reduced motion on the Discover action
and changes the action fill and label color independently. The navigation
label, keyboard ring, chart and record colors retain their expected roles.
`test_shared_frame_change` checks both theme palettes at 390 and 1280 px
during a layout change. The three screenshot journeys in
`e2e/test_ui_regressions.py` passed against unchanged baselines.
`test_theme_and_account_keyboard_navigation` checked saved appearance on reload.
Screen-specific focus rules remain in the migration ledger.

### Component gallery (#423)

`test_gallery_search_and_focus` checks both theme colors, 390 and 1280 px
preview widths, the primary action’s keyboard outline and disabled state.
`test_gallery_tracks_new_example_and_production_edit` checks the state
selector remains available after registering a component named `preview`.
`test_gallery_template_and_navigation` opens the real Library empty states
and reaches Library navigation at both widths. These checks cover examples
only. No production styling or screenshot baseline changed.

`test_ui_screenshots_training` compares the Dashboard, expanded Program preview, Workout editor and focused logging screen at 390 and 1280 px in both themes. `test_ui_screenshots` covers the Current cards and Exercise record markers at the same widths. `test_training_options_and_resume` switches to light during training and checks that an unsaved note survives the switch and a saved note survives resuming and reloading.

`test_theme_and_account_keyboard_navigation` checks the default dark canvas, an unsaved time zone selection after switching to light, both action labels, a normal reload and the next local login at 320, 390, 781 and 1280 px. `test_local_sign_in_sign_out_navigation_and_theme` changes appearance in the account menu on Progress and reloads. `test_mobile_hold_and_cardio` switches to light during a running hold, reaches overtime and reloads with the paused duration and theme intact.

## Other evidence and remaining checks

The screenshot comparisons cover the background gradient and action icons on the captured pages. Upgrading a previously deployed build with old cached assets remains a release check.

[Before Night Shift](../night-shift/README.md) records the passing access and Dashboard journeys and both themes at 390 and 1280 px. The comparison checklist tracks pending redesign checks by issue.

### Inventory regression (#421)

`test_ui_screenshots_training` passed the unchanged Chromium comparisons at
390 and 1280 px in light and dark themes, including Dashboard, Progress,
preview, editor and logging. `test_theme_and_account_keyboard_navigation`
passed at all four widths. No styles or baselines changed. This focused
sample does not cover every state in the source ledger.
