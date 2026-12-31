# PLAN-09

## Current browser evidence

### Program details and Runs (#436)

`test_community_revision_withdraw_and_republish_on_phone_and_desktop`
restores the older of two copies, retains its name, personal note and Monday
assignment on Keep, then checks the published name and notes and cleared
assignment on Adopt. The second archived copy still has revision one notes.
`test_past_programs` follows the earlier Run into Progress.

### Program editor (#435)

`test_program_template_and_library_copy` previews a catalog Program,
checks its cover and appends Discover and Library Workouts. After saving
the Program it renames a placement and follows Library source to the
original address and unchanged Workout name.

### Publication review (#431)

At 390 and 1280 px in both themes, `test_publication_propagation` compares
the original, edited and restored designs. The reader sees a single published comparison and three private restart
sections, then cancels back to the same personal copy. Keep my copy returns
from a Workout source comparison without adopting changes.
`test_community_revision_withdraw_and_republish_on_phone_and_desktop`
checks the private name, notes and schedule through Keep, then explicitly
adopts the reviewed version.
Submitting an expired review shows the comparison warning. After
withdrawal the same choice warns that the update is unavailable.
Cancel still returns to the personal copy in both cases.

### Previews and bookmarks (#430)

`test_follow_restore_and_start_a_catalog_program_on_mobile_and_desktop`
opens the restored personal copy. `test_catalog_workout_actions` checks
the separate copy, Program placement and independent training paths.

`test_discover_and_train_with_setup` verifies the preselected Bench Press in the personal copy’s equipment dialog, explores a Bodyweight setup and closes without changing the saved selection. It then verifies the prescription and active Exercise against the original setup.

For #388, `test_follow_restore_and_start_a_catalog_program_on_mobile_and_desktop` and `test_catalog_workout_actions` compare the image in the Discover preview with the image on the new personal Program or Workout. `test_tendon_health` checks the six routine thumbnails in order after Follow. These checks passed in Chromium at 390 and 1280 px.

For #367, `test_follow_restore_and_start_a_catalog_program_on_mobile_and_desktop` follows inside the dialog and revisits the direct URL for fresh, restore and open actions. `test_discover_and_train_with_setup` checks that the preview’s private setup reaches the personal copy.

`test_past_programs` checks the archived catalog copy under Programs → Archived at 390px and 1280px, restores it with Keep my plan and finds the edited copy in Current.

`test_discover_and_train_with_setup` exercises the Barbell and Dumbbell setups at 390 and 1280 px in Chromium on fresh and upgraded SQLite installations. All eight cases check the suggested preference before following and on the new personal copy, then switch Bench Press to the other setup and verify the choice after reload.

`test_follow_restore_and_start_a_catalog_program_on_mobile_and_desktop` follows a listing, stops, sees fresh and restore choices, restores the same copy, returns through the Already following link, and starts a copied Workout directly from its Program row at mobile and desktop widths. `test_community_revision_withdraw_and_republish_on_phone_and_desktop` starts fresh, restores the older of two copies and saves My Personalized Copy through Edit Program. The heading changes at the original address.

`test_follow_restore_and_start_a_catalog_program_on_mobile_and_desktop` previews Dumbbell Bench Press, follows, restores and selects it during training at both widths.

For #373, `test_discover_and_train_with_setup` opens the placement after following, verifies its preferred alternative and returns to start the same choice. `test_past_programs` checks the previous Run remains selectable after restoration.

## Other evidence and remaining checks

### Publication review (#431)

`test_adoption_retries_preserve_finished_session_and_old_workout` checks
history retention. `test_review_adopts_alternative_in_one_program_with_schedule_choice_and_history`
checks selective adoption on a copied Workout.

For #388, `test_official_covers_follow_the_preview` checks the Program and day covers for Push / Pull / Legs and Tendon Health, including the wrap from cover 5 to 0 and independent copies of Legs and Knee. `test_official_cover_defaults_respect_explicit_zero` verifies that a published Workout cover of 0 survives Follow and Copy and that repeating Follow keeps a personal Program cover of 0. `test_official_upgrade_review_preserves_history` checks that the default cover causes no reported edit, Keep retains it and Adopt preserves a privately changed cover. These checks use HTTP and SQLite.

