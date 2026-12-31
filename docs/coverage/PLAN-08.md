# PLAN-08

## Current browser evidence

### Integrated verification (#447)

`test_empty_collection_propagation` checks the search prompt, zero count,
No matches heading and Clear filters on Discover Programs in both themes.

### Active Session entry and navigation (#443)

`test_catalog_workout_actions` exercises catalog starts at both widths.
`test_active_navigation_propagation` checks the shared start conflict and
named return to the same attempt from a personal Workout. Catalog retry
after withdrawal remains covered at the HTTP boundary.

### Workout details and next targets (#437)

`test_workout_propagation` changes the muscle disclosure in an Official
Workout template, an independent Workout and a Supplementary placement. It
checks the shared strength target text on the direct Discover page and both
versions of a source comparison.

### Program details and Runs (#436)

`test_program_propagation` checks the equipment inventory in Discover
filters and in direct and fetched Program previews. `test_program_preferences`
saves Barbell, discards Bodyweight and reopens the meter.
`test_discover_and_train_with_setup` checks preselected targets,
missing equipment and the preferred Exercise in training.

### Workout editor (#434)

`test_mixed_draft` applies a template and undoes it in a personal and
a nested draft. It checks the original draft ID, load and coaching note.
`test_personal_template_undo` returns from a nested Exercise by Back,
restores focus, undoes replacement and later saves a separate copy with
the two original rep targets.

### Draft pickers (#432)

`test_picker_propagation` searches for Beginner and Full Body, previews
Official and personal results, keeps the unsaved name on Back and restores
it after applying and undoing the personal template. `test_apply_workout_template`
and `test_program_template_and_library_copy` follow Cover 3 from the
rendered Official result into the preview and draft.

### Publication review (#431)

At 390 and 1280 px in both themes, `test_publication_propagation` compares
the original, edited and restored designs. Variations of Beginner 5×5 and Full Body A retain Chan Flex credit in
both author previews. The shared source credit reaches both published
plans and the Workout template picker.

### Previews and bookmarks (#430)

`test_official_program_discovery_from_programs` checks the Official
destinations. `test_program_preview_alternatives` expands the Workout
sequence, muscle focus and vertically ordered alternatives.

### Collection results (#429)

`test_official_program_discovery_from_programs` checks all eleven visible
headings, Official badges and exact preview paths for new and existing
accounts at 390 and 1280 px. `test_program_filters_keep_multiple_goals_and_equipment`
checks the count changing from zero to one and removes Endurance while
keeping Strength and both equipment choices. `test_catalog_draft_count_and_empty_reset`
returns all three catalogs from No matches to populated results.

### Collection headings (#455)

`test_collection_heading_propagation` checks the Discover title,
current breadcrumb and creation links across all three catalogs. Direct
Discover previews omit the collection heading. Saved and Published Program
and Workout pages keep the item name at level one.
`test_nested_program_return` checks the return path through the preview.

`test_direct_preview_keyboard_focus` opens saved Program, Workout and Exercise URLs directly at 320 × 568 and 390 × 844. It checks Back to results, the bookmark and both workout disclosures when applicable. Focus clears the pinned actions and navigation.

`test_program_filters_keep_multiple_goals_and_equipment` opens the two-column choices with a keyboard at 390 and 1280 px. Two goals and multiple pieces of equipment persist together. It checks live counts, removing one chip, Escape and Clear all.

`test_workout_preview_alternatives` checks that the compact target and coaching note remain visible above the foldout at both widths. Opening the target with Enter reveals the equipment, numbered instructions and demo. `test_program_preview_alternatives` checks the same equipment disclosure inside a Program.

`test_follow_restore_and_start_a_catalog_program_on_mobile_and_desktop` checks that the Save Program icon sits above Follow, both actions fit in the viewport and Follow is more than twice as wide. After stopping, the test restores and reopens the existing copy.

