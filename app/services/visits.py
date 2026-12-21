"""One private visit, serialized with the person's session writes."""

from sqlalchemy import select

from app.db.models import User
from app.db.models.user import TrainingVisit
from app.services.dashboard import DashboardService


class VisitChanged(Exception):
    pass


async def read(db, user_id):
    return await db.scalar(
        select(TrainingVisit.state).where(TrainingVisit.user_id == user_id)
    )


async def save(db, user_id, visit):
    current = await db.get(TrainingVisit, user_id)
    if current and visit:
        current.state = visit
    elif current:
        await db.delete(current)
    elif visit:
        db.add(TrainingVisit(user_id=user_id, state=visit))


def placement(program, workout):
    return {
        "program": program.id,
        "workout": workout.id,
        "role": workout.role,
        "label": f"{program.name} · {workout.name} · Placement {workout.day_number}",
    }


async def arrange(db, user_id, program_id, workout_id, choices):
    user = await db.get(User, user_id)
    data = await DashboardService(db).training_choices(user_id, user.timezone)
    regular = next(
        (
            placement(item.status.program, workout)
            for item in data["followed_programs"]
            if item.status.program.id == program_id
            for _, workout in item.workouts
            if workout.id == workout_id and workout.role == "regular"
        ),
        None,
    )
    if (
        not regular
        or not choices
        or not choices.keys() <= {w.id for _, _, w in data["due"]}
    ):
        raise VisitChanged
    before, after, preferences = [], [], []
    for _, program, workout in data["due"]:
        order = choices.get(workout.id, "omit")
        if order == "omit":
            continue
        if order not in ("before", "after"):
            raise VisitChanged
        preferences.append((workout, order))
        (before if order == "before" else after).append(placement(program, workout))
    return [*before, regular, *after], preferences


async def pending(db, user_id, token, *, starting=False):
    visit = await read(db, user_id)
    if starting and visit and visit.get("started_from") == token:
        return visit["queue"]
    if not visit or visit.get("token") != token:
        raise VisitChanged
    return visit["queue"]


async def transition(db, session, *, abandoned=False):
    visit = await read(db, session.user_id)
    if not visit or visit.get("active") != session.id:
        return False
    queue = visit["queue"] if abandoned else visit["queue"][1:]
    handoff = (
        {"queue": queue, "token": session.id, "retry": abandoned} if queue else None
    )
    await save(db, session.user_id, handoff)
    return True


def remember(preferences):
    for workout, order in preferences:
        state = workout.reminder
        if state["rule"].get("placement") != order:
            workout.reminder = {
                **state,
                "rule": {**state["rule"], "placement": order},
                "custom": True,
            }
