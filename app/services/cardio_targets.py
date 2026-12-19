"""Planning rules for Cardio Exercise targets.

Cardio target measurements and units come from the shared activity rules in
``activity_types.py``. Strength prescriptions keep sets, reps and rest; cardio
prescriptions keep a mapping of measurement name to positive target value.
"""

from collections.abc import Iterable
from dataclasses import dataclass
from math import isfinite

from app.db.models.exercise import Exercise, ExerciseType
from app.services.activity_types import (
    MEASUREMENT_ORDER,
    Measurement,
    exercise_supported_measurements,
    measurement_label,
    measurement_unit,
)

CardioValue = int | float

TARGET_MEASUREMENTS = (
    Measurement.DURATION,
    Measurement.DISTANCE,
    Measurement.INCLINE,
    Measurement.RESISTANCE,
    Measurement.POWER,
    Measurement.FLOORS,
    Measurement.JUMPS,
    Measurement.HEART_RATE,
    Measurement.CALORIES,
)

TARGET_FIELDS = tuple(measurement.value for measurement in TARGET_MEASUREMENTS)


@dataclass(frozen=True)
class PrescriptionValues:
    sets: int | None
    reps: int | None
    rest_seconds: int | None
    targets: dict[str, CardioValue] | None
    seconds: int | None = None
    side: str = "together"
    load_kg: float | None = None


def is_cardio_prescription(workout_exercise) -> bool:
    """A Cardio Exercise planned with targets uses cardio prescription rules.

    Legacy workout rows kept sets and reps without targets; they remain
    readable and startable as recorded strength-style prescriptions.
    """
    if workout_exercise.reviewed_exercise:
        return (
            workout_exercise.reviewed_exercise["exercise_type"] == "cardio"
            and workout_exercise.targets is not None
        )
    return (
        workout_exercise.exercise.exercise_type is ExerciseType.CARDIO
        and workout_exercise.targets is not None
    )


def target_units(exercise: Exercise, measurements: Iterable[str]) -> dict[str, str]:
    return {
        key: measurement_unit(Measurement(key), exercise.activity_type)
        for key in measurements
    }


def target_measurements(exercise: Exercise) -> tuple[Measurement, ...]:
    if exercise.exercise_type is not ExerciseType.CARDIO:
        return ()
    if exercise.activity_type is None:
        return (Measurement.DURATION,)
    supported = set(
        exercise_supported_measurements(
            exercise.activity_type, exercise.supported_measurements
        )
    )
    allowed = supported & set(TARGET_MEASUREMENTS)
    return tuple(
        measurement for measurement in MEASUREMENT_ORDER if measurement in allowed
    )


def parse_duration_input(raw: str) -> int:
    text = raw.strip()
    if ":" in text:
        parts = text.split(":")
        if len(parts) not in (2, 3) or any(not part.isdigit() for part in parts):
            raise ValueError("Enter duration as hh:mm:ss.")
        numbers = [int(part) for part in parts]
        if len(numbers) == 2:
            hours = 0
            minutes, seconds = numbers
        else:
            hours, minutes, seconds = numbers
        if minutes >= 60 or seconds >= 60:
            raise ValueError("Enter duration as hh:mm:ss.")
        return hours * 3600 + minutes * 60 + seconds
    if text.isdigit():
        return int(text)
    raise ValueError("Enter duration as hh:mm:ss.")


def parse_target_value(measurement: Measurement, raw: str) -> CardioValue:
    if measurement is Measurement.DURATION:
        return parse_duration_input(raw)
    try:
        value = float(raw.strip())
    except ValueError as exc:
        raise ValueError(f"{measurement_label(measurement)} must be a number.") from exc
    if not isfinite(value):
        raise ValueError(f"{measurement_label(measurement)} must be a finite number.")
    if measurement in (Measurement.FLOORS, Measurement.JUMPS):
        if not value.is_integer():
            raise ValueError(
                f"{measurement_label(measurement)} must be a whole number."
            )
        return int(value)
    return value


