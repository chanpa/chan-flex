"""One edit per shared Session Set design in a disposable template loader."""

from pathlib import Path

import pytest
from browser_helpers import signed_in_page, start_workout
from jinja2 import ChoiceLoader, DictLoader
from playwright.async_api import expect
from workout_helpers import prepare_workout

from app.frontend import templates

pytestmark = pytest.mark.asyncio(loop_scope="session")


def changed_controls():
    loader = templates.env.loader
    name = "sessions/_sets.html"
    source, _, _ = loader.get_source(templates.env, name)
    for token, marker in {
        "{{ label }}": "★",
        "Notes &amp; discomfort": "✎",
        "No rating": "◆",
        '{{ icon("pen",16) }}': "✓",
    }.items():
        assert source.count(token) == 1
        source = source.replace(token, marker + " " + token)
    return templates.env.overlay(
        loader=ChoiceLoader([DictLoader({name: source}), loader])
    )


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [390, 1280])
async def test_set_control_propagation(browser, browser_app, theme, width, monkeypatch):
    program, workout, cookie = prepare_workout(
        browser_app["database_url"],
        "Set controls",
        personal=True,
        positions=[
            {"Dumbbell Bench Press": dict(sets=1, reps=8, side="separate")},
            {"Side Plank": dict(sets=1, seconds=30)},
            {"Rowing": dict(sets=None, reps=None, targets={"duration": 120})},
        ],
    )
    page = await signed_in_page(
        browser, {**browser_app, "session_cookie": cookie}, width
    )
    page.set_default_timeout(4000)
    await page.add_init_script(f"localStorage.setItem('theme','{theme}')")
    url = f"{browser_app['base_url']}/programs/{program}/workouts/{workout}"

    async def visit(edited=False, *, script=False):
        prefix = "★ " if edited else ""
        notes = "✎ Notes & discomfort" if edited else "Notes & discomfort"
        rating = "◆ No rating" if edited else "No rating"
        saved = "recorded ·" if script else "saved ·"
        await page.goto(url)
        await start_workout(page.get_by_role("button", name="Start"))
        await expect(page.locator("html")).to_have_class(
            "light" if theme == "light" else ""
        )
        order = page.get_by_role("button", name="Order", exact=True)
        control = await order.screenshot(animations="disabled")
        for side, weight, count in (
            ("left", "0", "7"),
            ("right", "12", "9"),
            ("", "5", "32"),
        ):
            unit = "Reps" if side else "Seconds"
            action = "Log set 1" + (f" · {side}" if side else "")
            for correction, scope in enumerate(
                (page.locator(".live-exercise:visible"), page.get_by_role("dialog"))
            ):
                load = scope.get_by_label(prefix + "Weight · kg", exact=True).filter(
                    visible=True
                )
                reps = scope.get_by_label(prefix + unit, exact=True).filter(
                    visible=True
                )
                await expect(load).to_be_editable()
                await expect(reps).to_be_editable()
                notes_label = scope.get_by_text(notes, exact=True).filter(visible=True)
                if correction:
                    await expect(notes_label).to_be_visible()
                else:
                    await notes_label.click()
                await expect(
                    scope.get_by_role("combobox").locator("option").first
                ).to_have_text(rating)
                if correction:
                    await expect(load).to_have_value(weight)
                    await expect(reps).to_have_value(count)
                    await scope.get_by_label("Increase weight").click()
                    await expect(load).to_have_value(str(float(weight) + 2.5))
                    await page.keyboard.press("Escape")
                else:
                    await expect(load).to_have_value("")
                    await load.fill(weight)
                    await reps.fill(count)
                    await page.get_by_role("button", name=action, exact=True).click()
                    last = page.get_by_title("Edit last result")
                    await expect(last).to_contain_text(
                        f"{saved} {weight} kg · {count} {unit.lower()}"
                    )
                    await last.click()
        dialog = page.get_by_role("dialog")
        await page.get_by_text("More details", exact=True).click()
        await expect(
            page.get_by_label("Private discomfort")
            .filter(visible=True)
            .locator("option")
            .first
        ).to_have_text(rating)
        await page.get_by_text("More details", exact=True).click()
        await page.get_by_label("Minutes", exact=True).fill("2")
        await page.get_by_role("button", name="Save effort").click()
        last = page.get_by_title("Edit last result")
        await expect(last).to_contain_text("Cardio " + saved)
        await last.click()
        await dialog.get_by_text("More details").click()
        await expect(
            dialog.get_by_role("combobox").locator("option").first
        ).to_have_text(rating)
        await page.keyboard.press("Escape")
        for exercise, size in (
            ("Dumbbell Bench Press", 2),
            ("Side Plank", 1),
            ("Rowing", 1),
        ):
            await page.get_by_role("button", name="Review " + exercise).click()
            await expect(
                dialog.get_by_role("combobox").locator("option").first
            ).to_have_text(rating)
            rows = dialog.locator("[data-result-list] button")
            await expect(rows).to_have_count(size)
            for row in await rows.all():
                assert ("✓" in await row.inner_text()) == edited
            await page.keyboard.press("Escape")
        assert (await page.request.post(page.url + "/abandon")).ok
        return control

    baseline = await visit()
    with monkeypatch.context() as patch:
        patch.setattr(templates, "env", changed_controls())
        assert await visit(True) == baseline
    script = Path("app/frontend/static/session-review.js").read_text()
    path = "**/static/session-review.js*"
    await page.route(
        path,
        lambda route: route.fulfill(
            body=script.replace(" saved · ", " recorded · "),
            content_type="text/javascript",
            headers={"cache-control": "no-store"},
        ),
    )
    assert await visit(script=True) == baseline
    await page.unroute(path)
    assert await visit() == baseline
    await page.close()
