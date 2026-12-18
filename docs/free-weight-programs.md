# Training with a barbell or dumbbells

Agreed design for [#265](https://github.com/chanpa/chan-flex/issues/265). The [product specification](product-spec.md) describes shipped behavior. Update the affected stories first on each implementation branch.

## What a setup guarantees

The Barbell setup includes a barbell, plates, rack and adjustable bench. The Dumbbell setup includes dumbbells and an adjustable bench. Both allow bodyweight movements requiring no other equipment. Neither assumes a pull-up bar, step, cables or machines.

Every current and future Official Program must pass twice, once per setup. At every position in every Workout, at least one choice must fit that setup in full. Check the local samples too. A Workout requiring a barbell at one position and dumbbells at another fails both checks. A Pull-Up can remain an option if another choice works without a pull-up bar.

## Choosing alternatives

Keep the original first and offer both free-weight variants wherever meaningful. Aim for two to four options without a hard cap. Preserve simple walking and bodyweight work. Match the movement pattern first, then the primary muscles. Review the whole Workout for repeated lifts.

| Original | Choices to consider |
|---|---|
| Dumbbell Bench Press | Barbell Bench Press, and vice versa |
| Lat Pulldown | Pull-Up, Dumbbell Pullover, Barbell Pullover |
| Seated Cable Row | Barbell Row and Single Arm Dumbbell Row. In Push / Pull / Legs, use a chest-supported dumbbell row because Pull already includes a single-arm row. |
| Leg Press | Barbell Squat and Goblet Squat where they fit. In Lower Power, choose a distinct movement because it already includes a squat. |

Tailor sets, reps, rest, warm-ups and notes to each option. Progress each lift independently. Keep Beginner 5×5’s working sets, including 1×5 for Deadlift, and retain separate loads by day in Power / Hypertrophy.

## Discover and follow

Apply the presets to Official and Community Programs using [verified equipment requirements](adr/0007-preserve-equipment-requirements.md). Show the setup preference when following from filtered results. People can change or clear their private preference at any time. All alternatives stay available.

Publish revisions under the existing listings. New followers get the latest choices. Existing copies and ongoing Runs stay untouched. On restart or restore, compare the latest revision with the revision the person copied, when available. Always show the effect on private edits. If the publication or personal plan changes during review, require a fresh review before adoption. Keeping the plan retains edits and schedule. Confirming adoption replaces the plan and clears the schedule after a warning. Both paths preserve prior Runs and history.

## Start and resume training

For personal, Official and Community plans, use the most recent choice actually performed in a Finished Session for that person and Alternative group. Skips, abandoned sessions and untouched defaults do not displace it. Reordering and target edits retain it. Removing or replacing that occurrence resets it.

1. Preselect the Remembered choice if there is no setup preference or it fits the setup.
2. Otherwise, with a setup preference, preselect the first compatible option in prescription order.
3. If neither applies, let the person choose manually.

Allow switching until the first completed set or saved Cardio result. Warn before discarding unsaved input. Resume with the captured options, current selection and work intact. An untouched default stays unresolved on Finish and contributes nothing to history, skipped counts or totals. Keep selections private.

## Delivery

- [#266 Exercise catalog and requirements](https://github.com/chanpa/chan-flex/issues/266) and [#268 remembered choices](https://github.com/chanpa/chan-flex/issues/268) can start independently.
- [#267 Official alternatives and revisions](https://github.com/chanpa/chan-flex/issues/267) depends on #266.
- [#269 Discover presets and preferences](https://github.com/chanpa/chan-flex/issues/269) depends on #266 and #268.
