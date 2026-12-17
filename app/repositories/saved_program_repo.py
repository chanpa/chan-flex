from sqlalchemy import delete, select
from sqlalchemy.dialects.postgresql import insert as postgresql_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import CommunityProgram, OfficialProgram, SavedProgram


class SavedProgramRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def listings(self, user_id: str):
        ids = list(
            await self.session.scalars(
                select(SavedProgram.listing_id).where(SavedProgram.user_id == user_id)
            )
        )
        if not ids:
            return []
        official = list(
            await self.session.scalars(
                select(OfficialProgram).where(OfficialProgram.id.in_(ids))
            )
        )
        community = list(
            await self.session.scalars(
                select(CommunityProgram).where(CommunityProgram.id.in_(ids))
            )
        )
        results = [*official, *community]
        return sorted(results, key=lambda listing: listing.name.casefold())

    async def contains(self, user_id: str, listing_id: str) -> bool:
        return await self.session.get(SavedProgram, (user_id, listing_id)) is not None

    async def save(self, user_id: str, listing_id: str) -> None:
        insert = {
            "postgresql": postgresql_insert,
            "sqlite": sqlite_insert,
        }[self.session.get_bind().dialect.name]
        await self.session.execute(
            insert(SavedProgram)
            .values(user_id=user_id, listing_id=listing_id)
            .on_conflict_do_nothing(index_elements=["user_id", "listing_id"])
        )

    async def unsave(self, user_id: str, listing_id: str) -> None:
        await self.session.execute(
            delete(SavedProgram).where(
                SavedProgram.user_id == user_id,
                SavedProgram.listing_id == listing_id,
            )
        )
