# ChanFlex architecture

ChanFlex is a server-rendered workout planner and training log. A user builds a
program from reusable exercises, starts a workout from that plan, and records
what they actually did in a workout session. The same workout can have multiple
sessions over time. [Planning models](../app/db/models/program.py) ·
[Session models](../app/db/models/session.py) ·
[Lifecycle integration test](../tests/test_web_flows.py#L100)

## Application structure

- **HTTP and rendering.** FastAPI registers the dashboard, authentication,
  exercise, program, workout, and session routes. Route handlers process forms
  and render Jinja templates. Successful planning changes, starts, and finishes
  redirect with HTTP 303. Exercise search and set logging return JSON for the
  browser scripts. [Application setup](../app/application.py) ·
  [Route registration](../app/routes/__init__.py) ·
  [Template rendering](../app/frontend/__init__.py) ·
  [Exercise search](../app/routes/exercises.py#L61) ·
  [Session routes](../app/routes/sessions.py)
- **Ownership and persistence.** The current user comes from the signed session
  cookie. Program lookups include the user's ID, nested workout lookups include
  the program's ID, and session lookups include the user's ID. Routes use async
  SQLAlchemy repositories to query and persist data. See
  [transaction ownership](#transaction-ownership) for the durable points and
  how request cleanup handles errors. The database URL
  defaults to local SQLite and Alembic manages schema migrations.
  [Session middleware](../app/middleware/__init__.py) ·
  [Request dependencies](../app/dependencies.py) ·
  [Program lookup](../app/repositories/program_repo.py#L27) ·
  [Workout lookup](../app/repositories/workout_repo.py#L19) ·
  [Session lookup](../app/repositories/session_repo.py#L23) ·
  [Database sessions](../app/dependencies.py) · [Migrations](../alembic/env.py)
- **Read models.** The dashboard service composes counts and recent activity
  from repositories. Workout and session routes use WorkoutHistory for comparisons and
  Session Set grouping. Workout views build the muscle map.
  [Dashboard service](../app/services/dashboard.py) ·
  [WorkoutHistory](../app/services/workout_history.py) ·
  [Workout views](../app/services/workout_views.py)

## Transaction ownership

[Request cleanup](../app/dependencies.py) commits after a normal return,
including a rendered 409 or 422. When an exception reaches `get_db`, including
an `HTTPException`, it rolls back the open transaction. The framework may
then render the same HTTP status using a separate session. A flush sends
writes to the database but keeps them reversible. Once committed, a change
survives a later failure in rendering, delivery or cleanup.

| Workflow | Who commits and when | On conflict or failure |
| --- | --- | --- |
| Restart, Keep or Adopt | [`ProgramRestart.apply`](../app/services/program_restart.py) commits before returning a review or redirecting. Adoption clears the schedule and archives old Workouts, flushes during prescription replacement, then saves the copied revision, restoration and new Run together. | A stale token returns a new review. The lock is released before rendering 409 and no plan change is pending at cleanup. An unavailable Exercise after the flush raises instead. The service rolls back before the route raises HTTP 409. Retrying an already restored plan leaves one open Run. |
| Publish, update or republish | [`CommunityPublications.confirm`](../app/services/community_publication.py) commits the listing, snapshot, prior revision and visibility together before the redirect. | Invalid details render 422. A stale review renders 409. Both return normally before editing the listing. An exception while saving reaches request rollback. |
| Withdraw | [`CommunityPublications.withdraw`](../app/services/community_publication.py) commits withdrawal before the redirect. A subsequent republication requires its own preview and commit. | A stale revision renders 409 without editing visibility. Failure to republish leaves the earlier withdrawal in force. |
| Published page | [`published_programs`](../app/routes/program.py) recalculates both counts from bookmarks and copies. Request cleanup persists changed counts on this separate GET. | Failure here cannot undo a publication or bookmark already committed by a POST. |
| Sign in | [`callback_google`](../app/routes/auth.py) validates state, then [`UserRepository.upsert`](../app/repositories/user_repo.py) flushes and refreshes the account. Request cleanup owns the commit. | An exception before commit leaves the prior account state intact. The redirect and signed cookie are separate from database durability. Restart sign-in to obtain fresh state. |
| Save or remove a bookmark | [`save_program` and `unsave_program`](../app/routes/program.py) commit before building the redirect. | Both database dialects ignore a duplicate account and listing pair on insert. A repeated delete is harmless. Neither operation creates a personal plan. |
| Archive a Program or Workout | [`PlanMutations.archive_program` and `set_workout_archived`](../app/services/plan_mutations.py) commit before the redirect. Program archive includes any Run ending in the same commit. | An affected Active Session or stale Run raises a conflict before mutation. Request cleanup rolls back. Retry after resolving the conflict. |

[Write locks](../app/services/user_writes.py) last until commit or rollback.
SQLite serializes writers with a user self-update that preserves the login
timestamp. PostgreSQL locks the user's row and restart also locks a Community
listing when checking its current publication. Keep the explicit commits
above. Moving them to cleanup would delay lock release or allow a success
response before persistence. Cleanup after an explicit commit has no further
workflow changes to save unless later code starts another write.

The integration tests use real request cleanup with a disposable SQLite
database. They fail the transaction just before database commit and read
the result over a fresh connection. They also interrupt ASGI delivery as the
redirect starts. At that point a failed sign-in leaves no new account,
while the explicit restart, update, withdrawal, archive and bookmark writes
survive. See [the HTTP fixtures](../tests/conftest.py) and
[story coverage](story-coverage.md) for retry checks.

## Domain relationships

See the [glossary](../GLOSSARY.md) for domain terms. The empty program page
currently prompts the user to add a “workout session,” but the action creates a
Workout in the plan. Starting that Workout creates a Workout Session.
[Empty program template](../app/frontend/templates/programs/detail.html#L147) ·
[Create workout route](../app/routes/workout.py#L82) ·
[Start route](../app/routes/sessions.py#L28)

| Record | What it represents |
| --- | --- |
| [Program](../app/db/models/program.py#L21) | A user's training plan with optional duration in weeks. Its workouts are ordered by day number. |
| [Workout](../app/db/models/program.py#L50) | A reusable plan within a program, with a name, optional notes, and ordered workout exercises. |
| [Exercise](../app/db/models/exercise.py) | A movement from the shared catalog or a personal Library. New Exercises are private to their creator. [Creation and access tests](../tests/test_exercise_creation.py) |
| [Workout exercise](../app/db/models/program.py#L78) | One occurrence of an exercise in a workout. It carries the position and prescription of sets, reps, optional rest seconds, and optional notes. |
| [Workout session](../app/db/models/session.py#L16) | An instance of a user performing a workout. It holds start and finish timestamps, session notes, and the session's sets. A null finish timestamp means it is in progress. |
| [Session set](../app/db/models/session.py#L47) | A numbered set for one workout exercise in one session, with completion state, completion time, weight in kilograms, actual reps, and notes. |

## Plan a workout

1. **Create a program.** The program form requires a name and accepts an
   optional description and positive whole number of weeks. Submission saves the
   program for the signed-in user and redirects to its detail page.
   [Program form validation](../app/schemas/program.py) ·
   [Create program route](../app/routes/program.py#L114)
2. **Add a workout.** The workout form requires a name and accepts optional
   notes. The create route assigns a day number equal to the current workout
   count plus one, then redirects to the workout detail page.
   [Workout form validation](../app/schemas/workout.py) ·
   [Create workout route](../app/routes/workout.py#L82)
3. **Build the prescription.** On the workout detail page, the exercise picker
   searches the shared catalog and the creator’s active personal Exercises,
   then submits the selected exercise ID. The route
   adds it after the current workout exercises. Sets and reps must be positive
   whole numbers and default to 3 and 10. Rest seconds are optional and
   nonnegative. The route also accepts prescription notes.
   [Exercise picker](../app/frontend/templates/workouts/detail.html#L230) ·
   [Add exercise route](../app/routes/workout.py#L127) ·
   [Prescription validation](../app/schemas/workout.py#L16)
4. **Remove a workout exercise.** If any session sets reference the row, the
   repository archives it so those sets keep their exercise details. Otherwise
   it deletes the row. The repository renumbers the remaining exercises. The plan
   and future starts use unarchived rows. For legacy sets whose referenced row
   is missing, session pages show “Removed exercise” alongside recorded values.
   [Remove exercise route](../app/routes/workout.py#L166) ·
   [Archiving and renumbering](../app/repositories/workout_repo.py#L97) ·
   [History preservation test](../tests/test_web_flows.py#L447) ·
   [Missing exercise test](../tests/test_web_flows.py#L498)

## Start and record a session

1. **Start or resume.** Start checks ownership and plan availability under the
   per-person write lock. It reopens an Active Session for the same Workout or
   offers to resume an Active Session for a different Workout. Existing Active
   Sessions remain individually accessible. If no session is active, Start
   rejects an empty prescription or creates a Workout Session and its initial
   Session Sets in one write.
   [Start route](../app/routes/sessions.py#L28) ·
   [Session writes](../app/services/session_writes.py#L45)
2. **Open an Active Session.** The page matches suggestions from the latest
   Finished Session for the same Workout and person by Workout Exercise ID and
   set number. Prescribed reps provide a fallback. The page shows elapsed time
   and groups Exercises in prescription order. Dragging cards reorders the
   current page.
   [Session view](../app/routes/sessions.py#L59) ·
   [WorkoutHistory](../app/services/workout_history.py#L32) ·
   [Active Session template](../app/frontend/templates/sessions/active.html)
3. **Log or correct a Session Set.** Log can use numeric suggestions for empty
   fields. A repeated Log returns the saved Set, including any subsequent
   correction. Edit explicitly changes a logged Set during an Active Session
   and preserves its completion time. If Finish saves first, Edit shows the
   saved values. Weight and reps are optional and accept zero.
   [Session Set routes](../app/routes/sessions.py#L79) ·
   [Session Set writes](../app/services/session_writes.py#L92) ·
   [Browser interactions](../app/frontend/static/active-session.js)
4. **Finish or abandon.** Finish saves optional notes and the finish timestamp
   even if some Sets are incomplete. A retry preserves the original notes and
   timestamp. Abandon discards an Active Session. A Finished Session is
   read-only and can be explicitly deleted from history. The Sessions list
   shows the latest 20 Workout Sessions by start time.
   [Session routes](../app/routes/sessions.py#L138) ·
   [Session writes](../app/services/session_writes.py#L149) ·
   [Recent session query](../app/repositories/session_repo.py#L53)

## Archive and restore plans

Archiving a Program or Workout removes it from active planning and blocks new
starts for the affected Workouts. Archive and Start share per-person
serialization. An Active Session blocks archiving its plan until the person
finishes or abandons it. Finished Sessions remain readable. Restoring a Program
makes its previously active Workouts available again and preserves separate
Workout archives.
[Plan archives](../app/services/plan_mutations.py) ·
[Session history decision](adr/0001-preserve-workout-session-history.md)

## Read the history

A finished session uses its saved Workout Session exercise order, keeping
unfinished Exercises first and completed Exercises in completion order. Older
sessions without a saved order use earliest set completion time. It shows
incomplete sets alongside logged ones and summarizes completed sets, reps,
duration, and total kilograms lifted where available. Comparisons
use the latest session for the same user and workout that finished strictly
before the one being viewed. For matching workout exercise IDs, they compare
total reps and, when all compared sets have weights, average weight. The
workout detail page separately summarizes the latest finished session with
recorded reps for each current workout exercise and compares it with the
previous qualifying session for that exercise. That view reads sessions in
start-time order. Removing and re-adding a catalog exercise creates a new
workout exercise identity for comparison. [Finished session template](../app/frontend/templates/sessions/detail.html) ·
[History grouping and comparisons](../app/services/workout_history.py) ·
[Workout history query](../app/repositories/session_repo.py#L40) ·
[Prior session lookup](../app/repositories/session_repo.py#L96) ·
[Add exercise persistence](../app/repositories/workout_repo.py#L47)

## Verification entry points

- The [lifecycle integration test](../tests/test_web_flows.py#L100) creates a
  Program and Workout, logs a Set, and verifies the Finished Session.
- Integration tests cover [Start and resume](../tests/test_session_start.py),
  [Log and Finish retries](../tests/test_session_retries.py),
  [Session Set corrections and Finish races](../tests/test_session_corrections.py),
  [plan archiving and restoration](../tests/test_plan_archives.py), and
  [history chronology and removed Exercises](../tests/test_workout_history.py).
- Browser tests cover [Active Session logging and finishing](../e2e/test_application_journeys.py#L122),
  [Finished Session comparisons](../e2e/test_application_journeys.py#L33), and
  [plan archiving and restoration](../e2e/test_application_journeys.py#L49).
  See [test commands](testing.md).
