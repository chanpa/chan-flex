# Reviewing Community Program and Exercise reports

There is no application report inbox. An authorized operator with production shell and database access may run:

```sh
uv run python scripts/review_community_reports.py
```

The CLI prints confidential JSON lines containing reason, reporter identity, timestamp, listing/revision, and snapshot. Do not copy output into public tickets or logs. Operator authorization is enforced by server shell/database access.

Exercise snapshots include `"kind": "exercise"` and the reviewed public fields.
