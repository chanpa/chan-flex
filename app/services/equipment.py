"""Equipment items are separate from browsing categories."""

from dataclasses import dataclass

from app.db.models.exercise import Exercise
from app.exercise_catalog import DEFAULT_EXERCISES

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


# Recognizing a movement can rule out incomplete lists, never prove provenance.
_REQUIRED_ITEMS = {
    _validation_name(row["name"]): frozenset(row["requirements"])
    for row in DEFAULT_EXERCISES
}


def valid_requirements(values: object, context: EquipmentContext) -> bool:
    if not isinstance(values, list) or not all(
        isinstance(v, str) and v in ITEMS for v in values
    ):
        return False
    category = context.category
    required = ACTIVITY_ITEMS.get(context.activity_type)
    if required and required not in values:
        return False
    minimum = _REQUIRED_ITEMS.get(_validation_name(context.name))
    if minimum and not minimum.issubset(values):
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
    values: list[str], context: EquipmentContext
) -> list[str] | None:
    if not values:
        return None
    if values == [NONE]:
        values = []
    if not valid_requirements(values, context):
        raise ValueError(
            "Check required equipment. Select all items the exercise needs, including accessories, or leave blank if unknown."
        )
    return values
