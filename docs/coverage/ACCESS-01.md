# ACCESS-01

## Current browser evidence

### Integrated verification (#447)

`test_main_navigation_propagation` verifies that the visitor still sees
Google sign-in and no private navigation while signed-in labels change and revert.
`test_sign_in_propagation` follows a temporary mark through the header, landing
hero and login-required action while Go Home and Browse Exercises keep their links.

### Site shell and account controls (#428)

`test_landing_and_shell_layout` checks both sign-in links stay in view
without Main while fonts load and at 150% text. At each width and in each
theme `test_main_navigation_propagation` also checks the visitor has no
private navigation. `test_local_sign_in_sign_out_navigation_and_theme`
checks the Google and login-required links target `/auth/login` and that
a missing page offers Go Back and Browse Exercises.

Night Shift (#360) retained the production gym photograph, entry point and protected-link prompts because the study starts signed in. Reviewed the visitor page and signed-in error recovery in Chromium at 390 and 1280 px in both themes. `test_local_sign_in_sign_out_navigation_and_theme` checks the 403 login action and 404 destinations after logout.

`test_local_sign_in_sign_out_navigation_and_theme` checks that `/` returns HTTP 200 and that Sign in with Google points exactly to `/auth/login`. It clicks that link, completes the local OAuth callback and checks the Local heading and Dashboard breadcrumb.

The new-account cases of `test_official_program_discovery_from_programs` click Sign in with Google at 390 and 1280 px, see the Local heading and open Library from Main. The existing account’s private Program returns HTTP 404 to the new account.

## Other evidence and remaining checks

### Site shell and account controls (#428)

The HTTP case `test_withdrawn_report_submission_returns_discover_link`
checks a stale report returns 409 and a Return to Discover action in
main content. `test_signed_out_dashboard_addresses_hide_training` checks
that neither the landing page nor the protected prompt shows private names.

`test_login_and_session_are_isolated_between_apps` completes a local login after a second app redirects to its own Google client and callback. `test_google_login_replaces_pre_authentication_session` checks the original credentials at a simulated exchange and a fresh user-only cookie. `tests/test_web_flows.py::test_signed_out_dashboard_addresses_hide_training` checks the public landing page at `/`, a 403 login prompt at `/u/dash` and no private Program or Workout names on either page. Existing web flows exercise callback state validation and authenticated dashboard rendering. Live Google provider sign-in remains untested. `test_failed_sign_in_leaves_no_account_and_allows_fresh_login` interrupts local callback delivery or commit and checks no new account exists on a fresh SQLite connection. A fresh login reaches the dashboard with one saved account.

In `tests/test_http_errors.py`, `test_anonymous_visitor_sees_not_found_page` checks the 404 offers sign-in without opening a session. `test_error_page_survives_unavailable_identity_database` checks that a signed-in visitor still gets a 404 with sign-in and Browse Exercises when account lookup fails, and that the database session is released. These checks use a local session cookie and SQLite.

[Before Night Shift](../night-shift/README.md) records the passing access and Dashboard journeys and both themes at 390 and 1280 px. The comparison checklist tracks pending redesign checks by issue.
