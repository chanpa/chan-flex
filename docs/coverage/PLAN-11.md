# PLAN-11

## Current browser evidence

### Program details and Runs (#436)

`test_community_revision_withdraw_and_republish_on_phone_and_desktop`
compares public changes with private edits, checks that the preview omits
personal notes and confirms the published notes after adoption. A separate
archived copy keeps the first version.

### Publication review (#431)

At 390 and 1280 px in both themes, `test_publication_propagation` compares
the original, edited and restored designs. A keyboard user opens the report on each direct listing and fetched preview.
An empty submission focuses Reason. Each successful submission returns a
receipt without the reason. `test_report_submission_confirmation_on_phone_and_desktop`
checks retry after storage failure and preservation of the first reason.
The same test holds a valid report POST on each listing. Repeating the
submission leaves one request, a busy button with its original name and a
live Saving message. Back from the Program receipt restores the action.

### Previews and bookmarks (#430)

`test_community_revision_withdraw_and_republish_on_phone_and_desktop`
checks the Community listing and separate personal copy.
`test_nested_program_return` reopens the expanded Workout at the same
Exercise link after Back.

At 390 and 1280 px, `test_follow_choose_resume_and_switch_options` checks three “or” separators in a Community preview, expands Workout 01 and opens the reviewed bench press instructions before following. `test_program_preview_alternatives` measures the shared layout on Official Programs. It toggles a numbered Workout with Enter, reveals and hides muscle names, and checks that “or” sits between vertically stacked squat options.

For #367, `test_community_revision_withdraw_and_republish_on_phone_and_desktop` verifies the Community source filter in the direct preview breadcrumb before saving and following. `test_update_withdraw_and_republish_community_listing_on_phone_and_desktop` opens the author’s original from Published.

`test_community_revision_withdraw_and_republish_on_phone_and_desktop` saves and follows, starts fresh, checks two Restore actions without horizontal overflow, restores the first copy and sees the current copy link after republication. `test_update_withdraw_and_republish_community_listing_on_phone_and_desktop` opens the author’s original instead of offering Follow. `test_report_submission_confirmation_on_phone_and_desktop` sees retry guidance without success after a rejected insert at 390px, returns to submit successfully and retries at 1280px with a different reason. One report retains the original reason.

## Other evidence and remaining checks

### Publication review (#431)

`test_community_report_submission_retry_and_stale` and
`test_reports_and_copies_across_workout_revisions` verify independent
revision reports. `test_exercise_bookmarks_and_reports` rejects an obsolete
Exercise revision and the author’s own report.

### Previews and bookmarks (#430)

`test_publication_preview_displays_cardio_alternative_units` checks units
in the reviewed alternatives.

`test_follow_and_adopt_preserve_repeated_exercise_and_alternative` checks repeated prescriptions through updates.

`test_update_and_withdraw_require_current_review` checks the reader sees the report form on a republished Program and the author does not.

`test_publication_preserves_choices_until_follower_starts_fresh` verifies Community choices and the revision comparison. Retained notes and weekday assignments after preview restoration have HTTP coverage only. `test_failed_report_needs_an_exact_match_to_confirm` checks a real uniqueness failure with another reporter, listing or revision, then succeeds after repair. `test_report_can_be_retried_after_write_lock` holds a SQLite write lock, verifies HTTP 503 with retry guidance, no confirmation and no report, then releases the lock and saves one report. `test_concurrent_reports_keep_first_reason_and_snapshot` confirms both submissions and finds one immutable report. `test_community_report_submission_retry_and_stale` verifies the first reason and snapshot survive a retry and author edits, rejects the stale revision and records a separate report for revision 2. Report races use SQLite only. `test_cardio_choices_match_across_previews_and_follow` checks Community options against the Official and author previews and reloads the followed positions, targets, units and notes. Missing, empty and partial unit mappings have HTTP coverage only. `test_editing_followed_walk_adds_only_new_target_units` verifies the Community listing shows the same edited targets as the confirmation and restart review.

The Community case of `test_preview_offers_only_my_copies` checks two personal Restore forms, Start fresh and the current copy link after reload, without revealing another follower’s copy. The cross-account check runs over HTTP on SQLite. `test_update_and_withdraw_require_current_review` also checks that the republished preview opens the author’s original Program and omits Follow. A direct Follow as author opens the same original, while a follower returns to their own copy.

