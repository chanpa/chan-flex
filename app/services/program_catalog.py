from dataclasses import dataclass

from starlette.datastructures import QueryParams

from app.db.models import OfficialProgram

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
}

# Equipment in the original published Exercise definitions. Older snapshots
# carry Exercise names only, so resolve those against these frozen values.
OFFICIAL_EQUIPMENT = {
    "Barbell Bench Press": "barbell",
    "Barbell Row": "barbell",
    "Barbell Squat": "barbell",
    "Bulgarian Split Squat": "dumbbell",
    "Calf Raise": "machine",
    "Dumbbell Bench Press": "dumbbell",
    "Dumbbell Curl": "dumbbell",
    "Dumbbell Shoulder Press": "dumbbell",
    "Face Pull": "cable",
    "Hack Squat": "machine",
    "Hammer Curl": "dumbbell",
    "Incline Dumbbell Press": "dumbbell",
    "Lat Pulldown": "cable",
    "Lateral Raise": "dumbbell",
    "Leg Curl": "machine",
    "Leg Press": "machine",
    "Overhead Press": "barbell",
    "Romanian Deadlift": "barbell",
    "Seated Cable Row": "cable",
    "Single Arm Dumbbell Row": "dumbbell",
    "Tricep Pushdown": "cable",
}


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
    equipment: frozenset[str]
    duration_weeks: int | None

    @classmethod
    def from_official(cls, program: OfficialProgram) -> "CatalogListing":
        goals, experience, frequency = OFFICIAL_TRAINING.get(
            program.id, ((), None, None)
        )
        equipment = (
            occurrence.get("equipment", OFFICIAL_EQUIPMENT.get(occurrence["name"]))
            for workout in program.workouts
            for occurrence in workout["exercises"]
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
            equipment=frozenset(item for item in equipment if item),
            duration_weeks=program.duration_weeks,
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
            and (not self.equipment or listing.equipment <= self.equipment)
            and (not self.duration or self.duration == listing.duration)
        )
