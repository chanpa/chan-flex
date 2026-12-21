"""Project private placement reminders from retained training history."""

from datetime import date, datetime, timedelta, timezone

from sqlalchemy import select

from app.db.models import Program, ProgramRun, WorkoutSession
from app.db.models.program import WEEKDAYS
from app.services.plan_writes import PlanNotFound, PlanUnavailable, lock_owned_program
from app.repositories.session_repo import qualifying_finish
from app.services.timezones import local_datetime, local_today


async def update_reminder(db, user, program_id, workout_id, form):
    program = await lock_owned_program(db, user.id, program_id)
    workout = next((w for w in program.workouts if w.id == workout_id), None)
    if not workout:
        raise PlanNotFound("Workout not found")
    if not workout.is_available_in(program) or workout.role != "supplementary":
        raise PlanUnavailable("Choose an available Supplementary Workout.")
    action = form.get("action", "save")
    today = local_today(user.timezone)
    state = workout.reminder or {}
    if action == "recommend":
        workout.recommendation = parse_rule(form)
        await db.commit()
        return
    if action == "save":
        rule = parse_rule(form)
        if rule["mode"] == "count":
            scope = form.get("scope", default_scope(program))
            if scope not in ("same", "all", "selected"):
                raise ValueError
            rule["scope"] = scope
            if scope == "selected":
                ids = set(form.getlist("program"))
                owned = set(
                    await db.scalars(
                        select(Program.id).where(
                            Program.user_id == user.id,
                            Program.is_archived.is_(False),
                            Program.following_paused.is_(False),
                        )
                    )
                )
                if not ids or not ids <= owned:
                    raise ValueError
                rule["programs"] = sorted(ids)
        first = first_date(form.get("first"))
        prior = state.get("rule", {})
        if {**prior, "placement": rule["placement"]} != rule or first != state.get(
            "first"
        ):
            state = fresh(rule, first)
        elif prior != rule:
            state = {**state, "rule": rule}
    elif action == "disable":
        state = fresh({"mode": "manual"})
    elif not state or state["rule"]["mode"] == "manual":
        raise ValueError
    elif action == "reset":
        state = fresh({**state["rule"], "placement": "either"})
    elif action in ("tomorrow", "snooze", "skip"):
        until = today + timedelta(days=1)
        if action == "snooze":
            until = date.fromisoformat(form["until"])
            if not today < until <= date(9700, 1, 1):
                raise ValueError
        if action == "skip" and state["rule"]["mode"] == "count":
            state = fresh(state["rule"])
        else:
            if action == "skip":
                until = next_date(state["rule"], today)
            state = {**state, "deferred": until.isoformat(), "changed": now()}
    else:
        raise ValueError
    if state != workout.reminder:
        state["custom"] = True
        # Preserve event order when a finish and a reset share a clock tick.
        stamp = state.get("changed", state["since"])
        state["deferred_after" if "changed" in state else "excluded"] = list(
            await db.scalars(
                select(WorkoutSession.id).where(
                    WorkoutSession.user_id == user.id,
                    WorkoutSession.finished_at == datetime.fromisoformat(stamp),
                )
            )
        )
    workout.reminder = state
    await db.commit()


def default_scope(program):
    return (
        "same"
        if any(w.role == "regular" for w in program.available_workouts)
        else "all"
    )


def now():
    return datetime.now(timezone.utc).replace(tzinfo=None).isoformat()


def first_date(value):
    if value and date.fromisoformat(value) > date(9700, 1, 1):
        raise ValueError
    return value or None


def fresh(rule, first=None):
    return {"rule": rule, "since": now(), "first": first}


def parse_rule(form):
    mode = form["mode"]
    placement = form.get("placement", "either")
    if mode not in (
        "manual",
        "days",
        "weeks",
        "weekdays",
        "count",
    ) or placement not in ("either", "before", "after"):
        raise ValueError
    rule = {"mode": mode, "placement": placement}
    if mode == "weekdays":
        days = [day for day in WEEKDAYS if day in form.getlist("weekday")]
        if not days:
            raise ValueError
        rule["weekdays"] = days
    elif mode != "manual":
        every = int(form["every"])
        if not 1 <= every <= 9999:
            raise ValueError
        rule["every"] = every
    return rule


def next_date(rule, day):
    if rule["mode"] == "weekdays":
        return day + timedelta(
            days=min(
                (WEEKDAYS.index(d) - day.weekday()) % 7 or 7 for d in rule["weekdays"]
            )
        )
    return day + timedelta(**{rule["mode"]: rule["every"]})


def due_date(state, last, zone, regular, program_id, last_id):
    rule = state["rule"]
    deferred = None
    if state.get("deferred") and (
        not last
        or last < datetime.fromisoformat(state["changed"])
        or last_id in state.get("deferred_after", [])
    ):
        deferred = date.fromisoformat(state["deferred"])
    if rule["mode"] == "count":
        boundary = last or datetime.fromisoformat(state["since"])
        sources = {"same": [program_id], "selected": rule.get("programs")}.get(
            rule["scope"]
        )
        qualifying = [
            at
            for pid, at, sid in regular
            if (sources is None or pid in sources)
            and (
                at > boundary
                or (
                    not last and at == boundary and sid not in state.get("excluded", [])
                )
            )
        ]
        if len(qualifying) < rule["every"]:
            return None
        day = local_datetime(qualifying[rule["every"] - 1], zone).date()
        if not last and state.get("first"):
            day = max(day, date.fromisoformat(state["first"]))
        return max(day, deferred) if deferred else day
    if deferred:
        return deferred
    if last:
        return next_date(rule, local_datetime(last, zone).date())
    initial = local_datetime(datetime.fromisoformat(state["since"]), zone).date()
    if state.get("first"):
        initial = max(initial, date.fromisoformat(state["first"]))
    if rule["mode"] == "weekdays":
        return next_date(rule, initial - timedelta(days=1))
    return initial


async def suggestions(db, user_id, zone, followed, today):
    placements = [
        (item.status.program, w)
        for item in followed
        for _, w in item.workouts
        if w.role == "supplementary"
        and w.reminder
        and w.reminder["rule"]["mode"] != "manual"
    ]
    return await placement_dates(db, user_id, zone, placements, today)


async def placement_dates(db, user_id, zone, placements, today):
    if not placements:
        return [], []
    sessions = WorkoutSession
    finishes = await db.execute(
        select(
            sessions.id,
            sessions.workout_id,
            ProgramRun.program_id,
            sessions.workout_role,
            sessions.finished_at,
        )
        .join(ProgramRun, ProgramRun.id == sessions.program_run_id)
        .where(qualifying_finish(user_id), sessions.program_run_id.is_not(None))
        .order_by(sessions.finished_at)
    )
    regular = []
    latest = {}
    for sid, wid, pid, role, at in finishes:
        if role == "regular":
            regular.append((pid, at, sid))
        elif role == "supplementary":
            latest[wid] = (at, sid)
    entries = []
    for program, workout in placements:
        state = workout.reminder
        identities = [workout.id, *state.get("prior", [])]
        last, sid = max(
            (latest[key] for key in identities if key in latest), default=(None, None)
        )
        if last and (
            last < datetime.fromisoformat(state["since"])
            or sid in state.get("excluded", [])
        ):
            last = None
        due = due_date(state, last, zone, regular, program.id, sid)
        entries.append((due, program, workout))
    entries.sort(key=lambda e: e[0] or date.max)
    return [e for e in entries if e[0] and e[0] <= today], [
        e for e in entries if not e[0] or e[0] > today
    ]
