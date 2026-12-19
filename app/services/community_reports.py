from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, OperationalError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import CommunityReport
from app.services.program_catalog import CatalogListing


async def has_report(
    db: AsyncSession, reporter_id: str, listing_id: str, revision: int
) -> bool:
    report_id = await db.scalar(
        select(CommunityReport.id).filter_by(
            reporter_id=reporter_id, listing_id=listing_id, revision=revision
        )
    )
    return report_id is not None


async def submit_report(
    db: AsyncSession, reporter_id: str, listing: CatalogListing, reason: str
) -> bool:
    listing_id, revision = listing.id, listing.revision
    return await file_report(
        db,
        CommunityReport(
            reporter_id=reporter_id,
            listing_id=listing_id,
            revision=revision,
            reason=reason,
            snapshot={
                "name": listing.name,
                "description": listing.description,
                "display_name": listing.author,
                "goals": listing.goals,
                "experience": listing.experience,
                "weekly_frequency": listing.weekly_frequency,
                "duration_weeks": listing.duration_weeks,
                "source_author": listing.community.source_author
                or (
                    "Chan Flex" if listing.community.source_catalog_listing_id else None
                ),
                "source_name": (listing.snapshot or {}).get("source_name"),
                "source_catalog_listing_id": listing.community.source_catalog_listing_id,
                "snapshot": listing.snapshot,
            },
        ),
    )


async def file_report(db: AsyncSession, report: CommunityReport) -> bool:
    reporter_id, listing_id, revision = (
        report.reporter_id,
        report.listing_id,
        report.revision,
    )
    db.add(report)
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        return await has_report(db, reporter_id, listing_id, revision)
    except OperationalError:
        await db.rollback()
        return False
    return True
