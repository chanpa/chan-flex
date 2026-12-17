from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.datastructures import QueryParams

from app.db.models import CommunityProgram, OfficialProgram
from app.db.models.official_program import published_positions
from app.published_equipment_v1 import PUBLISHED_EQUIPMENT
from app.repositories.saved_program_repo import SavedProgramRepository
from app.services.plan_mutations import PlanNotFound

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

    @classmethod
    def from_community(cls, program: CommunityProgram) -> "CatalogListing":
        return cls(
            id=program.id,
            name=program.name,
            description=program.description,
            source="community",
            author=program.display_name,
            goals=tuple(program.goals),
            experience=program.experience,
            weekly_frequency=tuple(program.weekly_frequency),
            duration_weeks=program.duration_weeks,
            position_equipment=available_choices(program.snapshot["workouts"]),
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
class UnavailableBookmark:
    id: str
    name: str
    display_name: str


# A publication can change on another connection after a preview was opened.
_OFFICIAL = select(OfficialProgram).execution_options(populate_existing=True)
_COMMUNITY = select(CommunityProgram).execution_options(populate_existing=True)
_PUBLIC_COMMUNITY = CommunityProgram.withdrawn.is_(False)


class ProgramCatalog:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def public_listing(
        self, listing_id: str, *, for_update: bool = False
    ) -> OfficialProgram | CommunityProgram:
        official = await self.db.scalar(
            _OFFICIAL.where(OfficialProgram.id == listing_id)
        )
        if official is not None:
            return official
        community = await self.public_community(listing_id, for_update=for_update)
        if community is None:
            raise PlanNotFound("Program not found")
        return community

    async def public_community(
        self, listing_id: str, *, for_update: bool = False
    ) -> CommunityProgram | None:
        query = _COMMUNITY.where(CommunityProgram.id == listing_id, _PUBLIC_COMMUNITY)
        if for_update:
            query = query.with_for_update()
        return await self.db.scalar(query)

    async def saved(
        self, user_id: str
    ) -> tuple[list[CatalogListing], list[UnavailableBookmark]]:
        ids = await SavedProgramRepository(self.db).listing_ids(user_id)
        if not ids:
            return [], []
        official = await self.db.scalars(_OFFICIAL.where(OfficialProgram.id.in_(ids)))
        community = await self.db.execute(
            _COMMUNITY.add_columns(_PUBLIC_COMMUNITY).where(
                CommunityProgram.id.in_(ids)
            )
        )
        listings = [CatalogListing.from_official(row) for row in official]
        listings.sort(key=lambda listing: listing.name.casefold())
        unavailable = []
        for row, public in sorted(community, key=lambda pair: pair[0].name.casefold()):
            if public:
                listings.append(CatalogListing.from_community(row))
            else:
                unavailable.append(
                    UnavailableBookmark(row.id, row.name, row.display_name)
                )
        return listings, unavailable

    async def bookmark_target_exists(self, listing_id: str) -> bool:
        official = _OFFICIAL.where(OfficialProgram.id == listing_id)
        community = _COMMUNITY.where(CommunityProgram.id == listing_id)
        return await self.db.scalar(select(official.exists() | community.exists()))

    async def publication(
        self, author_id: str, program_id: str
    ) -> CommunityProgram | None:
        return await self.db.scalar(
            _COMMUNITY.where(
                CommunityProgram.author_id == author_id,
                CommunityProgram.source_program_id == program_id,
            )
        )

    async def by_author(self, author_id: str) -> list[CommunityProgram]:
        return list(
            await self.db.scalars(
                _COMMUNITY.where(CommunityProgram.author_id == author_id).order_by(
                    CommunityProgram.name
                )
            )
        )

    async def publication_statuses(
        self, author_id: str, program_ids: list[str]
    ) -> dict[str, bool]:
        statuses = await self.db.execute(
            select(
                CommunityProgram.source_program_id, CommunityProgram.withdrawn
            ).where(
                CommunityProgram.author_id == author_id,
                CommunityProgram.source_program_id.in_(program_ids),
            )
        )
        return dict(statuses.all())

    async def discover(self) -> list[CatalogListing]:
        official = await self.db.scalars(_OFFICIAL.order_by(OfficialProgram.name))
        community = await self.db.scalars(
            _COMMUNITY.where(_PUBLIC_COMMUNITY).order_by(CommunityProgram.name)
        )
        return [
            *(CatalogListing.from_official(row) for row in official),
            *(CatalogListing.from_community(row) for row in community),
        ]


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
