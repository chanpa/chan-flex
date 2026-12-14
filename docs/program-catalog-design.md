# Program discovery and training

Tracking issue [#111](https://github.com/chanpa/chan-flex/issues/111) covers implementation and validation.

Agreed design for phased delivery. See [ADR 0005](adr/0005-copy-programs-when-following.md) for ownership and publishing decisions and [ADR 0006](adr/0006-preserve-program-runs.md) for Run history.

## Programs

Open **Following** by default. When empty, offer Discover and Create Program. **Saved** contains bookmarks, **Published** shows the author's publications and aggregate statistics, and **Archived** holds personal plans they stopped following.

**Discover** includes Official and Community Programs. Make all four existing sample plans available as Official Programs to new and existing accounts without automatically following them. Label Official Programs with a badge.

Search by name, description or author. Filter by source, training goal, experience level, workouts per week, required equipment and duration. Derive equipment from the Exercises. At publication, authors supply missing details, choosing multiple goals if appropriate and one experience level.

- Goals include strength, muscle growth, endurance, general fitness, weight loss and mobility.
- Experience levels are beginner, intermediate, advanced and all levels.

Before following, people can inspect every published Workout in order, including Exercises, sets, reps, rest, cardio targets and published notes. If already following, link to the personal copy. If only an archived copy exists, offer to restore it or start fresh.

## Workout order and scheduling

By default, repeat the Workout sequence independently of weekdays. Use the author's recommended training frequency for Discover filters. Full Body A/B has two Workouts and recommends two to three sessions per week. Upper / Lower also has two Workouts and recommends four sessions per week.

People can optionally schedule Workouts on weekdays. Missing a scheduled Workout never blocks training. A Program can recommend rest days between sessions. Show guidance when someone trains early and let them start.

Support written progression instructions initially. Defer structured phases that vary by week and automated progression rules to later releases.

## Dashboard

Put the Active Session first. Show all Followed Programs ordered by most recent training activity, with quick access to their Workouts and a link to Discover. Suggest the Next Workout independently for each Program using Workout order and Finished Sessions. People can choose any available Workout.

Suggest the Workout after the most recently finished one in the current Run, wrapping from last to first. If someone skips Lower A and finishes Upper B, suggest Lower B without requiring a catch-up.

Show scheduled Workouts, Next Workout suggestions and rest guidance together across Programs. Keep each Program's progression independent and let the person choose what to train.

## Program Runs

Each attempt to complete a personal Program is a separate Program Run. Count seven-day Program weeks from the first Workout Session of each Run. A Friday start gives a Friday–Thursday first week. Monday–Sunday Training weeks still govern streaks and weekly statistics.

Show progress such as “Week 3 of 12”. When the planned duration elapses, suggest completion and allow training to continue indefinitely. Only the person can mark a Run complete, including for open-ended Programs.

| Action | Result |
| --- | --- |
| Pause | Freeze the week counter and preserve the Run. |
| Resume | Continue the same Run, excluding paused time. |
| Stop | End the Run early and archive the personal Program. |
| Complete | Mark the Run complete and offer Run again, Find another Program or Done. |
| Run again | Begin a new Run with the current personalized plan. |
| Find another Program | Open Discover. |
| Done | Archive the personal Program. |

Keep prior Runs in history. Program progress can cover all Runs of the personal Program or a single selected Run.

## Changes during training

- The first session starts the clock provisionally. Abandoning it returns the Program to its unstarted state. Finishing fixes the Run's start date to the date that session began. Deleting a session updates statistics without moving that date.
- Group paused Programs below active ones in Following and offer Resume. Omit them from immediate training suggestions on the dashboard.
- Require the person to finish or abandon an affected Active Session before pausing, stopping or completing its Run.
- Personal edits apply to future sessions. Preserve prescriptions for sessions already started as described in [ADR 0002](adr/0002-preserve-workout-prescriptions.md).
- When an author publishes changes, show **Update available** and let followers inspect the changes. Offer the latest publication when starting another Run. Never overwrite personal edits automatically.

## Existing accounts

Keep all personal Programs private. Treat unarchived Programs as followed and retain archived Programs in Archived. Preserve access to every session and group existing history into one initial Run per Program with history. Leave unknown completion dates and pauses unspecified. Make the Official Programs discoverable independently of those personal plans.

## Delivery and acceptance

1. **Discover and follow.** Make the four Official Programs available to every signed-in account. Deliver Following, Discover, Saved and Archived, searchable previews and filters, personal copies, independent next suggestions and the dashboard. Preserve existing plans and establish Run history immediately.
2. **Community publishing.** Add Published, author display names, publication previews, explicit updates, withdrawal and republication, variation credits, aggregate statistics and reporting. Verify with separate author and follower accounts that unpublished edits and training data stay private.
3. **Program Runs.** Expose week tracking, pause, resume, stop, completion, restart, adopting publication updates and per-Run progress. Verify that repeating a Program preserves earlier attempts.
4. **Scheduling.** Add optional weekday schedules, rest recommendations and combined dashboard guidance. Verify that a missed day or early return never prevents training.

### Sharing and ownership

Programs are private by default. Anyone signed in can publish without prior review. Preview all shared text, including Workout and Workout Exercise notes. Exclude archived content, account details and training history. Use the author's chosen public display name. Automatically credit the source Program and author on variations, including Chan Flex for Official Programs.

Publishing shares a snapshot. Later personal edits stay private until an explicit update. Saving bookmarks the latest publication. Unpublishing makes bookmarks unavailable until republication. Following creates an independent editable copy that survives changes or withdrawal. Authors see aggregate saves and current followers without individual identities. Signed-in people can report inappropriate listings.

Creating a personal Program automatically follows it. Allow several Followed Programs but only one followed copy of each listing across versions. Only one Active Session is allowed across Programs. Stopping follows the existing archive rules and preserves personal changes and history.
