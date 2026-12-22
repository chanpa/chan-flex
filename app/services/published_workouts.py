"""The shared Workout format for Official and Community publications."""

import hashlib
from dataclasses import dataclass
from itertools import groupby

from app.db.models import Workout, WorkoutExercise
from app.published_equipment_v1 import PUBLISHED_EQUIPMENT
from app.services.cardio_results import cardio_measurement_rows
from app.services.cardio_targets import CardioValue, target_units
from app.services.catalog_covers import workout_cover
from app.services.equipment import (
    EquipmentContext,
    describe_requirements,
    valid_requirements,
)
from app.services.reminders import fresh
from app.services.exercise_revisions import reviewed_exercise


@dataclass(frozen=True)
class PublishedOption:
    name: str
    exercise: dict | None
    unresolved: bool
    activity_type: str | None
    sets: int | None
    reps: int | None
    seconds: int | None
    side: str
    load_kg: float | None
    rest_seconds: int | None
    notes: str | None
    targets: dict[str, CardioValue] | None
    measurement_units: dict[str, str] | None
    saved_equipment: str | None
    equipment: tuple[str | None, ...]
    requirements: frozenset[str] | None

    @property
    def reference(self):
        if self.exercise:
            return self.exercise["id"], self.exercise["revision"]
        return self.name, self.saved_equipment

    @property
    def requirements_label(self) -> str:
        return describe_requirements(
            sorted(self.requirements) if self.requirements is not None else None
        )

    @property
    def cardio_targets(self) -> list[str]:
        rows = cardio_measurement_rows(self.targets or {}, self.measurement_units or {})
        return [f"{row['label']} {row['display']}" for row in rows]

    def same_prescription(self, other: PublishedOption | None) -> bool:
        return (
            other is not None
            and (
                not self.exercise
                or not other.exercise
                or self.exercise["revision"] == other.exercise["revision"]
            )
            and self._training_details() == other._training_details()
        )

    def _training_details(self) -> tuple:
        # Older snapshots can omit empty values.
        return (
            self.name,
            self.requirements,
            self.sets,
            self.reps,
            self.seconds,
            self.side,
            self.load_kg,
            self.rest_seconds,
            self.notes or "",
            self.targets or {},
            self.measurement_units or {},
        )


def _option(row: dict) -> PublishedOption:
    name = row["name"]
    # Preserve the old category filter independently from verified requirements.
    equipment = ()
    if "equipment" in row:
        equipment = (row["equipment"],)
    elif name in PUBLISHED_EQUIPMENT:
        equipment = (PUBLISHED_EQUIPMENT[name],)

    items = row.get("requirements")
    requirements = None
    if valid_requirements(
        items, EquipmentContext(name, row.get("equipment"), row.get("activity_type"))
    ):
        requirements = frozenset(items)

    targets = row.get("targets")
    units = row.get("measurement_units")
    if targets is not None and units is None:
        # An empty mapping stops republication from guessing missing units.
        units = {}
    return PublishedOption(
        name=name,
        exercise=row.get("exercise"),
        unresolved=row.get("unresolved", False),
        activity_type=row.get(
            "activity_type", (row.get("exercise") or {}).get("activity_type")
        ),
        sets=row.get("sets"),
        reps=row.get("reps"),
        seconds=row.get("seconds"),
        side=row.get("side", "together"),
        load_kg=row.get("load_kg"),
        rest_seconds=row.get("rest_seconds"),
        notes=row.get("notes"),
        targets=targets,
        measurement_units=units,
        saved_equipment=row.get("equipment"),
        equipment=equipment,
        requirements=requirements,
    )


@dataclass(frozen=True)
class PublishedWorkout:
    name: str
    notes: str | None
    positions: list[list[PublishedOption]]
    cover: int = 0
    role: str = "regular"
    recommendation: dict | None = None
    publication_key: str | None = None
    count_scope: str = "same"
    catalog_origin: dict | None = None

    @property
    def recommended_rule(self) -> dict:
        rule = self.recommendation or {"mode": "manual"}
        if rule["mode"] == "count":
            return {**rule, "scope": self.count_scope}
        return rule

    @property
    def recommendation_label(self):
        return schedule_label(self.recommended_rule)

    def options(self) -> dict[tuple[int, int], PublishedOption]:
        return {
            (position, index): option
            for position, choices in enumerate(self.positions, 1)
            for index, option in enumerate(choices)
        }


def schedule_label(rule: dict) -> str:
    mode = rule.get("mode", "manual")
    if mode == "manual":
        label = "Manual only"
    elif mode == "weekdays":
        label = ", ".join(rule["weekdays"])
    elif rule["every"] == 1:
        label = {
            "days": "Every day",
            "weeks": "Every week",
            "count": "After each regular workout",
        }[mode]
    else:
        unit = "regular workouts" if mode == "count" else mode
        label = f"Every {rule['every']} {unit}"
    if mode == "count" and "scope" in rule:
        label += {
            "same": " in this Program",
            "all": " across all followed Programs",
            "selected": " across selected Programs",
        }[rule["scope"]]
    if rule.get("placement") in ("before", "after"):
        label += f" · {rule['placement'].title()} Regular Workout"
    return label


