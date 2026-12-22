# Night Shift with matching training history

[Issue #388](https://github.com/chanpa/chan-flex/issues/388) follows the [earlier audit](parity-results.md). Each image shows the app on the **left** and [the reference at c093222](https://github.com/chanpa/chan-flex/tree/c093222dcd657e37d526258b707b393af899f9d3/app/frontend/prototype) on the **right**. The first eight pairs follow the reported differences in order.

## Desktop comparisons

| State | What to check |
| --- | --- |
| [1. All exercises logged](verified/logged.webp) | The editor, rest controls and queue give way to a centered list of six editable exercises. Both totals show 18 sets and 7,002 kg. The saved result, Undo, Order and Finish workout remain available. |
| [2. Dashboard during training](verified/dashboard.webp) | The cover shows elapsed time, progress and Resume workout. Followed programs, supplementary training and recent sessions sit alongside Weekly goal, Activity and Discover. |
| [3. Finish workout](verified/finish.webp) | The summary, optional notes, Keep training and Finish workout appear together. Discard has a separate confirmation under Workout options. |
| [4. Finished session](verified/report.webp) | Bench press opens with targets and set results. The other five rows stay compact. Next time and Previous attempt sit to the right. Volume increased by 422 kg and total reps by six. |
| [5. Library, Current](verified/current.webp) | Compare the week, schedule, workout rows, pause and start controls, then the supplementary reminder and Pair workouts. |
| [6. Progress, Overview](verified/progress.webp) | The same three-month history gives 49 sessions, 36h 52m, 252,990.5 kg and 49 records. The chart and recent records precede the year calendar, streaks and Cardio. |
| [7. Discover, Push / Pull / Legs](verified/discover.webp) | The compact preview keeps a scrollable workout list and pinned actions. Expand the first workout to see muscle focus, alternatives and coaching cues. |
| [8. Library hover](verified/hover.webp) | The first Program is hovered. The image shows the end state. `test_collection_card_hover_and_list_art` checks the 2 px lift, accent title and arrow, then switches on reduced motion and verifies that the card stays still. |

## Phone comparisons

| State | What to check |
| --- | --- |
| [Rest after the first set](verified/rest.webp) | At 320 px, the remaining time stays legible beside the rest actions. |
| [Correcting a saved set](verified/correction.webp) | Review the weight, reps and notes in place before finishing. |
| [Workout editor](verified/workout-editor.webp) | The form scrolls above Cancel and Save changes. The same layout handles a wrapped validation message or Undo removal. |
| [Next targets](verified/next-targets.webp) | Compare the prescription, latest results and controls for reviewing future targets. |
| [Session list](verified/sessions.webp) | The filters, recent results, record indicators and links use the training history. |
| [Workout progress](verified/workout-progress.webp) | Compare the picker, summary, chart, recent attempts and history actions. |
| [Exercise order](verified/order.webp) | Review the exercise count and keyboard-accessible controls for jumping and reordering. |
| [Timed hold](verified/hold.webp) | Compare the hold target, prior attempt, timer, seconds and per-set controls. |
| [Cardio effort](verified/cardio.webp) | Compare the target, previous result, timer and measurement fields. |
| [Finish early](verified/early.webp) | The count of unfinished exercises appears above optional notes. The app can expand that count. |
| [Selected week](verified/period.webp) | Dates, metric, sessions, record badges and arrows reflect the selected week. |
| [Selected Exercise](verified/attempt.webp) | Check three set results and the link to the originating session. |
| [Program runs](verified/runs.webp) | The latest Run comes first. The number of sessions and date distinguish each earlier Run. |
| [Weekly schedule](verified/schedule.webp) | The seven controls show scheduled and flexible days with the actions grouped below. |

## How to repeat the checks

1. Open a separate copy of the reference using the [archive command](README.md#reproduce-the-comparison). Keep the reference JavaScript and CSS pinned and provide its local fonts and covers. Start the app against a disposable migrated database. Use the same theme and viewport on each side.
2. For these pairs the comparison account uses the study's 198 session records and five Program Runs, including recorded loads, reps, durations and Cardio measurements. The date is Saturday 19 December 2026. Compare Current with Strength 4× and Full Body A/B followed. Capture Progress before starting the new workout.
3. Start Upper body A. Use three sets of each exercise in order. Record bench press at 70 kg × 8, cable row at 55 kg × 10, overhead press at 35 kg × 8, pulldown at 50 kg × 10, hammer curl at 12 kg × 12 and pushdown at 25 kg × 12. Open a saved exercise, return, open Finish, keep training, minimize, resume and finish.
4. Check in Chromium at 1280 and 390 px in both themes and at 320 px in light. Most desktop captures start at 900 px high, training at 1080 px and the expanded preview at 1880 px. Phone captures start at 844 px high. The pairs include full pages and viewport captures. The desktop images are reduced for review.
5. For repeatable regression checks with a smaller fixture, run `make test-ui-screenshots`. The [testing guide](../testing.md#ui-regression-checks) describes the fixed clock, controlled data and image thresholds. Interaction coverage includes [navigation](../coverage/NAV-01.md), [Dashboard](../coverage/HOME-01.md), [catalog](../coverage/PLAN-08.md), [recording](../coverage/SESSION-03.md), [correction](../coverage/SESSION-04.md), [finishing](../coverage/SESSION-05.md), [session results](../coverage/HISTORY-02.md) and [Progress](../coverage/PROGRESS-08.md).

### Recreating the comparison history

Use a fresh reference page before starting a workout. In the archived reference,
`prototype/data.js` calls `seedHistory()`. Read `records` and
`personal.Programs[0].runs` from that page. Start a disposable app fixture with
the same five Strength 4× workouts and the independent Run & reset workout.
Map the five Run keys to the corresponding Program Runs. Use each record's
`start` (epoch milliseconds) and `seconds` for the start and elapsed time.
Replay the records oldest first. Match each entry to its Workout position,
recording each effort's set number, kg, reps or hold seconds. Map cardio to
duration, distance, heart rate and calories with the workout's captured units.
Keep independent sessions outside the Program. Check the three-month totals
in comparison 6 and the 14-week current streak before logging Upper body A.

## Differences to expect

- The app retains the existing breadcrumb, including the path back from catalog previews. It may add a line above a heading on narrow screens.
- The app uses the account's own saved covers, equipment, publications and workout choices. A real user may see different imagery, availability, records or suggestions. The two clocks advance independently.
- Session results retain total reps, links to the related exercises and comparisons with earlier performances. The app preserves validation, partial finishes, private history, archive and restore actions, and confirmation before changes to an active Run.
- The comparison images use Chromium. Separate Firefox and WebKit checks at 320 × 568 and 390 × 844 covered training, keyboard access to direct previews, correcting Workout drafts and resuming when Pause would interrupt training. Both also passed the Progress Back and range change check, live hold and Cardio timer controls, correction and finish totals. At 320 px, the tests also checked that the dates and numeric labels stayed aligned on a chart with eleven attempts. Both engines passed the in-session exercise bookmark and retry check. The headless WebKit audio context remained suspended, so its audible cues could not be verified. These checks use desktop browser engines at phone dimensions. Physical devices remain unverified.
