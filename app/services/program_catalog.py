from dataclasses import dataclass

from starlette.datastructures import QueryParams

from app.db.models import OfficialProgram
from app.db.models.official_program import published_positions
from app.published_equipment_v1 import PUBLISHED_EQUIPMENT

GOALS = {
    "strength": "Strength",
    "muscle-growth": "Muscle growth",
    "endurance": "Endurance",
    "general-fitness": "General fitness",
    "weight-loss": "Weight loss",
    "mobility": "Mobility",
}
EXPERIENCE = {
    "beginner": "Beginner",
    "intermediate": "Intermediate",
    "advanced": "Advanced",
    "all-levels": "All levels",
}

OFFICIAL_TRAINING = {
    "mentzer-inspired": (("muscle-growth",), "advanced", (2, 2)),
    "full-body-ab": (("strength", "general-fitness"), "beginner", (2, 3)),
    "upper-lower": (("strength", "muscle-growth"), "intermediate", (4, 4)),
    "push-pull-legs": (("muscle-growth",), "intermediate", (3, 3)),
    "everyday-strength": (("strength", "general-fitness"), "beginner", (2, 2)),
    "walk-and-build": (("endurance", "general-fitness"), "beginner", (2, 2)),
    "core-and-balance": (("general-fitness", "mobility"), "beginner", (2, 2)),
    "beginner-5x5": (("strength",), "beginner", (3, 3)),
    "classic-body-part-split": (("muscle-growth",), "beginner", (5, 5)),
    "power-hypertrophy-upper-lower": (
        ("strength", "muscle-growth"),
        "intermediate",
        (4, 4),
    ),
}


def available_choices(workouts: list[dict]) -> tuple[frozenset[str | None], ...]:
    return tuple(
        frozenset(
            row.get("equipment", PUBLISHED_EQUIPMENT.get(row["name"]))
            for row in choices
            if "equipment" in row or row["name"] in PUBLISHED_EQUIPMENT
        )
        for workout in workouts
        for choices in published_positions(workout)
    )


@dataclass(frozen=True)
class CatalogListing:
    id: str
    name: str
    description: str
    source: str
    author: str | None
    goals: tuple[str, ...]
    experience: str | None
    weekly_frequency: tuple[int, int] | None
    duration_weeks: int | None
    position_equipment: tuple[frozenset[str | None], ...]

    @classmethod
    def from_official(cls, program: OfficialProgram) -> "CatalogListing":
        goals, experience, frequency = OFFICIAL_TRAINING.get(
            program.id, ((), None, None)
        )
        return cls(
            id=program.id,
            name=program.name,
            description=program.description,
            source="official",
            author="Chan Flex",
            goals=goals,
            experience=experience,
            weekly_frequency=frequency,
            duration_weeks=program.duration_weeks,
            position_equipment=available_choices(program.workouts),
        )

    @property
    def equipment(self) -> frozenset[str]:
        return frozenset(
            item for choices in self.position_equipment for item in choices if item
        )

    @property
    def duration(self) -> str:
        return "open-ended" if self.duration_weeks is None else str(self.duration_weeks)

    @property
    def frequency_label(self) -> str:
        if self.weekly_frequency is None:
            return ""
        low, high = self.weekly_frequency
        count = str(low) if low == high else f"{low}–{high}"
        return f"{count} sessions per week"


@dataclass(frozen=True)
class CatalogFilters:
    search: str
    source: str
    goals: frozenset[str]
    experience: str
    frequency: str
    equipment: frozenset[str]
    duration: str

    @classmethod
    def from_query(cls, query: QueryParams) -> "CatalogFilters":
        return cls(
            search=query.get("search", "").strip(),
            source=query.get("source", ""),
            goals=frozenset(filter(None, query.getlist("goal"))),
            experience=query.get("experience", ""),
            frequency=query.get("frequency", ""),
            equipment=frozenset(filter(None, query.getlist("equipment"))),
            duration=query.get("duration", ""),
        )

    @property
    def active(self) -> bool:
        return any(
            (
                self.search,
                self.source,
                self.goals,
                self.experience,
                self.frequency,
                self.equipment,
                self.duration,
            )
        )

    def matches(self, listing: CatalogListing) -> bool:
        fields = (listing.name, listing.description, listing.author or "")
        frequency = listing.weekly_frequency
        return (
            any(self.search.casefold() in field.casefold() for field in fields)
            and (not self.source or self.source == listing.source)
            and (not self.goals or not self.goals.isdisjoint(listing.goals))
            and (not self.experience or self.experience == listing.experience)
            and (
                not self.frequency
                or frequency is not None
                and self.frequency in map(str, range(frequency[0], frequency[1] + 1))
            )
            and (
                not self.equipment
                or all(
                    None in choices or not self.equipment.isdisjoint(choices)
                    for choices in listing.position_equipment
                )
            )
            and (not self.duration or self.duration == listing.duration)
        )
