# #384 migration and application rollback rehearsal

SQLite and PostgreSQL 17.9 passed both rounds using disposable databases, archived eb6db6e and 93b98b6, signed local sessions and in-process ASGI requests. Production-mode runtime checks used dummy configuration. No live data, release or downgrade. This covers persistence for ACCESS-02, HOME-01, PLAN-01, PLAN-09, SESSION-01, SESSION-03 and SESSION-10.

- **seed** ran the earlier migrations to 20261224_catalog_enums. Two users, a Program with a Workout, a Community Program snapshot, a followed copy and a Finished Session with 42.5 kg × 8 populated the database. The earlier runtime check passed.
- **edit** ran the integration runtime migration through 20261229_hold_preferences. Checked 2500 g, weekly goal 4, three seconds, cues off and null covers and template origin. Posted 1250 g, goal 7, ten seconds and cues on through Settings. Assigned Program and Workout covers 2 and 3 and a Community template origin through the ORM. Started another session.
- **rollback** reopened Settings, Program and session history using the earlier application. Saved Asia/Tokyo, finished the integration session and created a third user who followed the same publication.
- **verify** reran integration migration and runtime check. Confirmed both sets of preferences, defaults on both other accounts, covers and origin, null new fields on the earlier writer’s copy, copies tied to the same listing at revision 1, the logged set, finish notes and both finishes in the same Run. Catalog synchronization reported 107 unchanged on rerun.

**Recovery constraint** — The untouched earlier production runtime rejected the expanded schema on both engines with “Schema does not match this image”. Its ASGI routes worked when tested directly. As documented in the [rollout guide](../rollout.md), a schema-changing rollout requires manual recovery. Keep all five added Alembic files when reverting the application. In a separate round on each engine, eb6db6e with those five files from 93b98b6 passed production runtime check, migrate and check, followed by the same rollback writes and integration verification. No Docker rollout, live OAuth, destructive downgrade, multiple publication revisions or browser interaction was tested here.

## Recovery after #386

The rehearsal above ended at `20261229_hold_preferences`. If the database has advanced to `20261230_exercise_copies`, retain that sixth migration alongside the previous five in the recovery image. Downgrading drops the table that links private Exercise copies to catalog revisions.

Passed on disposable SQLite and PostgreSQL 17.9 databases with archived application code and signed in-process HTTP requests. Upgraded populated 9d9c191 to 8afb77c, ran 9d9c191 with the new migration retained, then migrated back to 8afb77c. Runtime checks passed at each compatible step.

- **EX-02, EX-03** — Checked that `exercise_copies` started empty. Copied a catalog Exercise, edited its private instructions before and during rollback and verified the owner, source ID, private ID and reviewed revision stayed identical. Another account received 404. The catalog excluded private edits. Retrying Copy reopened the same Exercise and left exactly one link.
- **PLAN-09, SESSION-01, SESSION-03** — Preserved a followed Program at revision 1, covers, template origin, Settings and a Finished Session with 42.5 kg × 8. The earlier app changed the time zone, finished a session started by the candidate and followed the publication for a third account. Verified those writes after re-upgrade.

**Manual recovery required after migration.** The unchanged earlier runtime rejected the newer schema on both engines. Keep `20261230_exercise_copies.py` in the rollback build to retain links and pass the schema check. No destructive downgrade, Docker rollout or live data was involved.

## Recovery after #388

The rehearsal used disposable SQLite and PostgreSQL 17.9 databases, the earlier app at `3d7e0dc`, signed local requests and the candidate with `20261231_session_undo`. Both engines passed the following sequence for SESSION-03, SESSION-04 and SESSION-05.

1. Log 42.5 kg × 8 on the earlier version. Upgrade and reopen the same active Session. Undo of that pre-upgrade set returns 409. Log 40 kg × 8, undo it and log 45 kg × 8 in the replacement row.
2. Verify that the earlier runtime rejects the expanded schema. Preserve the migration in a recovery build of the earlier app. Invalidate outstanding Undo actions as described below, then check the recovery runtime.
3. Log 30 kg × 8 and finish with notes on the recovery build. Upgrade again and check the same three saved sets, notes, five-second preparation preference and empty Undo state. Open Dashboard, Progress, Library, Sessions and Settings.

**Manual recovery after migration** requires keeping `20261231_session_undo.py` with the earlier migrations in the recovery image. Follow the [rollout guide](../rollout.md) for backups and stop all writers first. The earlier app cannot invalidate an outstanding Undo action when it changes results. Before starting that app, run this statement once on the expanded schema in a transaction and commit it.

```sql
UPDATE workout_sessions
SET undo_result_id = NULL, result_revision = result_revision + 1
WHERE undo_result_id IS NOT NULL;
```

This clears pending Undo actions while keeping all recorded results. The rehearsal used in-process requests and runtime commands. No live database, Docker release or destructive downgrade was involved.