For #367, `test_nested_program_return` checks revision and weekly frequency, expands Beginner 5×5 A, shows the primary muscle names and opens Goblet Squat. Browser Back preserves names, expansion, scroll and keyboard focus at 320, 390 and 1280 px. Back restores the filtered Official result. Reload checks the goal, progression and filtered breadcrumb. `test_library_layout_and_saved_search` repeats the nested return with Escape from Saved.

`test_ui_screenshots_training` opens Beginner 5×5 with Enter, expands Workout 01, reveals Quads and compares the preview at 390 and 1280 px in both themes.

`test_discover_source_bookmark_and_position` switches Programs and Workouts to Community, checks that Official badges disappear, then switches to Official at 390 and 1280 px. It verifies the last card’s Official badge and opens a visible preview dialog named for that result.

For #364, compared Programs, Workouts and the Program filters in light and dark at both widths. The production dialog scrolls to accommodate multiple goals, equipment choices and the setup inventory. Search submits with Enter or the search button and counts reflect the submitted query.

`test_workout_preview_alternatives` checks the uppercase title at 36 px on a phone and 60 px on desktop, three Exercises, 15 sets, author, revision and notes. The quadriceps diagram sits below the title on a phone and beside it on desktop.

`test_program_preview_alternatives` opens and closes Chest with Enter, then expands both numbered Beginner 5×5 Workouts. Each contains three Exercise positions and restarts numbering at 01. The test reveals and hides muscle names, checks vertically stacked squat options separated by “or” at 390 and 1280 px and expands the instructions without horizontal overflow.

`test_workout_preview_alternatives` checks the same vertical separation for the shoulder presses, their targets, distinct rest periods, equipment, coaching note and demo links. It expands four numbered steps and checks the list uses the full option width without horizontal overflow.

`test_catalog_workout_actions` checks one Discover column at 390 px and three at 1280 px, Chan Flex credit and a filtered preview. It checks at least 12 px between the three Workout action controls, a visible Add to Program icon and both Create personal copy and Start workout in the viewport. It then starts independently, bookmarks the Workout, copies it and adds it to a Program.

`test_publish_workout_variation_on_phone` copies Full Body A · Squat and Bench, reviews Chan Flex credit and a private swimming alternative, confirms publication, withdraws through Published Workouts and republishes at the original address with frequency advice intact.

`test_setup_inventories` opens the inventory at 390 and 1280 px in Chromium. It checks Bodyweight needs no gear, bands list an anchor and Full gym lists machines and cables. It filters Full Body A/B by Full gym and opens the same inventory on the preview.

`test_discover_and_train_with_setup` exercises the Barbell and Dumbbell setups at 390 and 1280 px in Chromium on fresh and upgraded SQLite installations. It combines search and a preset, clears filters and follows Full Body A/B from the filtered URL.

`test_official_program_discovery_from_programs` checks each visible title, Official badge and exact link for all eleven Programs on both accounts at 390 and 1280 px (44 cards). The 24 unfiltered dialog opens check Chan Flex credit, title, breadcrumb, Workout list and horizontal fit. Tendon Health shows Supplementary Workouts in all four cases. The other ten show Workout sequence in these pairs.

- Existing at 390 px and new at 1280 px open Mentzer-Inspired Low Volume, Full Body A/B, Upper / Lower, Push / Pull / Legs and Everyday Strength.
- New at 390 px and existing at 1280 px open Walk and Build, Core and Balance, Beginner 5×5, Classic Body-Part Split and Power / Hypertrophy Upper / Lower.

The remaining 20 combinations check cards only before filtering. Every case searches by author and weekly frequency, opens Upper / Lower, saves it, restores both filters, clears an empty result and removes the bookmark from Saved. The new account sees no personal Programs and receives 404 for the existing account’s private Program.

`test_follow_restore_and_start_a_catalog_program_on_mobile_and_desktop` previews Dumbbell Bench Press, follows, restores and selects it during training at both widths.

