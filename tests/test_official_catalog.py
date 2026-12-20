import io
import json
import os
import subprocess
import sys
import tarfile
from pathlib import Path

import pytest

from app.db.models.exercise import Equipment, ExerciseCategory, MuscleGroup, MuscleRole
from app.services.exercise_revisions import official_id


async def test_one_definition_reaches_discover(client, db_session):
    from app.exercise_catalog import DEFINITIONS, catalog_rows
    from app.services.official_exercises import seed_exercises

    row = {
        "key": "incline-fly",
        "name": "Incline Fly",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.DUMBBELL,
        "requirements": ["dumbbell", "bench"],
        "description": "A fly on an incline.",
        "instructions": "Keep your elbows slightly bent.",
        "video_url": "",
        "muscles": [(MuscleGroup.CHEST, MuscleRole.PRIMARY)],
    }
    await seed_exercises(db_session, catalog_rows([*DEFINITIONS, row]))
    url = "/discover/exercises?search=incline+fly&equipment="
    assert "Incline Fly" not in (await client.get(url + "barbell")).text
    path = "/discover/exercises/" + official_id("incline-fly")
    assert path in (await client.get(url + "dumbbell")).text
    detail = (await client.get(path)).text
    assert "Adjustable bench" in detail
    assert "Keep your elbows slightly bent." in detail
    assert "Chest" in detail


def test_duplicate_key_cannot_be_hidden_by_a_rename():
    from app.exercise_catalog import DEFINITIONS, catalog_rows

    first = DEFINITIONS[0]
    with pytest.raises(ValueError, match="Duplicate key"):
        list(catalog_rows([first, dict(first, name="Another press")]))


@pytest.mark.parametrize(
    "changes",
    [
        {"name": " "},
        {"key": ""},
        {"instructions": ""},
        {"description": " "},
        {"category": ExerciseCategory.CARDIO},
        {"equipment": None},
        {"requirements": ["bench"]},
        {"requirements": ["unknown"]},
        {"requirements": None},
        {"muscles": []},
        {"muscles": [(MuscleGroup.ABS, MuscleRole.SECONDARY)]},
        {"muscles": [(MuscleGroup.ABS, MuscleRole.PRIMARY)] * 2},
        {"strength_unit": "minutes"},
        {"supported_measurements": ["duration"]},
    ],
)
def test_invalid_strength_definition(changes):
    from app.exercise_catalog import DEFINITIONS, catalog_rows

    with pytest.raises(ValueError):
        list(catalog_rows([{**DEFINITIONS[0], **changes}]))


@pytest.mark.parametrize(
    "changes",
    [
        {"activity_type": None},
        {"strength_unit": "seconds"},
        {"category": ExerciseCategory.STRENGTH},
        {"muscles": [(MuscleGroup.ABS, MuscleRole.PRIMARY)]},
        {"supported_measurements": ["jumps"]},
    ],
)
def test_invalid_cardio_definition(changes):
    from app.exercise_catalog import CARDIO_EXERCISES, catalog_rows

    with pytest.raises(ValueError):
        list(catalog_rows([{**CARDIO_EXERCISES[0], **changes}]))


def test_release_guard_distinguishes_rename_retirement_and_key_change():
    from app.exercise_catalog import DEFINITIONS, catalog_rows
    from app.official_exercise import inventory, validate_release

    press = DEFINITIONS[0]
    previous = inventory([press])
    renamed = dict(press, name="Flat Barbell Press")
    validate_release(previous, [renamed], {})
    assert next(catalog_rows([renamed]))["id"] == official_id("Barbell Bench Press")
    with pytest.raises(ValueError, match="Barbell Bench Press"):
        validate_release(previous, [dict(press, key="Flat Barbell Press")], {})
    with pytest.raises(ValueError, match="Barbell Bench Press"):
        validate_release(previous, [dict(press, strength_unit="seconds")], {})
    validate_release(previous, [], {"Barbell Bench Press": "reps"})
    with pytest.raises(ValueError, match="Barbell Bench Press"):
        validate_release(previous, [press], {"Barbell Bench Press": "reps"})