def published_workouts(
    snapshot: dict, *, official_program_id: str | None = None
) -> list[PublishedWorkout]:
    mixed = any(w.get("role", "regular") == "regular" for w in snapshot["workouts"])
    return [
        PublishedWorkout(
            name=workout["name"],
            cover=workout_cover(workout, official_program_id, day),
            role=workout.get("role", "regular"),
            recommendation=workout.get("recommendation"),
            count_scope="same" if mixed else "all",
            publication_key=workout.get("publication_key"),
            catalog_origin=workout.get("catalog_origin"),
            notes=workout.get("notes"),
            positions=[
                [_option(row), *map(_option, row.get("alternatives", []))]
                for row in workout["exercises"]
            ],
        )
        for day, workout in enumerate(snapshot["workouts"], 1)
    ]


def _publication_units(item: WorkoutExercise) -> dict[str, str] | None:
    if item.measurement_units is not None:
        return item.measurement_units
    if not item.targets:
        return None
    return target_units(item.exercise, item.targets)


def _snapshot_position(options: list[WorkoutExercise], releases: dict) -> dict:
    first, *alternatives = [_snapshot_option(item, releases) for item in options]
    if alternatives:
        first["alternatives"] = alternatives
    return first


def _snapshot_option(item: WorkoutExercise, releases: dict) -> dict:
    exercise = (
        releases.get(item.exercise_id)
        or item.reviewed_exercise
        or reviewed_exercise(item.exercise)
    )
    return {
        "name": exercise["name"],
        "exercise": exercise,
        "sets": item.sets,
        "reps": item.reps,
        **({"seconds": item.seconds} if item.seconds else {}),
        **({"side": item.side} if item.side != "together" else {}),
        **({"load_kg": item.load_kg} if item.load_kg is not None else {}),
        "rest_seconds": item.rest_seconds,
        "targets": item.targets,
        "measurement_units": _publication_units(item),
        "notes": item.notes or "",
        "requirements": (item.published_equipment or exercise)["requirements"],
        "activity_type": exercise["activity_type"],
        "equipment": exercise["equipment"],
    }


def snapshot_workout(workout: Workout, releases: dict) -> dict:
    return {
        "name": workout.name,
        "cover": workout.cover or 0,
        "role": workout.role,
        **(
            {
                "publication_key": workout.publication_key
                or hashlib.sha256(workout.id.encode()).hexdigest(),
                "recommendation": workout.recommendation,
            }
            if workout.role == "supplementary"
            else {}
        ),
        "day_number": workout.day_number,
        "notes": workout.notes or "",
        "exercises": [
            _snapshot_position(list(options), releases)
            for _, options in groupby(workout.exercises, key=lambda row: row.position)
        ],
    }


def build_workouts(
    program_id: str | None,
    workouts: list[PublishedWorkout],
    resolved: dict[tuple[str, str | None], dict],
    previous: dict[str, Workout] | None = None,
) -> list[Workout]:

    def schedule(workout):
        if workout.role != "supplementary":
            return None
        rule = workout.recommended_rule
        old = (previous or {}).get(workout.publication_key)
        if (
            old
            and old.reminder
            and (old.reminder.get("custom") or rule == old.reminder["rule"])
        ):
            return {**old.reminder, "prior": [*old.reminder.get("prior", []), old.id]}
        return fresh(rule)

    return [
        Workout(
            program_id=program_id,
            name=workout.name,
            cover=workout.cover,
            role=workout.role if program_id else None,
            publication_key=workout.publication_key,
            catalog_origin=workout.catalog_origin,
            recommendation=workout.recommendation,
            reminder=schedule(workout) if program_id else None,
            day_number=day if program_id else None,
            notes=workout.notes,
            exercises=[
                WorkoutExercise(
                    exercise_id=resolved[option.reference]["id"],
                    published_equipment={
                        "exercise": resolved[option.reference],
                        "requirements": sorted(option.requirements)
                        if option.requirements is not None
                        else None,
                    },
                    position=position,
                    option_index=index,
                    sets=option.sets,
                    reps=option.reps,
                    seconds=option.seconds,
                    load_kg=option.load_kg,
                    side=option.side,
                    rest_seconds=option.rest_seconds,
                    notes=option.notes,
                    targets=option.targets,
                    measurement_units=option.measurement_units,
                )
                for (position, index), option in workout.options().items()
            ],
        )
        for day, workout in enumerate(workouts, 1)
    ]
