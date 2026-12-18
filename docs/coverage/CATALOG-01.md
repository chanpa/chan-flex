# CATALOG-01

## Current browser evidence

—

## Other evidence and remaining checks

`test_saved_programs_are_private_and_independent_of_personal_programs` checks repeated saves and removes, cross-account isolation, current publication content, and independence from the personal Programs list. `test_official_program_discovery_from_programs` checks save and remove controls and return to filtered Discover at 390px and 1280px. `test_update_and_withdraw_require_current_review` sees Unavailable on Saved during withdrawal and opens the republished plan from the original saved link. `test_saved_orders_each_source_by_name_then_shows_unavailable` checks interleaved names in Saved. Official links precede live Community links, each sorted by name ignoring case. After withdrawal the bookmark appears below them with its name, author and Remove action but no description or preview link. Mixed-source order has HTTP coverage only. `test_saved_community_listing_opens_latest_and_can_be_removed` checks Save and Remove on fresh SQLite connections after commit failure, lost redirects and retries. PostgreSQL failure injection remains untested.
