"""Rehearse each shared draft change separately in real editor journeys."""

import asyncio

import pytest
from browser_helpers import signed_in_page
from jinja2 import ChoiceLoader, DictLoader
from playwright.async_api import expect

from app.frontend import templates

pytestmark = pytest.mark.asyncio(loop_scope="session")


def changed_template(path, before, after):
    loader = templates.env.loader
    source, _, _ = loader.get_source(templates.env, path)
    assert source.count(before) == 1
    changed = {path: source.replace(before, after)}
    return templates.env.overlay(loader=ChoiceLoader([DictLoader(changed), loader]))


def underlined_feedback():
    return changed_template(
        "components/forms.html",
        'class="form-feedback',
        'class="form-feedback underline',
    )


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [390, 1280])
async def test_draft_feedback(browser, browser_app, theme, width, monkeypatch):
    page = await signed_in_page(browser, browser_app, width)
    await page.add_init_script(f"localStorage.setItem('theme','{theme}')")
    base = browser_app["base_url"]
    page.set_default_timeout(4000)

    program = await page.request.post(
        base + "/programs",
        form={"name": "Test cycle", "placements": '[{"name":"Training day"}]'},
    )
    workout = await page.request.post(base + "/workouts", form={"name": "Test workout"})
    assert program.ok and workout.ok

    pending = asyncio.Queue()
    await page.expose_function("reportPending", pending.put_nowait)

    async def compare(change):
        controls = []

        async def reject(editor, label, message):
            save = editor.get_by_role("button", name=label)
            await expect(save).to_have_accessible_name(
                label + (" ◆" if change == "action" else "")
            )
            await expect(editor.locator("html")).to_have_css("color-scheme", theme)
            url = await save.evaluate("el => el.form.action")
            if label in {"Add to program", "Update workout"}:
                url = base + "/workouts/validate-draft"
            # Observe after the form and document submit handlers, before native navigation.
            await save.evaluate("""button => window.addEventListener("submit", () => {
                window.reportPending([button.disabled, button.ariaBusy,
                    button.form.querySelector("[data-saving]").textContent])
            }, {once: true})""")
            if message == "Unable to save":
                await page.route(url, lambda route: route.abort(), times=1)
            async with page.expect_request(url) as attempt:
                await save.click()
            assert (await attempt.value).method == "POST"
            assert await asyncio.wait_for(pending.get(), 3) == [True, "true", "Saving…"]
            alert = editor.get_by_role("alert").filter(has_text=message)
            await expect(alert).to_be_visible()
            decoration = await alert.evaluate(
                "el => getComputedStyle(el).textDecorationLine"
            )
            assert decoration == ("underline" if change == "feedback" else "none"), (
                label,
                message,
                decoration,
            )
            await expect(save).to_be_enabled()
            controls.append(
                await editor.get_by_role("textbox").first.evaluate("""el => {
                const style = getComputedStyle(el);
                return [el.labels[0].innerText,style.color,style.borderRadius,style.textDecorationLine];
            }""")
            )

        async def private_exercise(parent, *, interrupt=False):
            opener = parent.get_by_role("button", name="New private Exercise")
            await opener.click()
            embedded = parent.frame_locator('iframe[title="New private Exercise"]')
            await expect(embedded.get_by_label("Exercise name")).to_be_focused()
            await embedded.get_by_label("Exercise name").fill("Bench")
            await embedded.get_by_role("radio", name="Cardio").check()
            if interrupt:
                await reject(embedded, "Create exercise", "Unable to save")
            await reject(embedded, "Create exercise", "Select an activity type")
            await embedded.get_by_role("button", name="Cancel").click()
            await expect(opener).to_be_focused()

        await page.goto(base + "/programs/new")
        title = "Winter training plan for a long mountain expedition"
        await page.get_by_label("Program Name").fill(title)
        await page.get_by_text("Schedule & recovery", exact=True).click()
        await page.get_by_label("Rest days").fill("3.0")
        await reject(page, "Create program", "whole")
        await page.get_by_label("Rest days").fill("3")
        await page.get_by_label("Weeks").fill("4.0")
        await reject(page, "Create program", "whole")

        await page.get_by_label("Weeks").fill("4")
        opener = page.get_by_role("button", name="New workout")
        await opener.press("Enter")
        child = page.frame_locator("#child-editor iframe")
        await expect(child.get_by_label("Workout name")).to_be_focused()
        await child.get_by_label("Workout name").fill("   ")
        await reject(child, "Add to program", "Name is required")
        await child.get_by_label("Workout name").fill("Morning lift")
        await child.get_by_role("button", name="Add exercises").click()
        await private_exercise(child, interrupt=True)
        await child.get_by_role("dialog").get_by_role("button", name="Cancel").click()
        await child.get_by_role("button", name="Add to program").click()
        row = page.locator("#placements summary")
        await expect(row).to_be_focused()
        await expect(row).to_contain_text("Morning lift")
        await expect(page.locator("h1")).to_have_text(title)
        await expect(page.locator("#summary")).to_have_text("4 weeks · 1 workout")
        assert await page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        await row.press("Enter")
        edit = page.get_by_role("button", name="Edit workout")
        await edit.press("Enter")
        await expect(child.get_by_role("button", name="Update workout")).to_be_visible()
        await expect(child.get_by_label("Workout name")).to_have_value("Morning lift")
        await child.get_by_label("Workout name").fill("   ")
        await reject(child, "Update workout", "Name is required")
        await child.get_by_role("button", name="Cancel").press("Enter")
        await expect(edit).to_be_focused()
        await expect(row).to_contain_text("Morning lift")
        await expect(page.get_by_label("Rest days")).to_have_value("3")
        await page.get_by_role("link", name="Cancel").click()
        await expect(page).to_have_url(base + "/programs")

        await page.goto(program.url + "/edit")
        await page.get_by_label("Weeks").fill("3.0")
        await reject(page, "Save changes", "whole")
        await page.get_by_role("link", name="Cancel").click()
        await expect(page).to_have_url(program.url)
        await page.get_by_role("link", name="1 Training day").click()
        placement = page.url
        for parent, path, label in [
            (placement, placement + "/draft", "Save changes"),
            (program.url, program.url + "/workouts/new", "Create workout"),
            (workout.url, workout.url + "/draft", "Save changes"),
        ]:
            await page.goto(path)
            await page.get_by_label("Workout name").fill("   ")
            await reject(page, label, "Name is required")
            await page.get_by_role("link", name="Cancel").click()
            await expect(page).to_have_url(parent)

        await page.goto(base + "/workouts/new")
        await page.get_by_label("Workout name").fill("   ")
        await reject(page, "Create workout", "Name is required")
        await page.get_by_role("button", name="Add exercises").click()
        await private_exercise(page)
        await page.goto(workout.url)
        await private_exercise(page)
        await page.goto(base + "/exercises/new")
        await page.get_by_label("Exercise name").fill("Bench")
        await page.get_by_role("radio", name="Cardio").check()
        await reject(page, "Create exercise", "Select an activity type")
        await page.get_by_role("link", name="Cancel").click()
        await expect(page).to_have_url(base + "/exercises")
        return controls

    baseline = await compare("original")
    with monkeypatch.context() as patch:
        patch.setattr(
            templates,
            "env",
            changed_template(
                "components/draft_actions.html",
                "{{ label }}</span>",
                "{{ label }}</span> ◆",
            ),
        )
        assert await compare("action") == baseline
    with monkeypatch.context() as patch:
        patch.setattr(
            templates,
            "env",
            underlined_feedback(),
        )
        assert await compare("feedback") == baseline
    assert await compare("restored") == baseline


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [390, 1280])
async def test_settings_and_publication_feedback(
    browser, browser_app, theme, width, monkeypatch
):
    page = await signed_in_page(browser, browser_app, width)
    await page.add_init_script(f"localStorage.setItem('theme','{theme}')")
    base = browser_app["base_url"]
    original = templates.env
    changed = underlined_feedback()
    controls = {}
    for phase in ("baseline", "edit", "restore"):
        edited = phase == "edit"
        monkeypatch.setattr(templates, "env", changed if edited else original)
        expected = "underline" if edited else "none"

        async def compare(errors, count, label):
            await expect(page.locator("html")).to_have_css("color-scheme", theme)
            await expect(errors).to_have_count(count)
            for alert in await errors.all():
                await expect(alert).to_be_visible()
                await expect(alert).to_have_css("text-decoration-line", expected)
            heading = page.get_by_role("heading", level=1)
            await expect(heading).to_have_css("text-decoration-line", "none")
            text = await heading.inner_text()
            if phase == "baseline":
                controls[label] = text
            assert text == controls[label]

        for field, message in (
            ("Time zone", "Choose a valid IANA time zone."),
            ("Weekly goal", "Choose a weekly goal of 1–7 sessions."),
            ("Weight increment", "Choose a listed weight increment."),
            (
                "Default hold preparation",
                "Choose a listed preparation and valid cue setting.",
            ),
        ):
            await page.goto(base + "/settings")
            choice = page.locator("main").get_by_label(field, exact=True)
            saved = await choice.input_value()
            async with page.expect_navigation() as rejection:
                await choice.evaluate("""select => {
                    select.add(new Option('Invalid', '999', true, true));
                    select.form.submit();
                }""")
            assert (await rejection.value).status == 422
            await expect(choice).to_have_value(saved)
            await compare(page.get_by_text(message, exact=True), 1, field)
        await page.goto(base + "/programs/" + browser_app["program_id"] + "/publish")
        await page.get_by_label("Public author name").fill(" ")
        await page.get_by_label("Sessions per week").fill("8")
        await page.get_by_label("Experience").evaluate("""select => {
            select.add(new Option('Unknown', 'unknown', true, true));
            select.form.submit();
        }""")
        await compare(page.get_by_role("alert"), 4, "Publication")
        await expect(
            page.get_by_role("button", name="Confirm publication")
        ).to_be_enabled()


async def test_reopen_nested_editor_before_close_event(browser, browser_app):
    page = await signed_in_page(browser, browser_app, 390)
    await page.goto(browser_app["base_url"] + "/programs/new")
    opener = page.get_by_role("button", name="New workout")
    await opener.click()
    field = page.frame_locator("#child-editor iframe").get_by_label("Workout name")
    await expect(field).to_be_focused()
    await field.fill("Discard this")
    # Reopen in the same task so the previous dialog's queued close
    # event cannot run until the new navigation has started.
    await opener.evaluate("""button => {
        document.querySelector("#child-editor").close();
        button.click();
    }""")
    await expect(field).to_have_value("")
    await expect(field).to_be_focused()
    await page.context.close()
