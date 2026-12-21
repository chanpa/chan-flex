"""Copy only a Workout's prescription, leaving Runs and schedules in place."""

import hashlib
import json
from dataclasses import dataclass

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Workout, WorkoutExercise
from app.repositories.program_repo import ProgramRepository
from app.repositories.workout_repo import WorkoutRepository
from app.services.exercise_revisions import reviewed_exercise
from app.services.plan_writes import (
    PlanNotFound,
    PlanUnavailable,
    lock_owned_program,
    set_copy_role,
)


def _check_copyable(workout: Workout) -> None:
    for row in workout.exercises:
        if row.exercise.official_key and row.exercise.is_archived:
            raise PlanUnavailable(
                f"{row.prescribed_name} is retired. Replace it before copying this Workout."
            )


def _prescription(row: WorkoutExercise) -> dict:
    return dict(
        exercise_id=row.exercise_id,
        position=row.position,
        option_index=row.option_index,
        published_equipment=row.published_equipment
        or {
            "exercise": reviewed_exercise(row.exercise),
            "requirements": row.exercise.requirements,
        },
        sets=row.sets,
        reps=row.reps,
        seconds=row.seconds,
        load_kg=row.load_kg,
        side=row.side,
        rest_seconds=row.rest_seconds,
        targets=row.targets,
        measurement_units=row.measurement_units,
        notes=row.notes,
    )


def _revision_prescription(row: WorkoutExercise) -> dict:
    # Preserve saved revisions for unchanged copies made before timed sets.
    fields = _prescription(row)
    for field, default in (("seconds", None), ("load_kg", None), ("side", "together")):
        if fields[field] == default:
            del fields[field]
    return fields


def revision(workout: Workout) -> str:
    # Option identity matters even when two alternatives look identical.
    content = [
        workout.id,
        workout.name,
        workout.notes,
        [(row.id, _revision_prescription(row)) for row in workout.exercises],
    ]
    if workout.cover:
        content.append(workout.cover)
    return hashlib.sha256(json.dumps(content, sort_keys=True).encode()).hexdigest()


@dataclass(frozen=True)
class Review:
    placement: Workout
    source: Workout

    @property
    def token(self):
        return revision(self.placement) + revision(self.source)

    def apply(self, token: str):
        if not token or token != self.token:
            raise PlanUnavailable("The Workout changed. Review it again.")
        # Keep IDs of surviving options so performed choices stay remembered.
        # Retire removed rows for sessions that captured an older prescription.
        existing = {}
        for row in self.placement.exercises:
            row.is_archived = True
            if row.source_option_id:
                existing[row.source_option_id] = row
        for option in self.source.exercises:
            row = existing.get(option.id)
            if row is None:
                row = WorkoutExercise(source_option_id=option.id)
                self.placement.exercises.append(row)
            row.is_archived = False
            for field, value in _prescription(option).items():
                setattr(row, field, value)
        self.placement.cover = self.source.cover or 0
        self.placement.name = self.source.name
        self.placement.notes = self.source.notes
        self.placement.source_revision = revision(self.source)


class WorkoutCopies:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.workouts = WorkoutRepository(db)

    async def source(
        self, user_id: str, workout_id: str, program_id: str | None = None
    ):
        workout = await self.workouts.get_by_id(
            workout_id, program_id, user_id=user_id, fresh=True
        )
        if workout is None:
            raise PlanNotFound("Workout not found")
        if workout.is_archived:
            raise PlanUnavailable("Restore this Workout before copying it.")
        return workout

    @staticmethod
    def placement(source):
        copy = WorkoutCopies.independent(source)
        copy.source_workout_id = source.id
        copy.source_revision = revision(source)
        for option, row in zip(copy.exercises, source.exercises, strict=True):
            option.source_option_id = row.id
        return copy

    @staticmethod
    def independent(source):
        _check_copyable(source)
        return Workout(
            name=source.name,
            cover=source.cover or 0,
            notes=source.notes,
            catalog_origin=source.catalog_origin,
            exercises=[
                WorkoutExercise(**_prescription(row)) for row in source.exercises
            ],
        )

    async def from_library(self, user_id, workout_id, expected):
        source = await self.source(user_id, workout_id)
        if revision(source) != expected:
            raise PlanUnavailable("The Library Workout changed. Choose it again.")
        return self.placement(source)

    async def copy(
        self,
        user_id: str,
        program_id: str,
        workout_id: str,
        *,
        to_library: bool,
        role=None,
    ) -> str:
        program = await lock_owned_program(self.db, user_id, program_id)
        if program.is_archived:
            raise PlanUnavailable("Restore this Program first.")
        source = await self.source(
            user_id, workout_id, program_id if to_library else None
        )
        copy = self.placement(source)
        if to_library:
            copy.library_user_id = user_id
        else:
            copy.program_id = program.id
            copy.day_number = len(program.workouts) + 1
        set_copy_role(copy, role)
        self.db.add(copy)
        await self.db.flush()
        result = copy.id
        await self.db.commit()
        return result

    async def review(self, user_id: str, program_id: str, workout_id: str) -> Review:
        program = await ProgramRepository(self.db).get_owned_program(
            program_id, user_id
        )
        if not program:
            raise PlanNotFound("Program not found")
        if program.is_archived:
            raise PlanUnavailable("Restore this Program first.")
        placement = await self.source(user_id, workout_id, program_id)
        if not placement.source_workout_id:
            raise PlanNotFound("No Library source")
        source = await self.source(user_id, placement.source_workout_id)
        return Review(placement, source)

    async def adopt(self, user_id: str, program_id: str, workout_id: str, token: str):
        await lock_owned_program(self.db, user_id, program_id)
        review = await self.review(user_id, program_id, workout_id)
        _check_copyable(review.source)
        review.apply(token)
        await self.db.commit()
