from dataclasses import dataclass
from functools import cached_property

from sqlalchemy import func, literal, select
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.datastructures import QueryParams

from app.db.models import CommunityProgram, OfficialProgram, Program, SavedProgram
from app.equipment_requirements_v1 import official_workouts
from app.repositories.program_repo import ListingKey, ProgramRepository
from app.repositories.saved_program_repo import SavedProgramRepository
from app.services.plan_writes import PlanNotFound
from app.services.equipment import fits_setup
from app.services.published_workouts import PublishedOption, published_workouts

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
    "tendon-health": (("general-fitness",), "all-levels", None),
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


@dataclass(frozen=True)
class CommunityDetails:
    author_id: str
    original_program_id: str | None
    source_catalog_listing_id: str | None
    source_author: str | None


@dataclass(frozen=True)
class CatalogListing:
    key: ListingKey
    name: str
    description: str
    author: str
    revision: int
    revisions: list[dict]
    snapshot: dict
    goals: tuple[str, ...]
    experience: str | None
    weekly_frequency: tuple[int, ...] | None
    duration_weeks: int | None
    community: CommunityDetails | None = None

    @property
    def id(self) -> str:
        return self.key.id

    @property
    def source(self) -> str:
        return self.key.source

    @property
    def is_tendon_health(self) -> bool:
        return self.source == "official" and self.id == "tendon-health"

    def is_author(self, user_id: str) -> bool:
        return self.community is not None and self.community.author_id == user_id

    @cached_property
    def positions(self) -> list[list[PublishedOption]]:
        return [
            choices
            for workout in published_workouts(self.snapshot)
            for choices in workout.positions
        ]

    @classmethod
    def from_official(cls, program: OfficialProgram) -> "CatalogListing":
        goals, experience, frequency = OFFICIAL_TRAINING.get(
            program.id, ((), None, None)
        )
        return cls(
            revision=program.revision,
            revisions=program.revisions,
            name=program.name,
            description=program.description,
            key=ListingKey("official", program.id),
            author="Chan Flex",
            goals=goals,
            experience=experience,
            weekly_frequency=frequency,
            duration_weeks=program.duration_weeks,
            snapshot={
                "name": program.name,
                "description": program.description,
                "progression": program.progression,
                "rest_days": program.rest_days,
                "duration_weeks": program.duration_weeks,
                "workouts": official_workouts(program.workouts),
            },
        )

    @classmethod
    def from_community(cls, program: CommunityProgram) -> "CatalogListing":
        return cls(
            revision=program.revision,
            revisions=program.revisions,
            name=program.name,
            description=program.description,
            key=ListingKey("community", program.id),
            community=CommunityDetails(
                author_id=program.author_id,
                original_program_id=program.source_program_id,
                source_catalog_listing_id=program.source_catalog_listing_id,
                source_author=program.source_author,
            ),
            author=program.display_name,
            goals=tuple(program.goals),
            experience=program.experience,
            # Accept a single fixed frequency as well as a low–high pair.
            weekly_frequency=tuple(program.weekly_frequency)
            if program.weekly_frequency
            else None,
            duration_weeks=program.duration_weeks,
            snapshot=program.snapshot,
        )

    @property
    def equipment(self) -> frozenset[str]:
        return frozenset(
            item
            for choices in self.positions
            for option in choices
            for item in option.equipment
            if item
        )

    @property
    def duration(self) -> str:
        return "open-ended" if self.duration_weeks is None else str(self.duration_weeks)

    @property
    def supplementary_count(self) -> int:
        return sum(w.get("role") == "supplementary" for w in self.snapshot["workouts"])

    @property
    def frequency_label(self) -> str:
        if self.weekly_frequency is None:
            return ""
        low, high = self.weekly_frequency[0], self.weekly_frequency[-1]
        count = str(low) if low == high else f"{low}–{high}"
        return "1 session per week" if count == "1" else f"{count} sessions per week"


@dataclass(frozen=True)
class UnavailableBookmark:
    id: str
    name: str
    display_name: str


