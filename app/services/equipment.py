"""Equipment items are separate from browsing categories."""

from dataclasses import dataclass

from app.db.models.exercise import Exercise
from app.equipment_requirements_v2 import REQUIREMENTS

RESISTANCE_MACHINES = {
    "calf_raise": "Calf raise machine",
    "hack_squat": "Hack squat",
    "leg_curl": "Leg curl machine",
    "leg_extension": "Leg extension machine",
    "leg_press": "Leg press",
    "machine_chest_press": "Machine chest press",
    "seated_calf_raise": "Seated calf raise machine",
    "seated_leg_curl": "Seated leg curl machine",
}

MACHINES = {
    **RESISTANCE_MACHINES,
    "elliptical": "Elliptical",
    "rowing_machine": "Rowing machine",
    "stair_climber": "Stair climber",
    "stationary_bike": "Stationary bike",
    "treadmill": "Treadmill",
}

BARBELL_SETUP = frozenset({"barbell", "plates", "rack", "bench"})
DUMBBELL_SETUP = frozenset({"dumbbell", "bench"})
SETUPS = {
    "barbell": BARBELL_SETUP,
    "dumbbell": DUMBBELL_SETUP,
    "bodyweight": frozenset(),
    "resistance_bands": frozenset({"resistance_band", "band_anchor"}),
    "full_gym": BARBELL_SETUP
    | DUMBBELL_SETUP
    | frozenset(RESISTANCE_MACHINES)
    | {"cable", "lat_pulldown", "dual_cable", "cable_row"},
}
SETUP_LABELS = {key: f"{key.replace('_', ' ').capitalize()} setup" for key in SETUPS}


def fits_setup(setup: str, requirements: frozenset[str] | None) -> bool:
    return (
        setup in SETUPS and requirements is not None and requirements <= SETUPS[setup]
    )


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
    "cable_handle": "Single cable handle",
    "rope_attachment": "Rope attachment",
    "pushdown_attachment": "Pushdown bar or rope",
    "lat_pulldown": "Lat pulldown station",
    "dual_cable": "Dual cable station",
    "cable_row": "Seated cable row station",
    **MACHINES,
    "ez_bar": "EZ bar",
    "kettlebell": "Kettlebell",
    "resistance_band": "Resistance band",
    "band_anchor": "Suitable band anchor",
    "bicycle": "Bicycle",
    "pool": "Pool",
    "jump_rope": "Jump rope",
}


SETUP_INVENTORIES = {
    SETUP_LABELS[key]: ", ".join(
        label for item, label in ITEMS.items() if item in items
    )
    or "No dedicated equipment"
    for key, items in SETUPS.items()
}


NONE = "none"
REQUIREMENT_OPTIONS = {**ITEMS, NONE: "No extra equipment"}

BAR_TYPES = ("barbell", "trap_bar", "ez_bar")
CABLE_STATIONS = ("cable", "dual_cable", "cable_row", "lat_pulldown")
CATEGORY_ITEMS = {
    "barbell": ["plates"],
    "dumbbell": ["dumbbell"],
    "kettlebell": ["kettlebell"],
    "resistance_band": ["resistance_band"],
}
CATEGORY_CHOICES = {"barbell": BAR_TYPES, "cable": CABLE_STATIONS}

ACTIVITY_ITEMS = {
    "treadmill": "treadmill",
    "cycling": "bicycle",
    "stationary_cycling": "stationary_bike",
    "rowing": "rowing_machine",
    "swimming": "pool",
    "elliptical": "elliptical",
    "stair_climbing": "stair_climber",
    "jump_rope": "jump_rope",
}


@dataclass(frozen=True)
class EquipmentContext:
    name: str
    category: str | None
    activity_type: str | None

    @classmethod
    def from_exercise(cls, exercise: Exercise) -> "EquipmentContext":
        return cls(
            exercise.name,
            exercise.equipment.value if exercise.equipment else None,
            exercise.activity_type.value if exercise.activity_type else None,
        )


def describe_requirements(items: list[str] | None) -> str:
    if items is None:
        return "Requirements unknown"
    return ", ".join(ITEMS[item] for item in items) or REQUIREMENT_OPTIONS[NONE]


def _validation_name(name: str) -> str:
    return " ".join(name.split()).casefold()


# Keep legacy name checks stable as new Official Exercises join the catalog.
_REQUIRED_ITEMS = {
    _validation_name(name): frozenset(items) for name, items in REQUIREMENTS.items()
}


def _requirements_error(values: object, context: EquipmentContext) -> str | None:
    if not isinstance(values, list) or not all(
        isinstance(v, str) and v in ITEMS for v in values
    ):
        return "Choose items from the list or select No extra equipment on its own."
    if len(set(values)) != len(values):
        return "Select each item only once."

    category = context.category
    required = set(CATEGORY_ITEMS.get(category, ()))
    required.update(_REQUIRED_ITEMS.get(_validation_name(context.name), ()))
    if activity_item := ACTIVITY_ITEMS.get(context.activity_type):
        required.add(activity_item)
    missing = required.difference(values)
    if missing:
        labels = ", ".join(label for key, label in ITEMS.items() if key in missing)
        return f"Select {labels} under Required equipment."
    if category == "barbell" and not set(BAR_TYPES).intersection(values):
        return "Select a Barbell, Trap bar or EZ bar to use with the plates."
    if category == "machine" and MACHINES.keys().isdisjoint(values):
        return "Select the machine this exercise uses."
    if category == "cable" and not set(CABLE_STATIONS).intersection(values):
        return (
            "Select a cable station, lat pulldown station or seated cable row station."
        )
    if category == "other" and not values:
        return "Select the items needed or leave the list blank if unknown."
    if (
        category not in (None, "bodyweight", "other", "machine", "cable")
        and category not in CATEGORY_ITEMS
    ):
        return "Choose a valid equipment category."
    return None


def valid_requirements(values: object, context: EquipmentContext) -> bool:
    return _requirements_error(values, context) is None


def parse_requirements(
    values: list[str], context: EquipmentContext
) -> list[str] | None:
    if not values:
        return None
    if values == [NONE]:
        values = []
    if error := _requirements_error(values, context):
        raise ValueError(f"Check required equipment. {error}")
    return values