`test_legacy_optional_fields_and_mixed_equipment` checks Official and Community previews retain 2 sets × 8 reps without stray rest or notes text. Discover uses historical equipment for a known name, respects a saved override and an explicit equipment-free position, and does not treat an unknown option as equipment-free. Legacy rows have HTTP coverage only.

The Community case of `test_verified_requirements_per_option` distinguishes a confirmed empty list from missing, unsupported and incomplete requirements. Older Community choices lack proof that the author used a seeded Exercise. Even a matching name stays unknown without a saved list. This HTTP check concerns full requirements. Custom treadmill choices show unknown for an empty list or a different machine and show Treadmill for a correct list. The same preview rejects incomplete pull-up and step-up requirements despite case and spacing differences.

`test_setup_filters_require_one_verified_option_at_every_position` checks both publication sources over HTTP. For Barbell and Dumbbell, a lone Pull-Up, unknown requirements and a plan requiring both types of weights fail. Verified alternatives qualify each setup. A category match on a different option cannot satisfy the filter. `test_community_setup_uses_published_requirements_when_catalog_changes` follows a Community plan and starts with the published compatible lift even when the current catalog suggests the opposite. Community setup checks use HTTP only.

`test_publication_keeps_reviewed_exercise_after_rename` checks the preview, public listing and follower’s Workout keep the original cue and Exercise link after a rename. `test_follow_choose_resume_and_switch_options` checks the same bench press instructions on the author preview, follower preview and copied Workout at phone and desktop widths.

`test_exercise_consent_across_alternatives` follows a reviewed swimming alternative and verifies its instructions, description and video link on the copied Workout and Community Program preview after withdrawal. The follower must replace it before publishing a variation. A newcomer still sees the reviewed cue but cannot follow until the author replaces the withdrawn option and confirms a new revision. This withdrawal check has HTTP coverage only.

`test_setup_filters_require_one_verified_option_at_every_position[community]` rejects a Pull-Up, unknown gear and a missing rope and requires a single choice to pass both filters. `test_setup_uses_reviewed_options_in_new_and_existing_copies` checks that the Community preview and copied Workout list the same accessories and that the new setup selects a compatible alternative. These Community cases have HTTP coverage only.

`test_timed_choice_publication_and_review` checks the Community preview and compares a 35-second separate option with a 48-second right-only update. This case has local SQLite coverage. Live PostgreSQL remains unverified.

`test_supplementary_only_publication_and_private_copy` shows the public Supplementary section without a weekly count and keeps it separate when a Regular Workout is added. Local checks use SQLite. Live PostgreSQL remains unverified.

`test_restore_one_of_two_placements` checks that a second account sees three Regular sessions per week alongside three-day and seven-day recommendations. `test_supplementary_only_publication_and_private_copy` compares the original all-Programs count with the new Program-only count. These checks use SQLite. PostgreSQL remains unverified locally.

`test_reports_and_copies_across_workout_revisions` denies an author report, confirms a reader’s first report, hides its reason from the author, rejects the obsolete revision and accepts a new report. The same address returns 404 during withdrawal and shows revision 3 after republication. Local Workout publication checks use SQLite. PostgreSQL remains unverified locally.

`test_retirement_preserves_community_program` and `test_retirement_keeps_training_but_blocks_distribution` identify the retired Exercise on both previews and remove blocked actions. Direct requests to follow, copy, place or start still fail. Retirement-specific checks use service and HTTP tests only.

For #368, `test_report_submission_confirmation_on_phone_and_desktop` checks the revision and privacy notice before submitting a Program report, failed storage and retry, and the retained personal copy. `test_community_report_submission_retry_and_stale` verifies a single fixed weekly frequency remains a single value in the frozen report and stale submissions are rejected. Compared the expanded report form at 390×844 and 1280×900 in light and dark in Chromium. The production disclosure follows the Program details so readers can check the revision before submitting. The reference has no corresponding report form.

For #369, `test_community_revision_withdraw_and_republish_on_phone_and_desktop` verifies that the shared comparison omits the name saved through Edit Program and the follower’s private tempo notes and the withdrawn listing returns 404. The public listing and existing follower link return at revision 4.