# A publication can change on another connection after a preview was opened.
_OFFICIAL = select(OfficialProgram).execution_options(populate_existing=True)
_COMMUNITY = select(CommunityProgram).execution_options(populate_existing=True)
_PUBLIC_COMMUNITY = CommunityProgram.withdrawn.is_(False)


@dataclass(frozen=True)
class PreviewActions:
    is_author: bool
    followed_copy: Program | None
    archived_copies: list[tuple[Program, str | None]]


class ProgramCatalog:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def public_listing(
        self, listing_id: str, *, for_update: bool = False
    ) -> CatalogListing:
        official = await self.public_official(listing_id, for_update=for_update)
        if official is not None:
            return official
        community = await self.public_community(listing_id, for_update=for_update)
        if community is None:
            raise PlanNotFound("Program not found")
        return community

    async def preview_actions(
        self, user_id: str, listing: CatalogListing
    ) -> PreviewActions:
        if listing.is_author(user_id):
            return PreviewActions(True, None, [])
        copies = await ProgramRepository(self.db).get_listing_copies(
            user_id, listing.key
        )
        followed = next((copy for copy, _ in copies if not copy.is_archived), None)
        return PreviewActions(False, followed, [] if followed else copies)

    async def public_official(
        self, listing_id: str, *, for_update: bool = False
    ) -> CatalogListing | None:
        query = _OFFICIAL.where(OfficialProgram.id == listing_id)
        if for_update:
            query = query.with_for_update()
        row = await self.db.scalar(query)
        return CatalogListing.from_official(row) if row else None

    async def public_community(
        self, listing_id: str, *, for_update: bool = False
    ) -> CatalogListing | None:
        query = _COMMUNITY.where(CommunityProgram.id == listing_id, _PUBLIC_COMMUNITY)
        if for_update:
            query = query.with_for_update()
        row = await self.db.scalar(query)
        return CatalogListing.from_community(row) if row else None

    async def variation_source(self, program: Program) -> CatalogListing | None:
        # Credit the original even if it is no longer publicly discoverable.
        key = ListingKey.from_copy(program)
        if key is None and program.template_origin:
            key = ListingKey(**program.template_origin)
        if key is None:
            return None
        if key.source == "official":
            return await self.public_official(key.id)
        community = await self.db.scalar(
            _COMMUNITY.where(CommunityProgram.id == key.id)
        )
        return CatalogListing.from_community(community) if community else None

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

    async def bookmark_target_is_public(self, listing_id: str) -> bool | None:
        """Return None for a missing listing and False for a withdrawn one."""
        official = select(literal(True)).where(OfficialProgram.id == listing_id)
        community = select(_PUBLIC_COMMUNITY).where(CommunityProgram.id == listing_id)
        return await self.db.scalar(official.union_all(community))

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
        # Derive totals from current bookmarks and copies, including during withdrawal.
        saves = select(func.count(func.distinct(SavedProgram.user_id))).where(
            SavedProgram.listing_id == CommunityProgram.id
        )
        followers = select(func.count(func.distinct(Program.user_id))).where(
            Program.source_community_id == CommunityProgram.id,
            Program.is_archived.is_(False),
        )
        rows = await self.db.execute(
            _COMMUNITY.add_columns(saves.scalar_subquery(), followers.scalar_subquery())
            .where(CommunityProgram.author_id == author_id)
            .order_by(CommunityProgram.name)
        )
        listings = []
        for listing, save_count, follower_count in rows:
            listing.saves_count = save_count
            listing.followers_count = follower_count
            listings.append(listing)
        return listings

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
    setup: str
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
            setup=query.get("setup", ""),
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
                self.setup,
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
                and self.frequency in map(str, range(frequency[0], frequency[-1] + 1))
            )
            and (
                not (self.setup or self.equipment)
                or bool(listing.positions)
                and all(
                    any(self.accepts(option) for option in choices)
                    for choices in listing.positions
                )
            )
            and (not self.duration or self.duration == listing.duration)
        )

    def accepts(self, option: PublishedOption) -> bool:
        return (not self.setup or fits_setup(self.setup, option.requirements)) and (
            not self.equipment
            or None in option.equipment
            or not self.equipment.isdisjoint(option.equipment)
        )
