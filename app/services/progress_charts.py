"""Scales and points for Progress charts. Display rounding never changes the data."""

import math
from collections.abc import Iterable

from app.services.cardio_targets import format_duration
from app.services.measurements import format_measure


def _ticks(low: float, high: float, metric: str, *, clock: bool = False) -> list[float]:
    # Aim for four intervals. Count metrics and clocks need whole ticks.
    spread = max(high - low, high * 0.06)
    step = (spread or 4) / 4
    power = 10 ** math.floor(math.log10(step))
    step = next(
        n * power for n in (1, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10) if n * power >= step
    )
    if clock or metric in {
        "sessions",
        "records",
        "sets",
        "reps",
        "hold_sets",
        "hold_time",
        "longest",
        "jumps",
        "floors",
        "rating",
    }:
        step = math.ceil(step)
    bottom = max(0, math.ceil(low / step) - 1)
    top = max(bottom + 3, math.ceil(high / step))
    return [index * step for index in range(bottom, top + 1)]


def _axis_number(value: float) -> str:
    if value >= 10_000:
        return format_measure(value / 1_000, 1) + "k"
    return format_measure(value, 4)


def bar_scale(values: Iterable[float | None], metric: str) -> dict:
    highest = max((value for value in values if value is not None), default=0)
    ticks = _ticks(0, highest, metric)
    return {
        "chart_top": ticks[-1],
        "chart_ticks": [_axis_number(tick) for tick in ticks],
    }


def line_chart(rows: list[dict], key: str, metric: str, *, clock: bool = False) -> dict:
    """Space attempts evenly, including repeats on one date and unmeasured attempts."""
    values = [row[key] for row in rows if row[key] is not None]
    if not values:
        return {"chart_ticks": [], "chart_segments": []}
    ticks = _ticks(min(values), max(values), metric, clock=clock)
    segments = []
    segment = []
    for index, row in enumerate(rows):
        x = round(58 + (index + 0.5) * 646 / len(rows), 2)
        row["chart_x"] = x
        value = row[key]
        if value is None:
            segment = []
            continue
        if not segment:
            segments.append(segment)
        y = round(202 - (value - ticks[0]) / (ticks[-1] - ticks[0]) * 165, 2)
        row["chart_y"] = y
        segment.append({"x": x, "y": y})
    return {
        "chart_ticks": [
            format_duration(round(tick)) if clock else _axis_number(tick)
            for tick in ticks
        ],
        "chart_segments": segments,
    }
