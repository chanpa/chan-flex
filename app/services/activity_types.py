"""Shared cardio activity rules.

Activity type governs supported measurements, distance units and the preferred
comparison rate. No rule in this module depends on an Exercise's name.
"""

import enum
from collections.abc import Iterable
from dataclasses import dataclass

from app.db.models.exercise import ActivityType


class Measurement(enum.Enum):
    DURATION = "duration"
    DISTANCE = "distance"
    INCLINE = "incline"
    RESISTANCE = "resistance"
    POWER = "power"
    FLOORS = "floors"
    JUMPS = "jumps"
    HEART_RATE = "heart_rate"
    CALORIES = "calories"


class DistanceUnit(enum.Enum):
    KILOMETRES = "km"
    METRES = "m"


class RateUnit(enum.Enum):
    PACE_PER_KM = "min/km"
    PACE_PER_500M = "min/500m"
    PACE_PER_100M = "min/100m"
    SPEED_KMH = "km/h"


PACE_INTERVAL_METRES = {
    RateUnit.PACE_PER_KM: 1000,
    RateUnit.PACE_PER_500M: 500,
    RateUnit.PACE_PER_100M: 100,
}


MEASUREMENT_ORDER = (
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

MEASUREMENT_LABELS = {
    Measurement.DURATION: "Duration",
    Measurement.DISTANCE: "Distance",
    Measurement.INCLINE: "Incline",
    Measurement.RESISTANCE: "Resistance level",
    Measurement.POWER: "Average power",
    Measurement.FLOORS: "Floors climbed",
    Measurement.JUMPS: "Jumps",
    Measurement.HEART_RATE: "Average heart rate",
    Measurement.CALORIES: "Calories",
}

MEASUREMENT_UNITS = {
    Measurement.DURATION: "hh:mm:ss",
    Measurement.HEART_RATE: "bpm",
    Measurement.CALORIES: "kcal",
    Measurement.INCLINE: "%",
    Measurement.RESISTANCE: "level",
    Measurement.POWER: "W",
    Measurement.FLOORS: "floors",
    Measurement.JUMPS: "jumps",
}

BASE_CARDIO_MEASUREMENTS = (
    Measurement.DURATION,
    Measurement.HEART_RATE,
    Measurement.CALORIES,
)


@dataclass(frozen=True)
class ActivityRules:
    activity_type: ActivityType
    label: str
    distance_unit: DistanceUnit | None
    additional_measurements: tuple[Measurement, ...]
    preferred_rate: RateUnit | None
    default_comparison: str


ACTIVITY_RULES: dict[ActivityType, ActivityRules] = {
    ActivityType.WALKING: ActivityRules(
        ActivityType.WALKING,
        "Walking",
        DistanceUnit.KILOMETRES,
        (),
        RateUnit.PACE_PER_KM,
        "Pace",
    ),
    ActivityType.RUNNING: ActivityRules(
        ActivityType.RUNNING,
        "Running",
        DistanceUnit.KILOMETRES,
        (),
        RateUnit.PACE_PER_KM,
        "Pace",
    ),
    ActivityType.TREADMILL: ActivityRules(
        ActivityType.TREADMILL,
        "Treadmill",
        DistanceUnit.KILOMETRES,
        (Measurement.INCLINE,),
        RateUnit.PACE_PER_KM,
        "Pace",
    ),
    ActivityType.CYCLING: ActivityRules(
        ActivityType.CYCLING,
        "Cycling",
        DistanceUnit.KILOMETRES,
        (),
        RateUnit.SPEED_KMH,
        "Speed",
    ),
    ActivityType.STATIONARY_CYCLING: ActivityRules(
        ActivityType.STATIONARY_CYCLING,
        "Stationary cycling",
        DistanceUnit.KILOMETRES,
        (Measurement.RESISTANCE, Measurement.POWER),
        RateUnit.SPEED_KMH,
        "Speed",
    ),
    ActivityType.ROWING: ActivityRules(
        ActivityType.ROWING,
        "Rowing",
        DistanceUnit.METRES,
        (Measurement.POWER,),
        RateUnit.PACE_PER_500M,
        "Pace",
    ),
    ActivityType.SWIMMING: ActivityRules(
        ActivityType.SWIMMING,
        "Swimming",
        DistanceUnit.METRES,
        (),
        RateUnit.PACE_PER_100M,
        "Pace",
    ),
    ActivityType.ELLIPTICAL: ActivityRules(
        ActivityType.ELLIPTICAL,
        "Elliptical",
        DistanceUnit.KILOMETRES,
        (Measurement.RESISTANCE,),
        None,
        "Duration",
    ),
    ActivityType.STAIR_CLIMBING: ActivityRules(
        ActivityType.STAIR_CLIMBING,
        "Stair climbing",
        None,
        (Measurement.FLOORS,),
        None,
        "Duration",
    ),
    ActivityType.JUMP_ROPE: ActivityRules(
        ActivityType.JUMP_ROPE,
        "Jump rope",
        None,
        (Measurement.JUMPS,),
        None,
        "Duration",
    ),
    ActivityType.OTHER: ActivityRules(
        ActivityType.OTHER,
        "Other",
        DistanceUnit.KILOMETRES,
        (),
        None,
        "Duration",
    ),
}


def rules_for(activity_type: ActivityType) -> ActivityRules:
    return ACTIVITY_RULES[activity_type]


def pace_interval(activity_type: ActivityType | None) -> tuple[RateUnit, int]:
    preferred = rules_for(activity_type).preferred_rate if activity_type else None
    unit = preferred if preferred in PACE_INTERVAL_METRES else RateUnit.PACE_PER_KM
    return unit, PACE_INTERVAL_METRES[unit]


def activity_type_label(activity_type: ActivityType) -> str:
    return rules_for(activity_type).label


def normalize_measurements(
    values: Iterable[Measurement | str] | None,
) -> tuple[Measurement, ...]:
    if values is None:
        return ()
    normalized: set[Measurement] = set()
    for value in values:
        if isinstance(value, Measurement):
            normalized.add(value)
            continue
        try:
            normalized.add(Measurement(value))
        except ValueError as exc:
            raise ValueError(f"Unknown measurement: {value}") from exc
    return tuple(
        measurement for measurement in MEASUREMENT_ORDER if measurement in normalized
    )


def supported_measurements(
    activity_type: ActivityType,
    selected: Iterable[Measurement | str] | None = None,
) -> tuple[Measurement, ...]:
    if activity_type is ActivityType.OTHER:
        chosen = set(normalize_measurements(selected))
        chosen.add(Measurement.DURATION)
        return tuple(m for m in MEASUREMENT_ORDER if m in chosen)

    rules = rules_for(activity_type)
    derived: list[Measurement] = [Measurement.DURATION]
    if rules.distance_unit is not None:
        derived.append(Measurement.DISTANCE)
    derived.extend(rules.additional_measurements)
    derived.extend((Measurement.HEART_RATE, Measurement.CALORIES))
    result = set(derived)
    if selected is not None:
        chosen = normalize_measurements(selected)
        unsupported = set(chosen) - result
        if unsupported:
            raise ValueError("Measurement is not supported by this activity type")
    return tuple(m for m in MEASUREMENT_ORDER if m in result)


def exercise_supported_measurements(
    activity_type: ActivityType | None,
    stored: Iterable[str] | None = None,
) -> tuple[Measurement, ...]:
    if activity_type is None:
        return ()
    return supported_measurements(activity_type, stored)


def store_supported_measurements(
    activity_type: ActivityType,
    selected: Iterable[Measurement | str] | None = None,
) -> list[str] | None:
    if activity_type is not ActivityType.OTHER:
        return None
    return [m.value for m in supported_measurements(activity_type, selected)]


def measurement_label(measurement: Measurement) -> str:
    return MEASUREMENT_LABELS[measurement]


def measurement_unit(
    measurement: Measurement,
    activity_type: ActivityType | None = None,
) -> str:
    if measurement is Measurement.DISTANCE:
        if activity_type is None:
            return ""
        rules = rules_for(activity_type)
        return rules.distance_unit.value if rules.distance_unit else ""
    return MEASUREMENT_UNITS[measurement]


def measurement_display(
    measurement: Measurement,
    activity_type: ActivityType | None = None,
) -> str:
    unit = measurement_unit(measurement, activity_type)
    label = measurement_label(measurement)
    return f"{label} ({unit})" if unit and unit != "level" else label


def supported_measurement_displays(
    activity_type: ActivityType,
    selected: Iterable[Measurement | str] | None = None,
) -> list[str]:
    return [
        measurement_display(measurement, activity_type)
        for measurement in supported_measurements(activity_type, selected)
    ]
