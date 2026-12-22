"""Review future prescriptions without replacing an option or its history."""

import hashlib
import hmac
import json
from collections import Counter
from dataclasses import dataclass, field

from app.db.models import WorkoutExercise
from app.db.models.exercise import ExerciseType
from app.schemas.workout import WorkoutExerciseCreate
from app.services.activity_types import measurement_label
from app.services.cardio_targets import (
    TARGET_FIELDS,
    PrescriptionValues,
    build_prescription,
    format_duration,
    target_measurements,
    target_units,
)
from app.services.exercise_revisions import prescribed_exercise
from app.services.measurements import (
    compact_number,
    format_cardio,
    format_strength_target,
)
from app.services.plan_writes import PlanUnavailable
from app.services.workout_copies import revision
from app.services.workout_editing import edit_prescription


@dataclass
class Target:
    option: WorkoutExercise
    labels: dict[str, str]
    values: dict[str, str]
    current: str
    units: dict[str, str] = field(default_factory=dict)
    original: dict[str, str] = field(init=False)
    proposal: PrescriptionValues | None = None
    proposed: str = ""
    error: str = ""

    def __post_init__(self):
        self.original = self.values

    def review(self, form):
        if not self.labels:
            return
        self.values = {
            key: form.get(f"{self.option.id}.{key}", "") for key in self.labels
        }
        row = self.option
        for key in ("seconds", "reps"):
            if key in self.labels and not (
                self.values[key].isdecimal() and 0 < int(self.values[key]) <= 2147483647
            ):
                raise ValueError(f"Enter positive whole {key}.")
        fields = WorkoutExerciseCreate.from_form(
            dict(
                self.values,
                exercise_id=row.exercise_id,
                sets=row.sets,
                side=row.side,
                rest_seconds=row.rest_seconds,
            )
        )
        proposal = build_prescription(prescribed_exercise(row), fields)
        if (row.seconds, row.reps, row.load_kg, row.targets) != (
            proposal.seconds,
            proposal.reps,
            proposal.load_kg,
            proposal.targets,
        ):
            self.proposal = proposal
            self.proposed = describe(row, proposal)


def describe(row, plan=None):
    if plan is None:
        plan = row
    if plan.targets:
        exercise = prescribed_exercise(row)
        units = row.measurement_units
        if units is None:
            units = target_units(exercise, plan.targets.keys() & set(TARGET_FIELDS))
        else:
            added = plan.targets.keys() - row.targets.keys()
            units = target_units(exercise, added) | units
        return format_cardio(plan.targets, units, target=True)
    return format_strength_target(
        plan.sets, plan.reps, plan.seconds, plan.load_kg, plan.side
    )


def target(row):
    exercise = prescribed_exercise(row)
    if exercise.exercise_type == ExerciseType.CARDIO:
        if not row.targets:
            return Target(row, {}, {}, "Legacy prescription · edit in Workout")
        labels = {}
        values = {}
        units = {}
        for measurement in target_measurements(exercise):
            key = measurement.value
            unit = target_units(exercise, [key])[key]
            if row.measurement_units is not None and key in row.targets:
                unit = row.measurement_units.get(key, "")
            units[key] = unit
            labels[key] = measurement_label(measurement) + (
                f" · {unit}" if unit else ""
            )
            values[key] = compact_number(row.targets[key]) if key in row.targets else ""
        if row.targets.keys() - labels.keys():
            return Target(row, {}, {}, describe(row))
        if "duration" in row.targets:
            values["duration"] = format_duration(row.targets["duration"])
        return Target(row, labels, values, describe(row), units=units)
    unit = "seconds" if row.seconds else "reps"
    labels = {"load_kg": "Weight · kg", unit: unit.title()}
    values = {
        "load_kg": compact_number(row.load_kg) if row.load_kg is not None else "",
        unit: str(row.seconds or row.reps),
    }
    return Target(row, labels, values, describe(row))


class TargetReview:
    def __init__(self, workout):
        self.revision = revision(workout)
        self.entries = [target(row) for row in workout.exercises]
        self.choice_counts = Counter(row.position for row in workout.exercises)
        self.name_counts = Counter(row.prescribed_name for row in workout.exercises)
        self.error = ""
        self.confirmation = ""

    def review(self, form, secret):
        if form.get("revision") != self.revision:
            raise PlanUnavailable("The Workout changed. Review it again.")
        expected = {
            f"{entry.option.id}.{key}" for entry in self.entries for key in entry.labels
        }
        submitted = set(form) - {"revision", "confirmation", "back"}
        if submitted != expected or any(
            not isinstance(value, str) for value in form.values()
        ):
            self.error = "Review all fields and try again."
            return False
        for entry in self.entries:
            try:
                entry.review(form)
            except ValueError as exc:
                entry.error = str(exc)
                self.error = "Check your targets before continuing."
        if self.error or "back" in form:
            return False
        if not any(entry.proposal for entry in self.entries):
            self.error = "Change a target to review it."
            return False
        payload = json.dumps(
            [self.revision, [entry.values for entry in self.entries]], sort_keys=True
        )
        self.confirmation = hmac.new(
            secret.encode(), payload.encode(), hashlib.sha256
        ).hexdigest()
        if "confirmation" not in form:
            return False
        if form["confirmation"] != self.confirmation:
            raise PlanUnavailable("The proposed targets changed. Review them again.")
        for entry in self.entries:
            if entry.proposal:
                edit_prescription(entry.option, entry.proposal)
        return True