## Other evidence and remaining checks

### Publication review (#431)

`test_publish_followed_variation` verifies source attribution after
validation and update for Official and Community Programs.

### Previews and bookmarks (#430)

`test_official_preview_keeps_repeated_cardio_occurrences_and_notes`
checks repeated positions and notes. `test_tendon_program_preview` covers
the Supplementary-only sequence.

`test_official_guidance_from_discovery_to_follow` checks that the preview says No rest delay when the Official Program has no required wait between workouts.

`test_withdrawn_report_submission_returns_discover_link` checks the themed HTTP 409, recovery link and absence of a stored report.

`test_set_totals_count_each_position_once` checks the published Workout header counts equal alternatives once and shows Varies by choice in place of a set total when they differ.

`test_private_workout_alternative_requires_current_consent` verifies a published alternative's primary chest role takes precedence over the first option's secondary role. `test_workout_publication_is_independent_and_private` verifies no anatomy card appears without muscle data.

`test_official_previews_are_available_without_personal_copies` requests all eleven URLs over HTTP for each account and checks title, Chan Flex credit, Workout order, progression, private note exclusion and denied writes. Anonymous requests return 403. It also checks repeat provisioning and private Program and Workout access. `test_official_preview_keeps_repeated_cardio_occurrences_and_notes` exercises a fixture with ordered cardio occurrences, duration, distance and incline units, and both note levels. `test_official_provisioning_recovers_from_a_partial_sqlite_upgrade` verifies that retrying an interrupted upgrade fills absent listings and reaches the target revision. `test_discover_filters_published_programs` checks combined categories, both inclusive range endpoints, all-required equipment from published occurrences, and six planned weeks versus open-ended. Community publication and its discoverability follow in #118. Hosted PostgreSQL upgrade and live Google sign-in remain unverified. `test_discover_matches_each_position_and_follow_keeps_options` checks feasible equipment per position. `test_missing_listing_rejects_preview_and_catalog_actions` verifies 404 for an unknown preview, Save, Remove and Follow. `test_update_and_withdraw_require_current_review` checks that Discover hides the withdrawn link and restores it on republication. `test_cardio_choices_match_across_previews_and_follow` checks an Official preview with a 1:02:03 walk at 4% incline for 5 km, a 500 m swim and a 1:30 ride. The swim keeps its note and saved unit after its live Activity type changes. `test_two_accounts_follow_and_edit_independently` verifies that the Full Body A/B preview offers Follow for that listing. `test_official_guidance_from_discovery_to_follow` checks every template and Discover key against independent goals, experience and frequency expectations, reads each card’s weekly frequency and checks preview progression. The all-ten check runs on SQLite with ASGI and has no browser equivalent.

In `test_preview_offers_only_my_copies` the Official preview excludes another account’s current copy while offering both personal archives. This cross-account case has HTTP coverage only. The Program Catalog supplies the same listing identity and prescription to Discover, preview and Follow.

`test_upgrade_preserves_custom_and_provisions_defaults_once` checks stored requirements on Beginner 5×5 after upgrade. The Official case of `test_verified_requirements_per_option` verifies a legacy Pull-Up needs a bar, incomplete and contradictory options stay unknown and a confirmed empty list remains distinct. Custom treadmill choices show unknown for an empty list or a different machine and show Treadmill for a correct list. The same preview rejects incomplete requirements despite case and spacing differences. A lowercase legacy pull-up without a list remains unknown.

`test_every_official_position_fits_one_complete_setup` verifies each setup separately, original ordering, bench pairs, pulldown and row variants, unique lifts within each day, per-option targets and Beginner 5×5 including the single deadlift set. `test_setups_reject_mixed_paths_and_extra_equipment` rejects mixed-only paths, unknown requirements, pull-up bars, steps, cables and machines.

