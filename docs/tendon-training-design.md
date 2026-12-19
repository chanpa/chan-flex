# Tendon Health and supplementary training

Design agreed through interview round 6. Current behavior remains in the [product specification](product-spec.md). See the [glossary](../GLOSSARY.md), [progression decision](adr/0008-separate-supplementary-workouts-from-program-progression.md) and [measurement decision](adr/0009-measure-strength-exercises-in-reps-or-time.md).

## Training rationale

Tendon Health offers optional general conditioning. It makes no promise of pain relief, injury prevention or recovery within a fixed period. Existing strength work also loads tendons. Let people select the relevant areas and adjust resistance and frequency to their existing training.

- [Jeremy Ethier's exercise and plan description](https://www.youtube.com/watch?v=GSwL3Lgw6zI&t=378s) informed the short holds and after-training placement. The description distinguishes rehabilitation from maintenance. The full transcript was unavailable.
- [Lazarczuk et al.](https://pubmed.ncbi.nlm.nih.gov/35657492/) support resistance loading for healthy lower-limb tendon adaptation. The evidence does not establish a unique advantage for isometrics. Holds complement dynamic lifting and work well in short sessions.
- [The Achilles loading study](https://pubmed.ncbi.nlm.nih.gov/38519507/) compared 2.5–5 sessions per week in men. Every three days averages 2.33 sessions per week. It is an editable scheduling choice outside that study's tested range. The exact templates below and their extension to upper limbs are design choices.
- [Baar's paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC5371618/) proposes short sessions six hours apart from other training, drawing on engineered tissues. [In-season patellar tendon research](https://pubmed.ncbi.nlm.nih.gov/27513733/) studied pain outcomes. It does not establish that fatiguing holds immediately before heavy lifting improve performance. Allow same-day training before, after or separately. Default to after for convenience and avoid prescribing exhaustive pre-lift work.

## Official Program

Offer an ongoing, all-levels Program with six optional Supplementary Workouts. Choose areas, focused or abbreviated combined training, setup, interval and first due date when following. Avoid scheduling overlapping versions by default. Allow changes later. Use three 30-second holds per position, 60 seconds between sets, a controlled manageable effort short of failure, every three days per enabled Workout. All targets are editable. Use separate sides for unilateral movements.

Each row below is one Alternative group. The first column identifies the focused Workout. Each option has its own instructions, side prescription, targets, equipment requirements and history. The 21 names identify distinct catalog additions.

| Area | Preferred movement | Other choices |
| --- | --- | --- |
| Knee | Leg Extension Hold | Wall Sit, Spanish Squat Hold |
| Achilles | Standing Calf Raise Hold | Single-Leg Calf Raise Hold, Dumbbell Calf Raise Hold |
| Achilles | Bent-Knee Calf Raise Hold | Seated Calf Raise Hold |
| Shoulder | Push-Up Hold | Wall Press Hold, Dumbbell Bench Press Hold |
| Shoulder | Wall External Rotation Hold | Cable External Rotation Hold |
| Elbow and forearm | Dumbbell Curl Hold | Cable Curl Hold, Self-Resisted Curl Hold |
| Elbow and forearm | Dumbbell Wrist Extension Hold | Self-Resisted Wrist Extension |
| Elbow and forearm | Dumbbell Wrist Flexion Hold | Self-Resisted Wrist Flexion |

Cable Triceps Pushdown Hold is the 21st movement, available for customization. Dynamic exercises remain available in the editor. Combined selections use the same alternatives as their focused counterparts. Upper Body includes pressing, external rotation and curls. Lower Body includes knee extension and straight-knee calf work.

Provide starting position, joint angle, resistance, breathing, mistakes, easier and harder variations and target area. Enable Isometric, body area and tendon filters independently of muscle roles. Preserve Barbell and Dumbbell setups. Add Bodyweight, Resistance bands with appropriate anchors, and Full gym with explicit equipment lists. Show required surroundings such as a wall. Never infer availability of a specialty accessory. Verify every position under each advertised setup, including both existing Official Program paths.

## Training flow

1. Keep the Active Session first. Show regular suggestions followed by one cross-Program due list, most overdue first, and collapsed upcoming items. Supplementary-only Programs have no regular suggestion. Keep manual starts available in Program details. Use in-app suggestions only.
2. Keep the normal start action available in one tap. Expand to select before, after or omit for this visit. Remember placement. Finish each session separately, then offer the next start or end the visit. Never start a second Active Session. Two qualifying finishes count twice.
3. Choose reps or time by Exercise identity. Prescribe both sides together, left, right or each side separately. Provide editable weight, manual duration and a configurable three-second preparation countdown. Signal start and target with sound and vibration where supported. Count overtime until stopped. Review actual duration before saving and start prescribed rest on save.
   Completing one prescribed side counts toward Training frequency and resets the Supplementary schedule. Show the set as partial and the missing side in history.
4. Offer optional private discomfort ratings from 0 to 10 for any Exercise. Show history beside performance. After three consecutive sessions meeting the target, suggest reviewing resistance if effort felt controlled and comfortable. Suppress increases when symptoms worsen and require confirmation for any change. Avoid diagnosis and automatic treatment advice.
5. Track actual time, completed sets, longest hold, highest weight and highest weight meeting the prescribed duration. Show the associated duration for weight comparisons. Separate these from rep-based records, volume, estimated 1RM and cardio duration.

## Scheduling examples for acceptance tests

- A new interval rule is due immediately unless a later first date is chosen. A weekday rule waits for its assigned day. Manual-only Workouts generate no suggestion.
- Monday plus three calendar days is Thursday. Finishing Saturday moves the next date to Tuesday. Finishing early also resets the interval. Two weeks means fourteen calendar days. Weekday rules stay fixed.
- Count qualifying Regular Workouts from this Program, all followed Programs or selected Programs. Default to this Program in mixed plans and all followed Programs in supplementary-only plans. A partial qualifying finish counts. An empty finish does not reset a schedule.
- Offer tomorrow, snooze to a date, skip one occurrence and disable suggestions. No action creates history. Pausing hides suggestions. Resume with at most one due occurrence per Workout.
- Sunday supplementary work before Wednesday's first regular session leaves Wednesday as the start date. In an entirely supplementary Program, Sunday's finish establishes the date. Abandoning Wednesday’s attempt clears its provisional start even with Sunday’s history. A later supplementary finish leaves regular rest advice and sequence unchanged.
- Restarting the same personal plan retains counts, intervals, snoozes, skipped occurrences and preferred placement unless reset. A fresh copy begins with fresh scheduling state. Deleting the latest qualifying finish falls back to retained history. Reclassification leaves past sessions unchanged.
- Show regular weekly frequency separately from optional Workouts and their rules. Allow supplementary-only listings without a fictitious weekly count. Preview public defaults and exclude private choices, linked Programs, dates, ratings and session data. On update show changed rules and let followers keep overrides or adopt defaults.

## Issue map

[Tracking issue #280](https://github.com/chanpa/chan-flex/issues/280) has ten native sub-issues. The order below is a suggested serial delivery order. Dependencies describe required capabilities. For each implementation branch update affected stories first, add coverage for new IDs, and verify behavior against the listed scenarios. IDs following “new” are provisional.

| Key | Independently testable outcome | Depends on | Story scope |
| --- | --- | --- | --- |
| [A #281](https://github.com/chanpa/chan-flex/issues/281) | Add three equipment presets, preserve existing matches and reject missing accessories | — | EX-01, PLAN-08–11 |
| [B #282](https://github.com/chanpa/chan-flex/issues/282) | Prescribe, manually log, publish and review timed strength and separate sides without changing historical units. Include Plank review and basic metric exclusions | — | EX-02–03, PLAN-03–04, PLAN-06, PLAN-08–11, SESSION-01–05, SESSION-07, HISTORY-02, PROGRESS-03–07 |
| [C #283](https://github.com/chanpa/chan-flex/issues/283) | Time each set and side through interruption, correction, overtime and rest | [B #282](https://github.com/chanpa/chan-flex/issues/282) | SESSION-03–05, SESSION-09, new SESSION-10 |
| [D #284](https://github.com/chanpa/chan-flex/issues/284) | Show hold progress, private discomfort history and confirmed progression suggestions | [B #282](https://github.com/chanpa/chan-flex/issues/282) | SESSION-02–04, HISTORY-02, PROGRESS-03–09, new PROGRESS-12 |
| [E #285](https://github.com/chanpa/chan-flex/issues/285) | Add 21 instructed movements and searchable targets, with verified equipment | A, B | EX-01–03, PLAN-03 |
| [F #286](https://github.com/chanpa/chan-flex/issues/286) | Support manual Supplementary Workouts, mixed and standalone Runs, stable history and public classification. Keep regular plans unchanged | [#296](https://github.com/chanpa/chan-flex/issues/296) | HOME-01, PLAN-01–02, PLAN-05–06, PLAN-08–11, SESSION-01, HISTORY-03, PROGRESS-01–02, PROGRESS-06 |
| [G #287](https://github.com/chanpa/chan-flex/issues/287) | Schedule and manage due Workouts across Programs, archive, pause, restart and deletion | [F #286](https://github.com/chanpa/chan-flex/issues/286) | HOME-01, PLAN-02, PLAN-05–06, HISTORY-03, new PLAN-12 |
| [H #288](https://github.com/chanpa/chan-flex/issues/288) | Share schedule defaults and preserve private overrides on reviewed adoption | [G #287](https://github.com/chanpa/chan-flex/issues/287) | PLAN-06, PLAN-08–11 |
| [I #289](https://github.com/chanpa/chan-flex/issues/289) | Offer before and after placement, separate finishes and resumable transitions | [G #287](https://github.com/chanpa/chan-flex/issues/287) | HOME-01, SESSION-01, SESSION-05–06, new SESSION-11 |
| [J #290](https://github.com/chanpa/chan-flex/issues/290) | Publish the six-workout Official Program with area selection and no default overlap | C, D, E, H, I, [#300](https://github.com/chanpa/chan-flex/issues/300) | PLAN-08–09, HOME-01, new PLAN-13 |

Verify the complete following, training, history and restart journey before closing the parent. Implementation and story coverage are pending.


## Independent Workouts

Each of the six routines also has its own Official Workout listing in [Discover](library-design.md). A Program placement owns its role and schedule. If a listing matches multiple placements, offer the specific scheduled copies and an independent start. A Standalone Session counts toward training activity without resetting any schedule.
