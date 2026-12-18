"""Equipment items are separate from browsing categories."""

from app.equipment_requirements_v1 import REQUIREMENTS

MACHINES = {
    "calf_raise": "Calf raise machine",
    "elliptical": "Elliptical",
    "hack_squat": "Hack squat",
    "leg_curl": "Leg curl machine",
    "leg_extension": "Leg extension machine",
    "leg_press": "Leg press",
    "machine_chest_press": "Machine chest press",
    "rowing_machine": "Rowing machine",
    "seated_calf_raise": "Seated calf raise machine",
    "seated_leg_curl": "Seated leg curl machine",
    "stair_climber": "Stair climber",
    "stationary_bike": "Stationary bike",
    "treadmill": "Treadmill",
}

ITEMS = {
    "barbell": "Barbell",
    "plates": "Plates",
    "rack": "Rack",
    "dumbbell": "Dumbbells",
    "bench": "Adjustable bench",
    "pull_up_bar": "Pull-up bar",
    "parallel_bars": "Parallel bars",
    "trap_bar": "Trap bar",
    "step": "Step",
    "cable": "Cable station",
    "rope_attachment": "Rope attachment",
    "pushdown_attachment": "Pushdown bar or rope",
    "lat_pulldown": "Lat pulldown station",
    "dual_cable": "Dual cable station",
    "cable_row": "Seated cable row station",
    **MACHINES,
    "ez_bar": "EZ bar",
    "kettlebell": "Kettlebell",
    "resistance_band": "Resistance band",
    "bicycle": "Bicycle",
    "pool": "Pool",
    "jump_rope": "Jump rope",
}


def describe_requirements(items: list[str] | None) -> str:
    if items is None:
        return "Requirements unknown"
    return ", ".join(ITEMS[item] for item in items) or "No extra equipment"


def valid_requirements(values: object, category: str | None, name: str) -> bool:
    if not isinstance(values, list) or not all(
        isinstance(v, str) and v in ITEMS for v in values
    ):
        return False
    if not set(REQUIREMENTS.get(name, [])).issubset(values):
        return False
    if len(set(values)) != len(values):
        return False
    if category == "barbell":
        return "plates" in values and bool(
            {"barbell", "trap_bar", "ez_bar"}.intersection(values)
        )
    if category == "machine":
        return not MACHINES.keys().isdisjoint(values)
    if category == "cable":
        return bool(
            {"cable", "dual_cable", "cable_row", "lat_pulldown"}.intersection(values)
        )
    if category in {"dumbbell", "kettlebell", "resistance_band"}:
        return category in values
    return category in (None, "bodyweight") or (category == "other" and bool(values))


def parse_requirements(
    values: list[str], category: str | None, name: str
) -> list[str] | None:
    if not values or values == ["unknown"]:
        return None
    if values == ["none"]:
        values = []
    if not valid_requirements(values, category, name):
        raise ValueError(
            "Check required equipment. Include the equipment category and all accessories, or leave blank if unknown."
        )
    return values
