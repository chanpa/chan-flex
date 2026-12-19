"""Print private Community Program and Exercise reports for authorized server operators."""

import asyncio
import json
from sqlalchemy import select
from app.db.cli import AsyncSessionLocal, engine
from app.db.models import CommunityReport, User


async def main():
    async with AsyncSessionLocal() as db:
        rows = (
            await db.execute(
                select(CommunityReport, User.email)
                .join(User, User.id == CommunityReport.reporter_id)
                .order_by(CommunityReport.submitted_at)
            )
        ).all()
        for report, email in rows:
            print(
                json.dumps(
                    {
                        "id": report.id,
                        "listing_id": report.listing_id,
                        "revision": report.revision,
                        "submitted_at": report.submitted_at.isoformat(),
                        "reason": report.reason,
                        "reporter_email": email,
                        "snapshot": report.snapshot,
                    },
                    ensure_ascii=False,
                )
            )
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
