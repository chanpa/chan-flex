# PLAN-12

## Current browser evidence

### Schedules and visits (#439)

In both themes, `test_schedule_propagation` opens due and upcoming actions
from Dashboard and Current, then checks the private and suggested weekday
controls and cancels Reset. `test_reminder_open_before_enhancement` edits
the interval while the script loads and saves the same three-day interval
after the disclosure moves to the dialog. With a saved two-day interval,
Reset stays unavailable until the handler loads. Cancel restores focus and
sends no POST. Only Save submits the reminder. With scripting off,
`test_dashboard_visit` finds the warning and native Reset together. `test_manage_supplementary_reminder`
checks Edit reminder, postponing until tomorrow and disabling reminders.

### Dashboard and Current (#438)

`test_training_propagation` opens Schedule from both views and checks focus
after Escape. `test_dashboard_visit` pairs Practice before Lift, omits the
other placement and checks that both finished attempts appear in recent
history and the selected date. Lift remains the completed scheduled Workout
and Pull becomes next.

### Program details and Runs (#436)

`test_tendon_health` chooses initial reminders and opens the saved
interval and date from the placement. `test_restore_one_recommendation`
restores one recommendation and verifies both Workouts’ separate cadence,
interval and first date after adoption.

### Program editor (#435)

`test_program_template_and_library_copy` assigns a Library placement to
Monday, removes it and undoes removal. Replacing the populated draft and
undoing restores the four ordered choices, Monday assignment, duration,
setup, recovery and progression. The saved Program still shows Monday.
`test_program_rotation_and_schedule` checks that changing a placement to
Supplementary removes it from the Regular weekday choices.

`test_dashboard_visit` checks that the reminder count and Pair workouts action fit on one row at 320 px on Dashboard and Current. The compact Current card uses a 50 px cover.

`test_supplementary_workout_settings` opens My schedule and verifies that manual starts keep placement but hide interval, date and count controls. It selects a Program for counting finishes, saves a separate weekday recommendation using the keyboard and pointer, and switches to fixed weekdays with an invalid interval hidden and disabled. At 390 and 1280 px it checks the reset warning, cancels and verifies focus and the saved date. Confirming the reset keeps the saved weekday and clears the first due date and preferred placement.

`test_manage_supplementary_reminder` saves a three-day rule at 390 and 1280 px. It opens Reminder options by keyboard, checks the icons, skip explanation and date field, and verifies that Escape restores focus. Edit reminder opens the saved three-day interval. The test defers until tomorrow, expands Upcoming and disables the reminder.

`test_dashboard_visit` opens Pair workouts by keyboard and verifies focus on opening and after Escape. The test checks that Plan this visit fits horizontally and Start visit stays visible at 320, 390 and 1280 px. It places Practice before Lift, omits the other placement and checks that the estimate drops from nine to six minutes. Without JavaScript it opens Reminder options, follows Edit reminder to the saved interval and checks the schedule and visit controls.

`test_tendon_health` starts Knee Tendon Conditioning by its Workout and Program names and verifies that only its due date advances. The other reminder and strength return date stay unchanged.

## Other evidence and remaining checks

For #439, `test_interval_across_midnight_and_clock_change` checks that
deleting an early finish changes April 1 back to March 31.
`test_fixed_dates_actions_and_restart` checks snooze, skip and one reminder
after resuming. `test_count_sources_partial_and_standalone` checks qualifying
finishes from a selected Program and deletion of that result.

`test_same_name_reminders_credit_selected_day` checks the Program and Workout names on reminder links and Start actions. Finishing the second copy moves only that placement to Upcoming. The pulse icon and the placement of the Program name below the Workout are visual checks.

`test_private_and_recommended_schedule_summaries` checks each successful HTTP response for the private and public summaries separately. Every day appears under My schedule and Every week under Suggested schedule. Count summaries show the number of regular workouts. The public form omits private scope and dates. After disabling reminders, the private summary shows Manual only even when the publication recommends a placement.

`test_interval_across_midnight_and_clock_change` checks late and early finishes, empty logs, local midnight, the spring clock change and deletion. `test_fixed_dates_actions_and_restart` checks a two-week interval, fixed weekdays, first date, skip, snooze, pause, resume, restart and reset. `test_count_sources_partial_and_standalone` checks two placements, each source scope, partial sides, a Library start and finish, an empty finish, deletion and the Library placement chooser. `test_oldest_first_manual_archive_and_no_invented_history` checks one start per placement and no fabricated history. `test_review_supplementary_defaults` checks private links and dates, changed rules, and both adoption choices.

`test_dashboard_visit` starts independently in Chromium and verifies both interval reminders stay due. PostgreSQL remains unverified locally.

`test_catalog_credits_only_chosen_schedule` checks both due dates after independent training and a three-day advance for only the chosen Program. `test_catalog_workout_actions` repeats this choice at 390 and 1280 pixels and verifies one Upcoming and one Due. Local catalog checks use SQLite. PostgreSQL remains unverified locally.

`test_tendon_placement` sets three-day and five-day intervals for Knee in two Programs. A standalone finish leaves both due on March 23. Choosing Upper / Lower moves only its reminder to March 28. Both finishes preserve every next Regular Workout.