def test_release_catalog(tmp_path):
    """Use the target branch's own rules so a rule change cannot rewrite history."""
    from app.exercise_catalog import DEFINITIONS, RETIRED
    from app.official_exercise import validate_release

    base = os.getenv("EXERCISE_BASE")
    if not base and Path(".git").exists():
        base = "HEAD"
    if base:
        archive = subprocess.check_output(["git", "archive", base, "app"])
        with tarfile.open(fileobj=io.BytesIO(archive)) as files:
            files.extractall(tmp_path, filter="data")
    if (tmp_path / "app/official_exercise.py").exists():
        previous = json.loads(
            subprocess.check_output(
                [
                    sys.executable,
                    "-c",
                    """
import json
from app.exercise_catalog import DEFINITIONS, RETIRED
from app.official_exercise import inventory
print(json.dumps(inventory(DEFINITIONS) | RETIRED))
""",
                ],
                cwd=tmp_path,
            )
        )
    else:
        # Before permanent keys, the original names determined reserved IDs.
        fixture = Path(__file__).with_name("fixtures") / "exercise_keys_v1.json"
        previous = json.loads(fixture.read_text())
    validate_release(previous, DEFINITIONS, RETIRED)


def test_partial_selection_cannot_override_identity():
    from app.exercise_catalog import CORE_EXERCISES, catalog_rows

    with pytest.raises(ValueError, match="ppl"):
        list(catalog_rows([dict(CORE_EXERCISES[0], ppl={"key": "other"})], ppl=True))


def test_incomplete_hold():
    from dataclasses import replace

    from app.isometric_exercises import HOLDS

    with pytest.raises(ValueError):
        replace(HOLDS[0], start=" ").definition()


def test_released_activity_and_timed_measurement_are_permanent():
    from app.db.models.exercise import ActivityType
    from app.exercise_catalog import CARDIO_EXERCISES, DEFINITIONS
    from app.official_exercise import inventory, validate_release

    walk = CARDIO_EXERCISES[0]
    plank = next(row for row in DEFINITIONS if row["key"] == "Plank")
    with pytest.raises(ValueError, match="Outdoor Walking"):
        validate_release(
            inventory([walk]), [dict(walk, activity_type=ActivityType.RUNNING)], {}
        )
    with pytest.raises(ValueError, match="Plank"):
        validate_release(inventory([plank]), [dict(plank, strength_unit="reps")], {})


def test_duplicate_display_name_cannot_silently_skip_a_seed():
    from app.exercise_catalog import DEFINITIONS, catalog_rows

    first = DEFINITIONS[0]
    with pytest.raises(ValueError, match="Duplicate Official name"):
        list(catalog_rows([first, dict(first, key="another-press")]))


async def test_release_can_explicitly_clear_guidance(client, db_session):
    from app.exercise_catalog import CORE_EXERCISES, catalog_rows
    from app.services.official_exercises import seed_exercises

    original = CORE_EXERCISES[0]
    await seed_exercises(db_session, catalog_rows([original]))
    await db_session.commit()
    changed = dict(
        original,
        description=None,
        instructions=None,
        video_url="https://www.youtube.com/watch?v=new",
    )
    path = "/discover/exercises/" + official_id("Barbell Bench Press")
    await seed_exercises(db_session, catalog_rows([changed]))
    await db_session.commit()
    detail = (await client.get(path)).raise_for_status().text
    assert "watch?v=new" in detail
    assert "foundational horizontal" not in detail
    assert "Lie flat on the bench" not in detail
    for field in ("description", "instructions"):
        with pytest.raises(ValueError):
            next(catalog_rows([{k: v for k, v in changed.items() if k != field}]))
