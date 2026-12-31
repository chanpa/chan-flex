"""One row design serves history, day results and both Progress lists."""

import asyncio

import pytest
from browser_helpers import signed_in_page, submit_once
from jinja2 import ChoiceLoader, DictLoader
from playwright.async_api import expect
from test_progress_visuals import change_chart_measure
from ui_probe import build_probe, check_created_control, outlined_class

from app.frontend import templates

pytestmark = pytest.mark.asyncio(loop_scope="session")


@pytest.fixture(scope="module")
def row_styles(tmp_path_factory):
    return build_probe(
        tmp_path_factory,
        ".history-attempt:not([hidden]) {",
        ".history-attempt:not([hidden]) { box-shadow: inset 0 0 0 3px magenta;",
        "sessions.css",
    )


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [390, 1280])
async def test_session_row_propagation(
    browser, browser_app, theme, width, row_styles, monkeypatch
):
    page = await signed_in_page(browser, browser_app, width)
    await page.add_init_script(f"localStorage.setItem('theme','{theme}')")
    base = browser_app["base_url"]
    day = browser_app["current_session_local_date"]
    session = f"/sessions/{browser_app['current_session_id']}"
    target = f'a[href="{session}"]'
    active = f'a[href="/sessions/{browser_app["active_session_id"]}"]'
    period = f"range=custom&start={day}&end={day}"

    async def visit(marker="", *, styled=False):
        controls = []

        async def check(scope):
            link = scope.locator(target)
            await expect(link).to_be_visible()
            await expect(link.locator("h3")).to_contain_text(
                "Browser Test Workout" + marker
            )
            await expect(link).to_contain_text("682 kg")
            shadows = await scope.locator(".history-attempt:visible").evaluate_all(
                "rows => rows.map(row => getComputedStyle(row).boxShadow)"
            )
            assert shadows and all(
                ("rgb(255, 0, 255)" in shadow) == styled for shadow in shadows
            ), shadows
            for title in await scope.locator(
                ".history-attempt:visible h3"
            ).all_inner_texts():
                assert ("★" in title) == bool(marker)

        await page.goto(base + "/sessions")
        await check(page.locator("main"))
        await expect(page.locator("main").locator(active)).to_contain_text("Resume")
        await page.goto(base + "/")
        recent = page.get_by_role("region", name="Recent Sessions")
        await check(recent)
        unrelated = recent.get_by_role("link", name="View all")
        observe = "a => [a.innerText, a.pathname, getComputedStyle(a).boxShadow]"
        controls.append(await unrelated.evaluate(observe))
        today = page.get_by_role("button", name="Today,")
        await today.press("Enter")
        await check(page.get_by_role("dialog"))
        await page.keyboard.press("Escape")
        await expect(today).to_be_focused()

        await page.goto(f"{base}/progress?bucket=daily&{period}")
        await page.locator(".frequency-chart a").last.press("Enter")
        focused = page.locator("#focused-sessions")
        await check(focused)
        for tab in ("exercise", "workout", "program"):
            await page.goto(
                f"{base}/progress/{tab}s?{tab}_id={browser_app[tab + '_id']}&{period}"
            )
            recent = page.locator("#recent-sessions")
            controls.append(await recent.locator("a:visible").first.evaluate(observe))
            if tab == "program":
                await recent.locator("a:visible").first.press("Enter")
                await check(focused)
            else:
                await recent.locator("a:visible").first.press("Enter")
                panel = page.locator("#attempt-details")
                await expect(panel).to_be_focused()
                await check(panel)
            for _ in range(2):
                async with page.expect_response(
                    lambda r: r.request.headers.get("hx-request") == "true"
                ) as exchange:
                    await change_chart_measure(
                        page.get_by_role("group", name="Chart measure")
                    )
                response = await exchange.value
                html = await response.text()
                assert response.ok and f'href="{session}"' in html
                assert ("Browser Test Workout★" in html) == bool(marker)
                before_open = page.url
                opener = recent.get_by_role("button", name="Sessions")
                await opener.press("Enter")
                dialog = page.get_by_role("dialog", name="Session history")
                await check(dialog)
                await page.keyboard.press("Escape")
                await expect(opener).to_be_focused()
                await expect(page).to_have_url(before_open)
        return controls

    baseline = await visit()
    owner = "sessions/_row.html"
    loader = templates.env.loader
    source, _, _ = loader.get_source(templates.env, owner)
    edited = source.replace(
        "    {{ ws.display_workout_name }}", "    {{ ws.display_workout_name }}★"
    )
    with monkeypatch.context() as patch:
        overlay = ChoiceLoader([DictLoader({owner: edited}), loader])
        patch.setattr(templates, "env", templates.env.overlay(loader=overlay))
        assert await visit("★") == baseline
    await page.route(
        "**/static/styles.css*",
        lambda route: route.fulfill(
            path=row_styles, headers={"cache-control": "no-store"}
        ),
    )
    assert await visit(styled=True) == baseline
    await page.unroute("**/static/styles.css*")
    assert await visit() == baseline