A manual comparison against `catalog.js` and `data.js` at `c093222` matched all 11 Official Program covers and the 32 Workout covers, both as placements and as standalone listings. The source templates and publication snapshots were unchanged after resolving the images.

`test_setup_uses_reviewed_options_in_new_and_existing_copies` checks compatible choices across copies.

`test_preview_starts_fresh_once_and_keeps_archives_and_history` checks both sources use revision 2, preserve both archives and their Finished Sessions and open one current copy on retry. `test_preview_scopes_matching_listing_ids_by_source` checks matching IDs across sources cannot mix copies. `test_withdrawal_blocks_preview_confirmation_but_allows_personal_restore` submits the rendered fields after a revision changes. Withdrawal on another connection blocks both preview actions. Personal Keep preserves private notes, the Friday assignment and revision 1. This withdrawal check has HTTP coverage only. `test_two_accounts_follow_and_edit_independently` verifies separate ownership, private edits and direct-address privacy (PLAN-01–02, ACCESS-02). `test_followed_workout_and_runs_keep_prescription_and_history` verifies ordered Workouts and repeated Exercise occurrences, guidance, both note levels, duration, targets and units, the Active Session archive guard, historical Run membership, a new unstarted Run on restoration, separate Workout archives, the latest publication on starting fresh, and selecting between archives (PLAN-03–06, SESSION-01). `test_failed_follow_leaves_no_program_and_can_be_retried`, `test_concurrent_follow_opens_one_copy`, and `test_follow_restore_race_keeps_archive` cover rollback and both commit orders for follow and restore on SQLite. Hosted PostgreSQL concurrency remains unverified. `test_two_accounts_reuse_the_official_exercise_without_changing_the_custom_one` checks both occurrences in each copy use the same compatible Official fallback and preserve the custom name, owner and description. `test_follow_resolves_cardio_when_the_published_name_is_taken` covers creating the fallback and rejecting a second collision. `test_publication_preserves_choices_until_follower_starts_fresh` checks independent copies across publication revisions. `test_failed_adoption_preserves_plan_and_allows_exact_retry` retries Adopt concurrently after Exercise resolution is repaired. Revision 2 clears both reviewed assignments and installs the two options at one position with their individual 4 × 9 and 3 × 5 targets. `test_sample_and_followed_workouts_start_with_the_same_ordered_prescriptions` compares each started sample and followed copy by day, Workout name and ordered prescription. `test_discover_matches_each_position_and_follow_keeps_options` verifies both strength options in order with separate targets and notes before the next cardio position. No shipped sample contains alternatives, so the latter uses an Official Program fixture. `test_update_and_withdraw_require_current_review` opens the follower’s original copy during withdrawal and after the renamed plan returns. `test_cardio_alternative_comparison_ignores_target_order` publishes a reordered mapping after an intervening revision and sees no changes in preview or restart. A subsequent 5 to 6 km target change names only the Bike alternative on both screens. This comparison has HTTP coverage only. `test_update_and_withdraw_require_current_review` also verifies that a direct Follow during withdrawal returns 404 even with an existing copy. Following after republication reopens that copy. `test_public_actions_recheck_withdrawal_after_preview` checks refusal before the first copy. Direct requests use HTTP on SQLite. `test_two_accounts_follow_and_edit_independently` checks that reopening the preview replaces Follow with a link to the exact copy returned by the redirect. `test_official_guidance_from_discovery_to_follow` follows the ten Official Programs with Regular Workouts and checks the saved source, progression and nullable rest days against the reviewed plan.

For both Official and Community listings, `test_preview_offers_only_my_copies` opens a preview while another account follows the same listing. It checks two personal Restore forms and Start fresh, then reloads to see only the new personal copy and retries Follow. This cross-account comparison runs over HTTP on SQLite. The Program Catalog selects the author’s original, a current copy or the user’s archives. The route no longer selects copies, and Follow no longer constructs an Official snapshot or picks a storage column.

