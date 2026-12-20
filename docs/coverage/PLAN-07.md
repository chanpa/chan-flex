# PLAN-07

## Current browser evidence

—

## Other evidence and remaining checks

`tests/test_seed_programs.py::test_local_sign_in_can_open_and_start_ordered_sample_workouts` runs `make reset` against a disposable SQLite database with `ENV=production` in the shell, signs in as Local Developer, opens all ten sample Programs and 26 ordered Workouts, checks a low-volume prescription and starts it. `test_reseeding_preserves_edited_workout_and_archived_program_for_owner_only` checks saved edits, archived plans, Active Sessions and account isolation after a rerun. `test_official_previews_are_available_without_personal_copies` checks a changed local Workout note stays private. The sample Programs also remain available from the independently published catalog. `test_sample_and_followed_workouts_start_with_the_same_ordered_prescriptions` starts all 26 samples and their followed equivalents. `test_reseeding_preserves_edited_walk_and_finished_cardio_result` verifies the same Program, Workouts, edited 25-minute walk, Run and Finished Session retain the original 20-minute prescription and 1,100-second result after reseeding. The reset and reseed journey uses SQLite and ASGI. Browser verification of that journey remains open.

`test_sample_requires_exact_catalog_name_even_with_official_fallback` runs the seed command with only Outdoor Walking (Official) available. It checks the missing-name error and unchanged Program links, then restores the exact name and verifies the original sample URL and Exercise link. The seed command keeps stable IDs and skip rules. Personal Program creation resolves the required catalog names in one batch and installs Workouts through the same path as Follow and Adopt. This recovery check uses SQLite and HTTP only.

`test_every_official_position_fits_one_complete_setup` reads back all seeded plans, independently checks every position with each setup, and compares choices, targets, notes and requirements with the publication. `test_official_guidance_from_discovery_to_follow` checks matching sample progression.

`test_one_definition_reaches_discover` seeds a new movement without a sample reference and opens it in Discover. `test_seeding_one_selection_preserves_its_definitions` and `test_first_selection_wins_and_reruns_preserve_ids` check both partial selections against historical fixtures in both orders. `test_make_reset_recreates_the_expanded_core_first_catalog` checks the complete seed and stable IDs. These checks cover SQLite only.

`test_make_reset_recreates_the_expanded_core_first_catalog` checks the full local catalog. `test_runtime_provisions_official_exercises` checks production installs every active key without personal Programs. `test_first_selection_wins_and_reruns_preserve_ids` covers additive partial seeds.
