from collections.abc import Mapping
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from math import isfinite
from typing import TypedDict

from app.db.models import CardioResult, WorkoutSession
from app.db.models.exercise import ActivityType
from app.services.activity_types import (
    MEASUREMENT_ORDER,
    Measurement,
    measurement_label,
    pace_interval,
)
from app.services.cardio_targets import (
    CardioValue,
    format_duration,
    format_measurement_value,
    parse_target_value,
)


class CardioRates(TypedDict):
    pace_seconds: float
    pace_unit: str
    speed_kmh: float


@dataclass(frozen=True)
class CardioOccurrence:
    exercise_id: str
    position: int
    activity_type: ActivityType | None
    supported_measurements: tuple[str, ...]
    units: dict[str, str]
    targets: dict[str, CardioValue]
    notes: str | None


def cardio_occurrences(session: WorkoutSession) -> dict[str, CardioOccurrence]:
    """Only snapshots with cardio targets represent manually recordable efforts."""
    return {
        row["workout_exercise_id"]: CardioOccurrence(
            exercise_id=row["exercise_id"],
            position=row.get("position", index),
            activity_type=ActivityType(row["activity_type"])
            if row.get("activity_type")
            else None,
            supported_measurements=tuple(row.get("supported_measurements") or ()),
            units=row.get("measurement_units") or {},
            targets=row["targets"],
            notes=row.get("notes"),
        )
        for index, row in enumerate(session.prescription or [])
        if row.get("exercise_type") == "cardio" and isinstance(row.get("targets"), dict)
    }


def parse_cardio_actuals(
    form: Mapping, supported: tuple[str, ...]
) -> dict[str, CardioValue]:
    values = {}
    for measurement in MEASUREMENT_ORDER:
        name = measurement.value
        raw = form.get(name, "")
        label = measurement_label(measurement)
        if not isinstance(raw, str):
            raise ValueError(f"{label} must be text.")
        if not raw.strip():
            continue
        if name not in supported:
            raise ValueError(f"{label} is not supported by this Activity.")
        value = parse_target_value(measurement, raw)
        if measurement is Measurement.DISTANCE:
            # Records compare the decimal that round-trips through JSON storage.
            try:
                exact = Decimal(raw) == Decimal(str(value))
            except InvalidOperation:
                exact = False
            if not exact:
                raise ValueError(
                    "Distance cannot be stored exactly. Enter a shorter value."
                )
        if value < 0:
            raise ValueError(f"{label} cannot be negative.")
        values[name] = value
    if not values.get("duration"):
        raise ValueError("Duration must be greater than zero.")
    if values["duration"] > 2_147_483_647:
        raise ValueError("Duration is too large.")
    return values


def cardio_rates(
    duration_seconds: int,
    distance: float | None,
    distance_unit: str | None,
    activity_type: ActivityType | None,
) -> CardioRates | None:
    """Return seconds per pace interval and km/h, using only valid actual pairs."""
    if not distance or distance <= 0 or duration_seconds <= 0:
        return None
    if distance_unit not in {"km", "m"}:
        return None
    distance_km = distance / 1000 if distance_unit == "m" else distance
    if not distance_km:
        return None
    pace_unit, interval_metres = pace_interval(activity_type)
    pace = duration_seconds * (interval_metres / 1000) / distance_km
    speed = distance_km * (3600 / duration_seconds)
    if not isfinite(pace) or not isfinite(speed):
        return None
    return {"pace_seconds": pace, "pace_unit": pace_unit.value, "speed_kmh": speed}


def cardio_measurement_rows(values: dict, units: dict) -> list[dict[str, str]]:
    rows = []
    for measurement in MEASUREMENT_ORDER:
        name = measurement.value
        if name not in values:
            continue
        rows.append(
            {
                "label": measurement_label(measurement),
                "display": format_measurement_value(
                    measurement, values[name], units.get(name, "")
                ),
            }
        )
    return rows


def cardio_result_rows(
    result: CardioResult, occurrence: CardioOccurrence | None
) -> list[dict[str, str]]:
    units = occurrence.units if occurrence else {}
    rows = cardio_measurement_rows(result.actuals, units)
    rates = cardio_rates(
        result.duration_seconds,
        result.measurements.get("distance"),
        units.get("distance"),
        occurrence.activity_type if occurrence else None,
    )
    if rates:
        rows.extend(
            (
                {
                    "label": "Average pace",
                    "display": f"{format_duration(round(rates['pace_seconds']))} {rates['pace_unit']}",
                },
                {"label": "Average speed", "display": f"{rates['speed_kmh']:.1f} km/h"},
            )
        )
    return rows
