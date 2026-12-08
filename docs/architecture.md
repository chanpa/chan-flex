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
  browser scripts. [Application setup](../app/main.py#L40) ·
  [Route registration](../app/routes/__init__.py) ·
  [Template rendering](../app/frontend/__init__.py) ·
  [Exercise search](../app/routes/exercises.py#L61) ·
  [Session routes](../app/routes/sessions.py)
- **Ownership and persistence.** The current user comes from the signed session
  cookie. Program lookups include the user's ID, nested workout lookups include
  the program's ID, and session lookups include the user's ID. Routes use async
  SQLAlchemy repositories to query and persist data. The database dependency
  commits on success and rolls back on exceptions, and the workout lifecycle
  write routes explicitly commit before returning success. The database URL
  defaults to local SQLite and Alembic manages schema migrations.
  [Session middleware](../app/middleware/__init__.py) ·
  [Request dependencies](../app/dependencies.py) ·
  [Program lookup](../app/repositories/program_repo.py#L27) ·
  [Workout lookup](../app/repositories/workout_repo.py#L19) ·
  [Session lookup](../app/repositories/session_repo.py#L23) ·
  [Database setup](../app/db/__init__.py) · [Migrations](../alembic/env.py)
- **Read models.** The dashboard service composes counts and recent activity
  from repositories. Workout and session routes use view-building functions
  for muscle maps, history comparisons, and grouping sets for display.
  [Dashboard service](../app/services/dashboard.py) ·
  [Workout view functions](../app/services/workout_views.py)

## Domain relationships

See the [glossary](../GLOSSARY.md) for domain terms. The empty program page
currently prompts the user to add a “workout session,” but the action creates a
Workout in the plan. Starting that Workout creates a Workout Session.
[Empty program template](../app/frontend/templates/programs/detail.html#L147) ·
[Create workout route](../app/routes/workout.py#L80) ·
[Start route](../app/routes/sessions.py#L17)

| Record | What it represents |
| --- | --- |
| [Program](../app/db/models/program.py#L20) | A user's training plan with optional duration in weeks. Its workouts are ordered by day number. |
| [Workout](../app/db/models/program.py#L42) | A reusable plan within a program, with a name, optional notes, and ordered workout exercises. |
| [Exercise](../app/db/models/exercise.py) | A shared catalog entry with equipment, category, and muscle roles. Custom entries are shared across users. [Sharing test](../tests/test_web_flows.py#L306) |
| [Workout exercise](../app/db/models/program.py#L64) | One occurrence of an exercise in a workout. It carries the position and prescription of sets, reps, optional rest seconds, and optional notes. |
| [Workout session](../app/db/models/session.py#L16) | An instance of a user performing a workout. It holds start and finish timestamps, session notes, and the session's sets. A null finish timestamp means it is in progress. |
| [Session set](../app/db/models/session.py#L47) | A numbered set for one workout exercise in one session, with completion state, completion time, weight in kilograms, actual reps, and notes. |

## Plan a workout

1. **Create a program.** The program form requires a name and accepts an
   optional description and positive whole number of weeks. Submission saves the
   program for the signed-in user and redirects to its detail page.
   [Program form validation](../app/schemas/program.py) ·
   [Create program route](../app/routes/program.py#L85)
2. **Add a workout.** The workout form requires a name and accepts optional
   notes. The create route assigns a day number equal to the current workout
   count plus one, then redirects to the workout detail page.
   [Workout form validation](../app/schemas/workout.py) ·
   [Create workout route](../app/routes/workout.py#L80)
3. **Build the prescription.** On the workout detail page, the exercise picker
   searches the shared library and submits the selected exercise ID. The route
   adds it after the current workout exercises. Sets and reps must be positive
   whole numbers and default to 3 and 10. Rest seconds are optional and
   nonnegative. The route also accepts prescription notes.
   [Exercise picker](../app/frontend/templates/workouts/detail.html#L230) ·
   [Add exercise route](../app/routes/workout.py#L122) ·
   [Prescription validation](../app/schemas/workout.py#L16)
4. **Remove a workout exercise.** If any session sets reference the row, the
   repository archives it so those sets keep their exercise details. Otherwise
   it deletes the row. The route renumbers the remaining exercises. The plan
   and future starts use unarchived rows. For legacy sets whose referenced row
   is missing, session pages show “Removed exercise” alongside recorded values.
   [Remove exercise route](../app/routes/workout.py#L166) ·
   [Archiving and renumbering](../app/repositories/workout_repo.py#L88) ·
   [History preservation test](../tests/test_web_flows.py#L427) ·
   [Missing exercise test](../tests/test_web_flows.py#L478)

## Start and record a session

1. **Start.** The Start form posts to
   `/programs/{program_id}/workouts/{workout_id}/start`. The route checks
   ownership, loads the current exercises in position order, and returns HTTP
   422 for an empty workout. One write commits a new workout session and one
   incomplete session set for each prescribed set number, then redirects to
   `/sessions/{session_id}`. Set counts are established at start. The
   rows link back to the workout exercise for the prescription and exercise
   details. [Start button](../app/frontend/templates/workouts/detail.html#L56) ·
   [Start route](../app/routes/sessions.py#L17) ·
   [Session creation](../app/repositories/session_repo.py#L74) ·
   [Session set fields](../app/db/models/session.py#L47)
2. **Open the active session.** The session page loads the most recently
   finished session for the same workout and user. It matches prior values by
   workout exercise ID and set number. The page uses prior values as input
   placeholders and falls back to prescribed reps when a prior rep value is
   unavailable. It shows elapsed time and initially groups exercises by
   prescription position. Dragging cards reorders the current page in the
   browser. [Session view](../app/routes/sessions.py#L52) ·
   [Previous session lookup](../app/repositories/session_repo.py#L96) ·
   [Active session template](../app/frontend/templates/sessions/active.html) ·
   [Grouping logic](../app/services/workout_views.py#L161)
3. **Log sets.** The browser posts entered weight, reps, and notes to
   `/sessions/{session_id}/sets/{set_id}/log`. Blank numeric inputs use numeric
   placeholders when available. The route requires an owned, unfinished
   session and confirms the set belongs to it. Weight and reps are optional and
   both accept zero. Successful logging stores the values, marks the set
   complete with a timestamp, and returns JSON. The browser then disables the
   inputs and moves fully completed exercise cards to the bottom.
   [Browser logging](../app/frontend/templates/sessions/active.html#L230) ·
   [Log route](../app/routes/sessions.py#L92) ·
   [Log validation](../app/schemas/session.py) ·
   [Set persistence](../app/repositories/session_repo.py#L126)
4. **Finish or abandon.** Finish saves optional session notes and sets
   `finished_at`, even when some sets remain incomplete. The same URL
   then renders the finished session. Abandon and Delete use the same delete
   route, which removes the session and its sets. The Sessions list shows the
   latest 20 sessions for the user by start time, including in-progress
   sessions. [Session routes](../app/routes/sessions.py#L126) ·
   [Recent session query](../app/repositories/session_repo.py#L53) ·
   [Session model](../app/db/models/session.py#L16)

## Read the history

A finished session orders exercise groups by their earliest set completion
time and shows incomplete sets alongside logged ones. It summarizes completed
sets, reps, duration, and total kilograms lifted where available. Comparisons
use the latest session for the same user and workout that finished strictly
before the one being viewed. For matching workout exercise IDs, they compare
total reps and, when all compared sets have weights, average weight. The
workout detail page separately summarizes the latest finished session with
recorded reps for each current workout exercise and compares it with the
previous qualifying session for that exercise. That view reads sessions in
start-time order. Removing and re-adding a catalog exercise creates a new
workout exercise identity for comparison. [Finished session template](../app/frontend/templates/sessions/detail.html) ·
[History grouping and comparisons](../app/services/workout_views.py#L39) ·
[Workout history query](../app/repositories/session_repo.py#L40) ·
[Prior session lookup](../app/repositories/session_repo.py#L96) ·
[Add exercise persistence](../app/repositories/workout_repo.py#L47)

## Accepted decisions pending implementation

The [session history decision](adr/0001-preserve-workout-session-history.md)
records the agreed rules for concurrent sessions, retries and corrections,
and plan archiving. The behaviors below describe the current implementation.

- **Concurrent sessions.** Each successful Start request creates a fresh
  session. The repository has an active-session lookup, while the Start route
  goes directly to creation.
  [Start route](../app/routes/sessions.py#L17) ·
  [Repository methods](../app/repositories/session_repo.py#L64)
- **Repeat submissions.** The active page locks a set's inputs after logging.
  The log route can overwrite a completed set while the session is active, and
  the finish route can replace the finish timestamp and notes on a repeat
  submission.
  [Browser lock](../app/frontend/templates/sessions/active.html#L262) ·
  [Log and finish routes](../app/routes/sessions.py#L92) ·
  [Repository writes](../app/repositories/session_repo.py#L126)
- **Deleting a plan with history.** Workout and program deletion routes
  delegate directly to repository deletion. Session rows have a foreign key to
  the workout, and session rendering uses the linked workout.
  [Delete workout](../app/routes/workout.py#L197) ·
  [Delete program](../app/routes/program.py#L69) ·
  [Session foreign keys](../alembic/versions/26d2b01f5429_initial_schema.py#L167) ·
  [Session title link](../app/frontend/templates/sessions/detail.html#L20)

## Verification entry points

- The [lifecycle integration test](../tests/test_web_flows.py#L100) creates a
  program and workout, adds a two-set prescription, starts a session, logs one
  set, and verifies the finished session. Related tests cover
  [session ownership](../tests/test_web_flows.py#L240),
  [historical comparisons](../tests/test_web_flows.py#L511), and
  [invalid form values](../tests/test_web_flows.py#L602).
- The [active-session browser test](../e2e/test_session_page.py#L248) checks
  placeholder submission, saved set values, locked inputs, and finishing from a
  mobile viewport. The [comparison browser test](../e2e/test_session_page.py#L219)
  checks the finished session display. [Test commands](testing.md)
