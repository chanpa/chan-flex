from sqlalchemy import delete, select
from sqlalchemy.dialects.postgresql import insert as postgresql_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import OfficialProgram, SavedProgram


class SavedProgramRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def listings(self, user_id: str) -> list[OfficialProgram]:
        return list(
            await self.session.scalars(
                select(OfficialProgram)
                .join(SavedProgram)
                .where(SavedProgram.user_id == user_id)
                .order_by(OfficialProgram.name)
            )
        )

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