`test_cardio_choices_match_across_previews_and_follow` reloads the follower’s own publication preview. Walking and Swimming remain alternatives in that order before Cycling. The copied positions, option indices, linked Exercise equipment, target maps, saved units and notes match the reviewed options. `test_cardio_alternative_comparison_ignores_target_order` still isolates a change to the Bike alternative. These mixed targets have HTTP coverage only.

`test_follow_and_adopt_preserve_repeated_exercise_and_alternative` reloads the Community Workout after Follow, publication and Adopt. It checks the same Exercise link on either side of the alternative, ordered notes, rest and separate targets with matching unit labels, including “1 set” for the final 12 reps. The original Workout keeps 3 × 5 until Adopt replaces it with a new Workout prescribing 3 × 6. This combined journey uses HTTP on SQLite only. Personal Program creation chooses which Exercise IDs to reuse or create before installing Workouts. Follow and Adopt pass the listing and retain their own locking and source attribution.

`test_official_upgrade_review_preserves_history` checks the existing plan, session and Run stay intact across repeat upgrades. `test_sample_and_followed_workouts_start_with_the_same_ordered_prescriptions` compares new followers’ captured options against every fresh sample.

`test_publication_excludes_personal_selections_and_training` starts the author’s next Workout with a switch available and a separate follower’s copy with options open and no generated sets. This two-account check uses HTTP.

`test_setup_is_private_to_a_personal_program` changes the suggestion on Follow, rejects invalid and cross-account changes, preserves a later change through repeat Follow and clears it. These cases use HTTP.

`test_upgrade_only_binds_unique_shared_exercises` checks Official options and alternatives carry IDs and revisions. It checks a Community choice ignores a same-name private row and leaves missing and ambiguous alternatives unresolved. `test_restart_and_adoption_keep_reviewed_alternatives_and_records` checks both sources retain cues, unknown requirements and separate option links across follow, restore and adoption. Live PostgreSQL upgrade remains unverified.

`test_official_follow_rejects_two_compatible_seed_rows` rejects an ambiguous Official alias. `test_legacy_cardio_cannot_bind_to_wrong_activity_or_measurement` rejects metre targets for cycling even with no activity or a matching one. `test_edit_copied_swim_keeps_reviewed_units` adds a 500 m target after the catalog changes to cycling and verifies the sharing preview.

`test_upgrade_preserves_pre_setup_copies_after_catalog_rename` upgrades SQLite from before equipment setup. After a catalog rename and instruction edit, both Official and Community copies retain their original name and cue with unknown requirements. A personal Workout still follows the catalog.

`test_upgrade_only_binds_unique_shared_exercises` and `test_legacy_equipment_and_case_survive_community_follow` reject a dumbbell option matched to a barbell Exercise and retain published capitalization with a verified shared ID. The upgrade and `test_follow_resolves_cardio_when_the_published_name_is_taken` keep the Official alias out of the prescribed label. `test_review_shows_changed_alternative_requirements` checks the preview and restart review show the same equipment change.

`test_upgrade_only_binds_unique_shared_exercises` retains a saved machine category when the catalog has none and rejects an obsolete category. `test_republish_legacy_machine_with_unknown_requirements` follows a Community plan and verifies the republished option and reviewed Exercise both retain machine while requirements stay unknown. `test_legacy_follow_rejects_unicode_casefold_collision` rejects a follow with shared Straße and STRASSE matches.

`test_adopt_reviewed_exercise` rejects a missing selection revision and stale add and replacement requests, including malformed sets. It keeps the original cue, description and video until adoption and rejects stale adoption. After withdrawal the Workout shows the adopted details, the ongoing Session keeps its starting cue and both active and finished views mark the listing unavailable without linking it. Progress retains the logged 42 kg result. `test_exercise_consent_across_alternatives` keeps a follower’s reviewed cue after withdrawal. Exercise revision adoption has HTTP coverage only.

`test_review_shows_changed_alternative_requirements[author]` swaps same-name alternatives and checks both the revision comparison and restart review identify the removed and added Exercises by reviewed author.

`test_followed_workout_and_runs_keep_prescription_and_history` checks a fresh follow leaves Intervals out of Library. `test_official_upgrade_review_preserves_history` upgrades twice, checks 5×5 A stays out of Library and resumes the same placement and session. Keeping the copy preserves its original title. Adopting the update shows 5×5 A · Bench and Row.

