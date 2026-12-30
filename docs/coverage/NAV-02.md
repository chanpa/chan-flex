# NAV-02

## Current browser evidence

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
