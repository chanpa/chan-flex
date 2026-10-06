from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import User, Workout
from app.db.models.exercise import MuscleGroup, MuscleRole
from app.dependencies import get_db, require_current_user
from app.frontend import render
from app.repositories.exercise_repo import ExerciseRepository
from app.repositories.program_repo import ProgramRepository
from app.repositories.session_repo import SessionRepository
from app.repositories.workout_repo import WorkoutRepository

router = APIRouter(prefix="/programs/{program_id}/workouts", tags=["workouts"])


@router.get("/new", response_class=HTMLResponse)
async def new_workout_form(
    request: Request,
    program_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    program = await ProgramRepository(db).get_by_id(program_id, current_user.id)
    if not program:
        raise HTTPException(status_code=404, detail="Program not found")

    return render(
        request,
        "workouts/new.html",
        {
            "program": program,
        },
        current_user=current_user,
        active_page="programs",
    )


@router.get("/{workout_id}", response_class=HTMLResponse)
async def get_workout(
    request: Request,
    program_id: str,
    workout_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    program = await ProgramRepository(db).get_by_id(program_id, current_user.id)
    if not program:
        raise HTTPException(status_code=404, detail="Program not found")

    workout = await WorkoutRepository(db).get_by_id(workout_id, program_id)
    if not workout:
        raise HTTPException(status_code=404, detail="Workout not found")

    # Aggregate muscles worked in this workout and determine highest role per muscle
    role_priority = {
        MuscleRole.PRIMARY: 3,
        MuscleRole.SECONDARY: 2,
        MuscleRole.TERTIARY: 1,
    }
    muscle_roles: dict[MuscleGroup, MuscleRole] = {}
    for we in workout.exercises:
        for em in we.exercise.muscles:
            current = muscle_roles.get(em.muscle)
            if not current or role_priority[em.role] > role_priority[current]:
                muscle_roles[em.muscle] = em.role

    # Map muscle groups to colors for the frontend diagram
    def color_for(muscle: MuscleGroup) -> str:
        role = muscle_roles.get(muscle)
        if role is None:
            return "#ffffff"  # not worked
        if role == MuscleRole.PRIMARY:
            return "#ef4444"  # red
        if role == MuscleRole.SECONDARY:
            return "#facc15"  # yellow
        if role == MuscleRole.TERTIARY:
            return "#22c55e"  # green
        return "#ffffff"

    muscle_colors = {m.value: color_for(m) for m in MuscleGroup}

    # Build a list of muscles with color and a sort key so the template can
    # show the "Muscle Focus" legend ordered by color, then alphabetically.
    # Color priority: red (primary), yellow (secondary), green (tertiary), white (not worked).
    def color_priority(hex_color: str) -> int:
        match hex_color.lower():
            case "#ef4444":
                return 0  # primary
            case "#facc15":
                return 1  # secondary
            case "#22c55e":
                return 2  # tertiary
            case _:
                return 3  # not worked / default

    muscle_focus = sorted(
        (
            {
                "name": m.value.replace("_", " ").capitalize(),
                "key": m.value,
                "color": muscle_colors[m.value],
                "sort_key": (
                    color_priority(muscle_colors[m.value]),
                    m.value,
                ),
            }
            for m in MuscleGroup
        ),
        key=lambda x: x["sort_key"],
    )

    past_sessions = await SessionRepository(db).get_for_workout(
        workout_id, current_user.id
    )
    completed_sessions = [session for session in past_sessions if session.finished_at]
    exercise_progress = {}

    for workout_exercise in workout.exercises:
        history = []
        for session in completed_sessions:
            sets = sorted(
                (
                    session_set
                    for session_set in session.sets
                    if session_set.workout_exercise_id == workout_exercise.id
                    and session_set.completed
                    and session_set.reps_completed is not None
                ),
                key=lambda session_set: session_set.set_number,
            )
            if not sets:
                continue

            weighted = all(session_set.weight_kg is not None for session_set in sets)
            total_reps = sum(session_set.reps_completed for session_set in sets)
            average_weight = (
                sum(session_set.weight_kg for session_set in sets) / len(sets)
                if weighted
                else None
            )
            if all(
                (session_set.weight_kg, session_set.reps_completed)
                == (sets[0].weight_kg, sets[0].reps_completed)
                for session_set in sets
            ):
                if weighted:
                    weight = f"{sets[0].weight_kg:g}"
                    summary = f"{len(sets)} × {sets[0].reps_completed} @ {weight} kg"
                else:
                    summary = f"{len(sets)} × {sets[0].reps_completed} reps"
            else:
                set_summaries = [
                    (
                        f"{session_set.weight_kg:g} kg × {session_set.reps_completed}"
                        if session_set.weight_kg is not None
                        else f"{session_set.reps_completed} reps"
                    )
                    for session_set in sets[:3]
                ]
                if len(sets) > 3:
                    set_summaries.append(f"+{len(sets) - 3} more")
                summary = " · ".join(set_summaries)

            history.append(
                {
                    "date": session.finished_at.strftime("%b %-d"),
                    "summary": summary,
                    "total_reps": total_reps,
                    "average_weight": average_weight,
                }
            )

        if history:
            latest = history[0]
            comparison = None
            if len(history) > 1:
                previous = history[1]
                items = []

                if (
                    latest["average_weight"] is not None
                    and previous["average_weight"] is not None
                ):
                    weight_change = (
                        latest["average_weight"] - previous["average_weight"]
                    )
                    weight_direction = (
                        "up"
                        if weight_change > 0
                        else "down"
                        if weight_change < 0
                        else "same"
                    )
                    weight_label = (
                        f"Weight {weight_direction} {abs(weight_change):g} kg"
                        if weight_change
                        else "Weight same"
                    )
                    items.append({"label": weight_label, "direction": weight_direction})

                reps_change = latest["total_reps"] - previous["total_reps"]
                reps_direction = (
                    "up" if reps_change > 0 else "down" if reps_change < 0 else "same"
                )
                reps_label = (
                    f"Reps {reps_direction} {abs(reps_change)}"
                    if reps_change
                    else "Reps same"
                )
                items.append({"label": reps_label, "direction": reps_direction})

                comparison = {"items": items}
            exercise_progress[workout_exercise.id] = {
                "date": latest["date"],
                "summary": latest["summary"],
                "comparison": comparison,
            }

    return render(
        request,
        "workouts/detail.html",
        {
            "program": program,
            "workout": workout,
            "muscle_colors": muscle_colors,
            "muscle_focus": muscle_focus,
            "past_sessions": past_sessions,
            "exercise_progress": exercise_progress,
        },
        current_user=current_user,
        active_page="programs",
    )


@router.post("", response_class=HTMLResponse)
async def create_workout(
    request: Request,
    program_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    program = await ProgramRepository(db).get_by_id(program_id, current_user.id)
    if not program:
        raise HTTPException(status_code=404, detail="Program not found")

    form = await request.form()
    errors = {}

    name = form.get("name", "").strip()
    if not name:
        errors["name"] = "Name is required"

    if errors:
        return render(
            request,
            "workouts/new.html",
            {
                "program": program,
                "errors": errors,
                "form": form,
            },
            current_user=current_user,
            active_page="programs",
            status_code=422,
        )

    day_number = len(program.workouts) + 1
    workout = Workout(
        program_id=program_id,
        name=name,
        day_number=day_number,
        notes=form.get("notes") or None,
    )
    db.add(workout)
    await db.commit()
    await db.refresh(workout)

    return RedirectResponse(
        url=f"/programs/{program_id}/workouts/{workout.id}", status_code=303
    )


@router.post("/{workout_id}/exercises", response_class=HTMLResponse)
async def add_exercise(
    request: Request,
    program_id: str,
    workout_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    program = await ProgramRepository(db).get_by_id(program_id, current_user.id)
    if not program:
        raise HTTPException(status_code=404, detail="Program not found")

    workout_repo = WorkoutRepository(db)
    workout = await workout_repo.get_by_id(workout_id, program_id)
    if not workout:
        raise HTTPException(status_code=404, detail="Workout not found")

    form = await request.form()
    exercise_id = form.get("exercise_id", "").strip()
    if not exercise_id:
        raise HTTPException(status_code=422, detail="exercise_id is required")

    exercise = await ExerciseRepository(db).get_by_id(exercise_id)
    if not exercise:
        raise HTTPException(status_code=404, detail="Exercise not found")

    position = len(workout.exercises) + 1
    await workout_repo.add_exercise(
        workout_id=workout_id,
        exercise_id=exercise_id,
        position=position,
        sets=int(form.get("sets") or 3),
        reps=int(form.get("reps") or 10),
        rest_seconds=int(form["rest_seconds"]) if form.get("rest_seconds") else None,
        notes=form.get("notes") or None,
    )
    await db.commit()

    return RedirectResponse(
        url=f"/programs/{program_id}/workouts/{workout_id}", status_code=303
    )


@router.post(
    "/{workout_id}/exercises/{workout_exercise_id}/delete", response_class=HTMLResponse
)
async def remove_exercise(
    request: Request,
    program_id: str,
    workout_id: str,
    workout_exercise_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    program = await ProgramRepository(db).get_by_id(program_id, current_user.id)
    if not program:
        raise HTTPException(status_code=404, detail="Program not found")

    workout_repo = WorkoutRepository(db)
    removed = await workout_repo.remove_exercise(workout_exercise_id, workout_id)
    if not removed:
        raise HTTPException(status_code=404, detail="Exercise not found in workout")

    await workout_repo.reorder_exercises(workout_id)
    await db.commit()

    return RedirectResponse(
        url=f"/programs/{program_id}/workouts/{workout_id}", status_code=303
    )


@router.post("/{workout_id}/delete", response_class=HTMLResponse)
async def delete_workout(
    request: Request,
    program_id: str,
    workout_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_current_user),
):
    program = await ProgramRepository(db).get_by_id(program_id, current_user.id)
    if not program:
        raise HTTPException(status_code=404, detail="Program not found")

    workout_repo = WorkoutRepository(db)
    workout = await workout_repo.get_by_id(workout_id, program_id)
    if not workout:
        raise HTTPException(status_code=404, detail="Workout not found")

    await workout_repo.delete(workout_id, program_id)
    return RedirectResponse(url=f"/programs/{program_id}", status_code=303)
