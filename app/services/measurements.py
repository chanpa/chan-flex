from app.services.activity_types import (
    MEASUREMENT_ORDER,
    Measurement,
    measurement_label,
)
from app.services.cardio_targets import format_duration


def compact_number(value: int | float) -> str:
    """Hide a redundant decimal on whole loads without rounding a user entry."""
    return str(value).removesuffix(".0")


def format_strength_target(
    sets: int,
    reps: int | None,
    seconds: int | None,
    load_kg: float | None,
    side: str | None,
) -> str:
    effort = f"{seconds}s" if seconds else f"{reps} reps"
    parts = [f"{sets} × {effort}"]
    if load_kg is not None:
        parts.append(f"{compact_number(load_kg)} kg")
    if side and side != "together":
        parts.append("Each side" if side == "separate" else f"{side.title()} only")
    return " · ".join(parts)


def format_cardio(
    values: dict[str, int | float], units: dict[str, str], *, target: bool = False
) -> str:
    """Keep unknown units explicit when showing a captured prescription or result."""
    parts = []
    for measurement in MEASUREMENT_ORDER:
        key = measurement.value
        if key not in values:
            continue
        value = values[key]
        unit = units.get(key)
        if measurement == Measurement.DURATION:
            parts.append(
                f"{int(value // 60)} min"
                if target and value % 60 == 0
                else format_duration(value)
            )
        elif not unit:
            parts.append(
                f"{measurement_label(measurement)} {compact_number(value)} (unit unknown)"
            )
        elif unit == "%":
            parts.append(f"{compact_number(value)}%")
        else:
            parts.append(f"{compact_number(value)} {unit}")
    return " · ".join(parts)


def format_measure(value: int | float, digits: int = 2) -> str:
    """Group totals and trim trailing zeros, keeping small nonzero values visible."""
    if 0 < abs(value) < 10**-digits:
        return f"{value:.2g}"
    return f"{value:,.{digits}f}".rstrip("0").rstrip(".")


def format_metric(value: int | float, metric: str) -> str:
    """Keep fractional loads on every surface, including changes and totals.

    The extra decimal places cover microplates and custom increments while
    suppressing binary noise from adding sets. Estimates remain compact.
    """
    digits = 9 if metric in {"weight", "heaviest", "at_target", "volume"} else 2
    return format_measure(value, digits)


def format_elapsed(seconds: int | float) -> str:
    """Summarize elapsed time without showing zero minutes for brief workouts."""
    if seconds < 60:
        return f"{max(0, int(seconds))}s"
    hours, minutes = divmod(int(seconds / 60 + 0.5), 60)
    if hours:
        return f"{hours}h {minutes}m" if minutes else f"{hours}h"
    return f"{minutes} min"