`test_official_revisions_survive_migration_round_trip` compares the IDs, current revisions, published snapshots and revision histories of all eleven unmodified Official listings before and after a SQLite downgrade and re-upgrade. `test_official_update_renders_offline_sql` checks both directions for SQLite and PostgreSQL, including restoration before the history column is dropped. Live PostgreSQL migration remains open.

`test_setup_filters_require_one_verified_option_at_every_position` checks both publication sources over HTTP. For Barbell and Dumbbell, a lone Pull-Up, unknown requirements and a plan requiring both types of weights fail. Verified alternatives qualify each setup. A category match on a different option cannot satisfy the filter.

`test_upgrade_only_binds_unique_shared_exercises` checks Official options and alternatives carry IDs and revisions. It checks a Community choice ignores a same-name private row and leaves missing and ambiguous alternatives unresolved. `test_restart_and_adoption_keep_reviewed_alternatives_and_records` checks both sources retain cues, unknown requirements and separate option links across follow, restore and adoption. Live PostgreSQL upgrade remains unverified.

`test_upgrade_only_binds_unique_shared_exercises` leaves metre targets unresolved when the shared Exercise uses kilometres, both with and without a matching activity. `test_cardio_choices_match_across_previews_and_follow` checks missing, partial and empty unit maps keep a 500 distance target unitless through training and history while the recording field shows metres.

`test_setup_filters_require_one_verified_option_at_every_position[official]` checks that separate choices meeting the category and setup cannot qualify a position together. It rejects a lone Pull-Up, unknown requirements and a cable movement needing a rope under all three new setups. Bodyweight, bands with anchors and resistance machines each have positive cases. The category combinations have HTTP coverage only.

`test_official_timed_plank_and_two_sides` checks a fixture Official preview shows 20 seconds, 3 kg and Separate. This case has local SQLite coverage. Live PostgreSQL remains unverified.

`test_supplementary_only_publication_and_private_copy` excludes an optional plan from frequency results and separates optional Workouts from Regular frequency in a mixed preview. Local checks use SQLite. Live PostgreSQL remains unverified.

`test_restore_one_recommendation` opens a fixture Official preview on a phone and finds both three-day recommendations before a Regular Workout. These checks use SQLite. PostgreSQL remains unverified locally.

`test_official_workout_can_be_copied_independently` opens Full Body A · Squat and Bench after a fresh migration and checks Official and Chan Flex credit, alternative separators and dumbbell requirements. Local Workout publication checks use SQLite. PostgreSQL remains unverified locally.

`test_private_workout_alternative_requires_current_consent` finds a Community Exercise by name, rejects a mismatched source and setup, and verifies that a dumbbell alternative fits. `test_catalog_workout_actions` searches Official Workouts by author with a setup and checks fit on mobile and desktop. Local catalog checks use SQLite. PostgreSQL remains unverified locally.

`test_tendon_workouts` finds all six Official tendon routines under each of the five equipment setups and checks every alternative’s equipment and instructions in the preview. `test_tendon_discovery` opens all six Bodyweight previews at 390 and 1280 pixels.

`test_tendon_program_preview` finds Tendon Health under All levels with each of the five equipment setups. It checks all six recommendations, alternatives, timed targets, rest and progression.

Local Tendon Health checks use SQLite. Browser checks use Chromium at 390 and 1280 pixels. PostgreSQL remains unverified locally.

`test_official_workout_names_match_programs_and_preserve_snapshots` compares the standalone titles with the Official Programs and sample templates. For renamed Workouts it checks that both catalog revisions retain the old titles and only the names changed.

`test_discover_and_copy_installed_exercises` opens Discover as the first account on SQLite and PostgreSQL and checks every installed Exercise link before following Full Body A/B or copying Knee Tendon Conditioning.

On SQLite and PostgreSQL, `test_retirement_requires_coordinated_official_alternatives` rejects a retired Wall Sit alternative in Tendon Health and then in its independent Workouts. Replacing the current choices passes while the old revisions retain Wall Sit. Retirement-specific checks use service and HTTP tests only.