def build_targets(
    exercise: Exercise, raw_targets: dict[str, str]
) -> dict[str, CardioValue]:
    allowed = target_measurements(exercise)
    submitted = {
        TARGET_FIELDS_BY_NAME[name]: raw
        for name, raw in raw_targets.items()
        if raw.strip()
    }
    for measurement in TARGET_FIELDS_BY_NAME.values():
        raw = submitted.get(measurement)
        if raw is not None and measurement not in allowed:
            raise ValueError(
                f"{measurement_label(measurement)} is not supported by this Activity."
            )

    targets: dict[str, CardioValue] = {}
    for measurement in MEASUREMENT_ORDER:
        if measurement not in allowed:
            continue
        raw = submitted.get(measurement)
        if raw is None:
            continue
        value = parse_target_value(measurement, raw)
        if measurement in (Measurement.DURATION, Measurement.DISTANCE) and value <= 0:
            raise ValueError(
                f"{measurement_label(measurement)} must be greater than zero."
            )
        if value < 0:
            raise ValueError(f"{measurement_label(measurement)} cannot be negative.")
        targets[measurement.value] = value

    has_duration = Measurement.DURATION.value in targets
    has_distance = Measurement.DISTANCE.value in targets
    if not has_duration and not has_distance:
        raise ValueError("Enter a duration, a distance, or both.")
    return targets


TARGET_FIELDS_BY_NAME = {
    measurement.value: measurement for measurement in TARGET_MEASUREMENTS
}


def build_prescription(exercise: Exercise, values) -> PrescriptionValues:
    if exercise.exercise_type is ExerciseType.CARDIO:
        targets = build_targets(exercise, values.targets)
        return PrescriptionValues(
            sets=None, reps=None, rest_seconds=None, targets=targets
        )

    if any(raw.strip() for raw in values.targets.values()):
        raise ValueError("Cardio targets are not supported for this Strength Exercise.")
    sets = 3 if values.sets is None else values.sets
    reps = 10 if values.reps is None else values.reps
    if sets <= 0:
        raise ValueError("Sets must be greater than zero.")
    if values.side not in ("together", "left", "right", "separate"):
        raise ValueError("Choose a side.")
    if values.load_kg is not None and not 0 <= values.load_kg < float("inf"):
        raise ValueError("Enter a nonnegative load.")
    if exercise.strength_unit == "seconds":
        if values.reps is not None or not values.seconds or values.seconds < 1:
            raise ValueError("Enter positive seconds instead of reps.")
        reps = None
    elif values.seconds is not None:
        raise ValueError("This Exercise requires reps.")
    elif reps <= 0:
        raise ValueError("Reps must be greater than zero.")
    if values.rest_seconds is not None and values.rest_seconds < 0:
        raise ValueError("Rest time cannot be negative.")
    return PrescriptionValues(
        sets=sets,
        reps=reps,
        seconds=values.seconds,
        side=values.side,
        load_kg=values.load_kg,
        rest_seconds=values.rest_seconds,
        targets=None,
    )


def format_duration(seconds: int | float) -> str:
    total = int(seconds)
    hours, remainder = divmod(total, 3600)
    minutes, secs = divmod(remainder, 60)
    if hours:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes}:{secs:02d}"


def format_measurement_value(
    measurement: Measurement,
    value: CardioValue,
    unit: str,
) -> str:
    if measurement is Measurement.DURATION:
        return format_duration(value)
    if unit == "%":
        return f"{value:g}%"
    if unit == "level":
        return f"Level {value:g}"
    return f"{value:g} {unit}" if unit else f"{value:g}"


def target_rows(
    targets: dict[str, CardioValue] | None,
    activity_type,
    units: dict[str, str] | None = None,
) -> list[dict[str, str]]:
    rows = []
    values = targets or {}
    for measurement in TARGET_MEASUREMENTS:
        if measurement.value not in values:
            continue
        rows.append(
            {
                "measurement": measurement.value,
                "label": measurement_label(measurement),
                "display": format_measurement_value(
                    measurement,
                    values[measurement.value],
                    units.get(measurement.value, "")
                    if units is not None
                    else measurement_unit(measurement, activity_type),
                ),
            }
        )
    return rows


def distance_unit(exercise: Exercise) -> str:
    return measurement_unit(Measurement.DISTANCE, exercise.activity_type)
