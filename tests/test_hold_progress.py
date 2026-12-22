import re

import pytest_asyncio

from tests.test_exercise_creation import exercise_form, find_exercises


@pytest_asyncio.fixture
async def holds(client, workout_with_exercise):
    workout = workout_with_exercise["workout"]
    url = f"/programs/{workout.program_id}/workouts/{workout.id}"
    await client.post(
        "/exercises",
        data=exercise_form() | dict(name="Curl Hold", strength_unit="seconds"),
    )
    exercise = (await find_exercises(client, "Curl Hold"))[0]["id"]
    target = dict(exercise_id=exercise, sets=1, seconds=30, side="separate", load_kg=4)
    assert (await client.post(url + "/exercises", data=target)).status_code == 303

    async def perform(*efforts, rating=None):
        session = (await client.post(url + "/start")).headers["location"]
        links = re.findall(r'data-set-url="([^"]+)"', (await client.get(session)).text)[
            -2:
        ]
        for link, (seconds, kg) in zip(links, efforts, strict=False):
            assert (
                await client.post(
                    link + "/log", data=dict(duration_seconds=seconds, weight_kg=kg)
                )
            ).status_code == 200
        if rating is not None:
            action = re.findall(
                r'action="([^"]+/discomfort/[^"]+)"', (await client.get(session)).text
            )[-1]
            assert (
                await client.post(action, data=dict(rating=rating))
            ).status_code == 200
        assert (await client.post(session + "/finish")).status_code == 303
        return session

    return perform, f"/progress/exercises?range=all&exercise_id={exercise}", url


async def page_text(client, url):
    return " ".join(re.sub("<[^>]+>", " ", (await client.get(url)).text).split())


async def test_hold_records(client, holds):
    perform, progress, url = holds
    baseline = await perform((30, 5), (12, 9))
    assert "Personal record" not in await page_text(client, baseline)
    history = await page_text(client, progress)
    assert "Total hold time 42 seconds" in history
    assert "Completed sets 1" in history
    assert "Highest weight 9 kg · Right · 12 seconds" in history
    assert "Highest weight at target 5 kg · Left · 30 seconds" in history
    tie = await perform((30, 5), (12, 9))
    assert "Personal record" not in await page_text(client, tie)
    partial = await perform((33, 7))
    saved = await page_text(client, partial)
    assert (
        "Longest hold: 33 seconds" in saved
        and "Highest weight at target: 7 kg" in saved
    )
    assert "Highest weight: " not in saved
    history = await page_text(client, progress + "&metric=longest")
    assert "Completed sets 2" in history and "Total hold time 117 seconds" in history
    assert "Longest hold 33 seconds · Left" in history
    assert "Highest weight at target 7 kg · Left · 33 seconds" in history
    assert (
        await client.post(partial + "/delete", data={"intent": "delete_finished"})
    ).status_code == 303
    assert "Longest hold 30 seconds" in await page_text(client, progress)


async def test_hold_workload(client, holds):
    perform, _, url = holds
    session = await perform((31, 5), (21, 8))
    _, _, program, _, workout = url.split("/")
    assert "52 seconds Total hold time" in await page_text(client, session)
    for path in [f"workouts?workout_id={workout}", f"programs?program_id={program}"]:
        assert "52 seconds" in await page_text(
            client, "/progress/" + path + "&range=all&metric=hold_time"
        )


async def test_resistance_review(client, holds):
    perform, progress, url = holds

    async def offered():
        return "Review resistance" in await page_text(client, progress)

    success = ((30, 4), (31, 5))
    await perform(*success, rating=1)
    await perform(*success, rating=1)
    assert not await offered()
    await perform((30, 4))
    await perform(*success, rating=2)
    await perform(*success)
    assert not await offered()
    await perform(*success, rating=3)
    assert not await offered()
    await perform(*success, rating=2)
    assert await offered()
    active = (await client.post(url + "/start")).headers["location"]
    assert "Review resistance" in await page_text(client, active)
    await client.post(active + "/finish")
    assert not await offered()


async def test_hold_period_and_record_recalculation(client, holds):
    perform, progress, _ = holds
    await perform((30, 4), (30, 4))
    best = await perform((32, 6), (19, 12))
    next_best = await perform((31, 5), (15, 11))
    assert "Personal record" not in await page_text(client, next_best)
    assert "Highest weight record: 12 kg · Right · 19 seconds" in await page_text(
        client, "/progress"
    )
    assert "12 kg" not in await page_text(
        client,
        progress.replace("range=all", "range=custom&start=2001-01-01&end=2001-01-31"),
    )
    assert (
        await client.post(best + "/delete", data={"intent": "delete_finished"})
    ).status_code == 303
    saved = await page_text(client, next_best)
    assert "Highest weight: 11 kg · Right · 15 seconds" in saved
    assert "Highest weight at target: 5 kg · Left · 31 seconds" in saved
    assert "Longest hold: 31 seconds · Left" in saved


async def test_review_future_hold_against_original_prescription(client, holds):
    perform, _, url = holds
    for _ in range(3):
        session = await perform((31, 5), (30, 4), rating=1)
    path = url + "/targets"
    assert path in (await client.get(session)).text
    page = await page_text(client, path)
    assert "Review resistance" in page and "1 × 30s · 4 kg · Each side" in page
    assert "Left · 5 kg · 31s / Right · 4 kg · 30s" in page
    assert "Target met" in page and "Discomfort · 1 / 10" in page
    await perform((30, 4), rating=3)
    page = await page_text(client, path)
    assert "Partial" in page and "Review resistance" not in page
