# ACCESS-01

## Current browser evidence

Night Shift (#360) retained the production gym photograph, entry point and protected-link prompts because the study starts signed in. Reviewed the visitor page and signed-in error recovery in Chromium at 390 and 1280 px in both themes. `test_local_sign_in_sign_out_navigation_and_theme` checks the 403 login action and 404 destinations after logout.

`test_local_sign_in_sign_out_navigation_and_theme` checks that `/` returns HTTP 200 and that Sign in with Google points exactly to `/auth/login`. It clicks that link, completes the local OAuth callback and checks the Local heading and Dashboard breadcrumb.

The new-account cases of `test_official_program_discovery_from_programs` click Sign in with Google at 390 and 1280 px, see the Local heading and open Library from Main. The existing account’s private Program returns HTTP 404 to the new account.

## Other evidence and remaining checks

`test_login_and_session_are_isolated_between_apps` completes a local login after a second app redirects to its own Google client and callback. `test_google_login_replaces_pre_authentication_session` checks the original credentials at a simulated exchange and a fresh user-only cookie. `tests/test_web_flows.py::test_signed_out_dashboard_addresses_hide_training` checks the public landing page at `/`, a 403 login prompt at `/u/dash` and no private Program or Workout names on either page. Existing web flows exercise callback state validation and authenticated dashboard rendering. Live Google provider sign-in remains untested. `test_failed_sign_in_leaves_no_account_and_allows_fresh_login` interrupts local callback delivery or commit and checks no new account exists on a fresh SQLite connection. A fresh login reaches the dashboard with one saved account.

In `tests/test_http_errors.py`, `test_anonymous_visitor_sees_not_found_page` checks the 404 offers sign-in without opening a session. `test_error_page_survives_unavailable_identity_database` checks that a signed-in visitor still gets a 404 with sign-in and Browse Exercises when account lookup fails, and that the database session is released. These checks use a local session cookie and SQLite.

[Before Night Shift](../night-shift/README.md) records the passing access and Dashboard journeys and both themes at 390 and 1280 px. The comparison checklist tracks pending redesign checks by issue.
