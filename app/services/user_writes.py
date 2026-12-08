from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import User


async def lock_user_writes(db: AsyncSession, user_id: str) -> None:
    """Serialize lifecycle decisions for a user until the transaction ends."""
    if db.get_bind().dialect.name == "sqlite":
        # SQLite takes a database-wide writer lock. The self-assignment also
        # suppresses User.last_login_at's automatic value on UPDATE.
        await db.execute(
            update(User.__table__)
            .where(User.id == user_id)
            .values(last_login_at=User.last_login_at)
        )
        return

    await db.execute(select(User.id).where(User.id == user_id).with_for_update())
