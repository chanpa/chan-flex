"""Default art for Official listings published before cover selection."""

from typing import TYPE_CHECKING

from app.db.models import WorkoutListing

if TYPE_CHECKING:
    from app.services.program_catalog import CatalogListing


_COVERS = {
    "mentzer-inspired": 0,
    "full-body-ab": 2,
    "upper-lower": 1,
    "push-pull-legs": 5,
    "everyday-strength": 4,
    "walk-and-build": 3,
    "core-and-balance": 5,
    "beginner-5x5": 2,
    "classic-body-part-split": 0,
    "power-hypertrophy-upper-lower": 1,
    "tendon-health": 4,
    "tendon-knee": 2,
    "tendon-achilles": 3,
    "tendon-shoulder": 1,
    "tendon-elbow-and-forearm": 4,
    "tendon-upper-body": 0,
    "tendon-lower-body": 5,
}


def listing_cover(listing: CatalogListing | WorkoutListing) -> int:
    if isinstance(listing, WorkoutListing):
        key = listing.id if listing.author_id is None else None
        return workout_cover(listing.snapshot["workouts"][0], key)
    if isinstance(cover := listing.snapshot.get("cover"), int):
        return cover
    return _COVERS.get(listing.id, 0) if listing.source == "official" else 0


def uses_default_cover(listing: CatalogListing) -> bool:
    return listing.source == "official" and listing.snapshot.get("cover") is None


def template_snapshot(listing: CatalogListing | WorkoutListing) -> dict:
    """Include the art shown in Discover without changing the published revision."""
    snapshot = listing.snapshot
    if isinstance(listing, WorkoutListing):
        [workout] = snapshot["workouts"]
        return {**snapshot, "workouts": [{**workout, "cover": listing_cover(listing)}]}
    if listing.source != "official":
        return snapshot
    return {
        **snapshot,
        "cover": listing_cover(listing),
        "workouts": [
            {**workout, "cover": workout_cover(workout, listing.id, day)}
            for day, workout in enumerate(snapshot["workouts"], 1)
        ],
    }


def workout_cover(
    workout: dict, official_id: str | None, day: int | None = None
) -> int:
    if isinstance(cover := workout.get("cover"), int):
        return cover
    if not official_id:
        return 0
    if day is not None:
        # Tendon routines have their own listings. Other days use the numbered
        # Workout ID assigned when the Official catalog was published.
        origin = workout.get("catalog_origin") or {}
        official_id = origin.get("id") or f"{official_id}-{day}"
    plan, _, number = official_id.rpartition("-")
    if plan in _COVERS and number.isdecimal():
        return (_COVERS[plan] + int(number) - 1) % 6
    return _COVERS.get(official_id, 0)