`test_setup_uses_reviewed_options_in_new_and_existing_copies` checks all three new setups on Official and Community copies, both at Follow and when saving a preference later. A catalog correction removes a rope and fills an unknown list. The copied Workout retains those reviewed requirements and the bar on Pull-Up. The active Exercise link identifies the compatible floor, anchored band or cable press. These choices have HTTP coverage. The browser follow and switch journey covers Barbell and Dumbbell.

`test_timed_choice_publication_and_review` follows a Community plan and checks the active choice still shows 35 seconds, 10 kg and Separate after publication changes. This case has local SQLite coverage. Live PostgreSQL remains unverified.

`test_supplementary_only_publication_and_private_copy` follows an optional listing and checks that publishing a new Regular Workout leaves the existing copy unchanged. Local checks use SQLite. Live PostgreSQL remains unverified.

`test_supplementary_only_publication_and_private_copy` checks that following starts with all followed Programs counted and adopting a mixed revision changes the default to this Program. `test_restore_one_of_two_placements` sets independent rules on two copies of one Library Workout and retains the unchecked date. These checks use SQLite. PostgreSQL remains unverified locally.

`test_reports_and_copies_across_workout_revisions` checks a reader’s original Library copy after withdrawal and republication. `test_public_workout_excludes_placement_and_preserves_history` records 137 kg on a placement of a copy and reopens that result after withdrawal. Local Workout publication checks use SQLite. PostgreSQL remains unverified locally.

`test_catalog_placement_picker` adds a published Workout without creating a Library entry. `test_catalog_workout_actions` changes the role and name of two such copies independently of the listing. Local catalog checks use SQLite. PostgreSQL remains unverified locally.

`test_tendon_workouts` saves all six bookmarks and checks they survive a repeated upgrade. `test_tendon_placement` adds Knee to Full Body A/B and Upper / Lower with manual starts, checks the same ten Programs remain and denies a second account access to the placement and destination.

`test_tendon_follow` rejects invalid selections, intervals and dates. It reopens a copy with four manual routines and two private schedules, verifies the recommended values for later activation and checks that another account cannot read the copy or its Session. `test_tendon_workouts` adds each routine to Full Body A/B without following Tendon Health.

Local Tendon Health checks use SQLite. Browser checks use Chromium at 390 and 1280 pixels. PostgreSQL remains unverified locally.

`test_follow_creates_the_same_exercises_as_default_seeding` compares Exercise IDs and keys after follow and seed. `test_reserved_choice_reuses_bound_id_after_rename` maps a reviewed Wall Sit to the existing renamed choice, retaining the reviewed name and seconds. `test_follow_resolves_cardio_when_the_published_name_is_taken` starts the correct intervals even with contributions occupying both historical spellings.

`test_discover_and_copy_installed_exercises` follows Full Body A/B and copies Knee Tendon Conditioning on SQLite and PostgreSQL. Both kinds of Workout use installed IDs and leave the Exercise ID set unchanged.

`test_follow_original_official_name_after_correction` follows a legacy Program using its original Dumbbell Bench Press name. The copy keeps the local ID and reviewed bench requirement without adding the reserved ID. On both databases `test_correction_preserves_reviewed_workout_choices` copies an Official Workout before and after the rename and both choices reference the same ID. The legacy follow case uses SQLite.

`test_retirement_preserves_community_program` rejects a fresh follow and previously reviewed adoption with HTTP 409. Keeping the archived copy succeeds. Retirement-specific checks use service and HTTP tests only.

For #369, `test_community_revision_withdraw_and_republish_on_phone_and_desktop` checks separate published, private and replacement details. Cancel and Keep leave the copy and Monday assignment intact. Confirm adoption updates the same copy and clears the assignment. `test_publish_workout_variation_on_phone` reopens a reader’s copy with its credited swimming alternative while the public address returns 404.

Compared the Program preview and restart at 390×844 and 1280×900 in light and dark Chromium. The study has Program details and a Run menu. Production adds the revision comparison before Workouts and gives the restart decision a dedicated page. Published and private changes stack on phones and sit side by side on desktop.
