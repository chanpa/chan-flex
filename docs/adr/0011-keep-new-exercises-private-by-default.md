# Keep new Exercises private by default

Personal Exercise creation implemented in #294. Explicit publication follows in #295. Separate the personal Exercise from its reviewed publication so that someone can experiment with a movement and edit its instructions without changing other people's plans.

Preserve the visibility, attribution and identity of existing shared Exercises. Keep unpublished edits private until the author publishes a revision. Archiving personal content preserves training history. Reviewed plans and copied Workouts retain the Exercise details they adopted, extending the snapshot protections in [ADR 0007](0007-preserve-equipment-requirements.md).

## Identity and publication

Names are unique within each person's own Exercises. Two people may choose the same name. Distinguish shared results by public author. Resolve published choices by stable Exercise identity and reviewed revision. For older name-only snapshots use verified shared matches and leave ambiguous references unresolved. Corrections to instructions, description, video or equipment preserve identity. Changing the movement or measurement requires a distinct Exercise.

Before publishing a Program or Workout, review every private Exercise, including alternatives. Offer explicit Exercise publication, replacement with a catalog Exercise or cancellation. Recheck at confirmation. Publishing a Program may include the reviewed content of a personal Workout without creating a separate Workout listing.

Withdrawal preserves existing copies and history. Require a replacement before a new revision can redistribute withdrawn content.

## Shared references implemented in #293

The visibility marker preserves all existing shared contributions, including those with a creator. Shared queries exclude private rows. Separate unique indexes preserve shared names and scope private names to the creator, including archived Exercises. Programs with private choices require replacement or cancellation at preview and confirmation.

The shared Exercise ID identifies the movement. A digest of the reviewed content distinguishes revisions under that identity. Reject references whose type, activity or supported measurements no longer agree. A new movement needs a new ID even when it uses the same units. Names are display labels after resolution.
