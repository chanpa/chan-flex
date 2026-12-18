# ACCESS-01

## Current browser evidence

`test_local_sign_in_sign_out_navigation_and_theme` starts at landing, completes the local OAuth callback, and reaches the authenticated dashboard. It also checks the protected-page sign-in prompt after logout.

## Other evidence and remaining checks

`test_login_and_session_are_isolated_between_apps` completes a local login after a second app redirects to its own Google client and callback. `test_google_login_replaces_pre_authentication_session` checks the original credentials at a simulated exchange and a fresh user-only cookie. `tests/test_web_flows.py::test_signed_out_dashboard_addresses_hide_training` checks the public landing page at `/`, a 403 login prompt at `/u/dash` and no private Program or Workout names on either page. Existing web flows exercise callback state validation and authenticated dashboard rendering. Live Google provider sign-in remains untested. `test_failed_sign_in_leaves_no_account_and_allows_fresh_login` interrupts local callback delivery or commit and checks no new account exists on a fresh SQLite connection. A fresh login reaches the dashboard with one saved account.
