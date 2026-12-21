# PLAN-12

## Current browser evidence

`test_supplementary_workout_settings` verifies that manual starts keep placement but hide interval, date and count controls. It selects a Program for counting finishes, saves a separate weekday recommendation using the keyboard and pointer, and switches to fixed weekdays with an invalid interval hidden and disabled. At 390px and 1280px, it confirms a reset keeps the saved weekday and clears the first due date and preferred placement.

`test_manage_supplementary_reminder` saves a three-day rule, opens Reminder options, defers until tomorrow, expands Upcoming and disables the reminder. Compared reminders at 390×844 and 1280×900 in light and dark Chromium (#378). Dashboard rows include estimated minutes when the prescription permits, a labeled play button and an options menu. On demand has a separate disclosure. Pair workouts stays beside each eligible Regular Workout.

## Other evidence and remaining checks

`test_private_and_recommended_schedule_summaries` checks each successful HTTP response for the private and public summaries separately. Every day appears under My schedule and Every week under Suggested schedule. Count summaries show the number of regular workouts. The public form omits private scope and dates. After disabling reminders, the private summary shows Manual only even when the publication recommends a placement.

`test_interval_across_midnight_and_clock_change` checks late and early finishes, empty logs, local midnight, the spring clock change and deletion. `test_fixed_dates_actions_and_restart` checks a two-week interval, fixed weekdays, first date, skip, snooze, pause, resume, restart and reset. `test_count_sources_partial_and_standalone` checks two placements, each source scope, partial sides, a Library start and finish, an empty finish, deletion and the Library placement chooser. `test_oldest_first_manual_archive_and_no_invented_history` checks one start per placement and no fabricated history. `test_review_supplementary_defaults` checks private links and dates, changed rules, and both adoption choices.

`test_dashboard_visit` starts independently in Chromium and verifies both interval reminders stay due. PostgreSQL remains unverified locally.

`test_same_name_reminders_credit_selected_day` verifies that finishing the second same-name copy moves only that reminder to Upcoming. This case uses HTTP.

`test_catalog_credits_only_chosen_schedule` checks both due dates after independent training and a three-day advance for only the chosen Program. `test_catalog_workout_actions` repeats this choice at 390 and 1280 pixels and verifies one Upcoming and one Due. Local catalog checks use SQLite. PostgreSQL remains unverified locally.

`test_tendon_placement` sets three-day and five-day intervals for Knee in two Programs. A standalone finish leaves both due on March 23. Choosing Upper / Lower moves only its reminder to March 28. Both finishes preserve every next Regular Workout.