@pytest.fixture(scope="module")
def recovery_styles(tmp_path_factory):
    return outlined_class(tmp_path_factory, "panel")


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [390, 1280])
async def test_finished_report(
    browser, browser_app, recovery_styles, theme, width, monkeypatch
):
    page = await signed_in_page(browser, browser_app, width)
    await page.add_init_script(f"localStorage.setItem('theme','{theme}')")
    base = browser_app["base_url"]
    session = f"/sessions/{browser_app['current_session_id']}"
    day = browser_app["current_session_local_date"]
    progress = f"{base}/progress/workouts?workout_id={browser_app['workout_id']}&range=custom&start={day}&end={day}&metric=volume"
    report = page.locator(".session-report")
    trigger = page.get_by_role("button", name="Delete session", exact=True)
    warning = page.get_by_role("dialog", name="Delete session?")
    cancel = warning.get_by_role("button", name="Cancel")

    async def review(marked=False):
        await expect(page).to_have_url(base + session)
        await expect(page.locator("html")).to_have_css("color-scheme", theme)
        await expect(
            report.get_by_role("group", name="Strength totals")
        ).to_contain_text("682 kg")
        assert await report.evaluate("el => el.scrollWidth <= el.clientWidth")
        disclosure = page.get_by_label("Set results for Playwright Bench Press")
        await disclosure.press("Enter")
        await report.get_by_role("button", name="Show all").press("Enter")
        await expect(disclosure.locator("..")).to_have_attribute("open", "")
        await trigger.press("Enter")
        await expect(cancel).to_be_focused()
        await expect(warning).to_contain_text("can’t be undone")
        assert ("★confirm" in await warning.inner_text()) == marked
        await cancel.press("Enter")
        await expect(trigger).to_be_focused()
        return await report.locator(".report-cover, .report-exercise").all_inner_texts()

    await page.goto(base + session)
    direct = await review()
    link = report.get_by_role("link", name="Review next targets")
    pending = asyncio.get_running_loop().create_future()
    await page.route("**/targets", lambda route: pending.set_result(route), times=1)
    await link.press("Enter")
    route = await asyncio.wait_for(pending, timeout=5)
    sheet = page.get_by_role("dialog")
    await expect(sheet.get_by_role("status")).to_have_text("Loading…")
    await route.abort()
    await expect(sheet.get_by_role("alert")).to_contain_text("Could not verify targets")
    await check_created_control(
        page,
        sheet.get_by_role("alert"),
        sheet.get_by_role("button", name="Close"),
        recovery_styles,
    )
    await expect(sheet.get_by_role("button", name="Close")).to_be_focused()
    await page.keyboard.press("Escape")
    await expect(link).to_be_focused()
    await link.press("Enter")
    await expect(sheet.get_by_role("heading", level=1)).to_be_focused()
    await page.keyboard.press("Escape")
    await expect(link).to_be_focused()

    await page.goto(progress)
    await page.locator("#recent-sessions a:visible").first.press("Enter")
    panel = page.locator("#attempt-details")
    await expect(panel).to_be_focused()
    await expect(panel).to_contain_text("682 kg")
    selected = page.url
    owner = "components/choice_sheet.html"
    loader = templates.env.loader
    source, _, _ = loader.get_source(templates.env, owner)
    token = '{{ sheet_heading(id ~ "-title",title) }}'
    edited = source.replace(token, "★confirm " + token)
    with monkeypatch.context() as patch:
        overlay = ChoiceLoader([DictLoader({owner: edited}), loader])
        patch.setattr(templates, "env", templates.env.overlay(loader=overlay))
        await panel.get_by_role("link").press("Enter")
        assert await review(True) == direct
        await report.get_by_role("link", name="Back to Progress").press("Enter")
        await expect(page).to_have_url(selected)
        await expect(panel).to_be_in_viewport()
    await (
        page.locator("#recent-sessions")
        .get_by_role("button", name="Sessions")
        .press("Enter")
    )
    row = sheet.get_by_role("link")
    await row.press("Enter")
    assert await review() == direct
    await page.go_back()
    await expect(row).to_be_focused()
    await row.press("Enter")
    await trigger.press("Enter")
    await page.keyboard.press("Escape")
    await expect(trigger).to_be_focused()
    await trigger.press("Enter")
    await submit_once(page, "Delete session", scope=warning)
    await expect(page).to_have_url(base + "/sessions")
    assert (await page.request.get(base + session)).status == 404
