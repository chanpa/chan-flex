"""Follow publication controls through author, reader and template routes."""

import asyncio
import re

import pytest
from browser_helpers import confirm_program_action, sign_in_locally, signed_in_page
from jinja2 import ChoiceLoader, DictLoader
from playwright.async_api import expect
from ui_probe import build_probes

from app.frontend import templates

pytestmark = pytest.mark.asyncio(loop_scope="session")


async def press(page, name):
    await page.get_by_role("button", name=name, exact=True).press("Enter")


async def submit_once(page, name):
    button = page.get_by_role("button", name=name, exact=True)
    url = await button.evaluate("button => button.form.action")
    requests = []
    pending = asyncio.get_running_loop().create_future()

    def record(request):
        if request.url == url:
            requests.append(request.method)

    # Keep the form observable while Chromium waits for the native response.
    await button.evaluate("""button => {
        const target = document.createElement("iframe");
        target.hidden = true;
        target.name = button.form.target = "publication-result";
        document.body.append(target);
    }""")
    page.on("request", record)
    await page.route(url, lambda route: pending.set_result(route), times=1)
    await button.press("Enter")
    route = await asyncio.wait_for(pending, timeout=5)
    try:
        await expect(button).to_be_disabled()
        await expect(button).to_have_accessible_name(name)
        await expect(button).to_have_attribute("aria-busy", "true")
        await expect(
            page.get_by_role("status").filter(has_text="Saving…")
        ).to_have_count(1)
        assert await button.evaluate("""button => {
            let prevented = false;
            window.addEventListener("submit", event => {
                prevented = event.defaultPrevented;
            }, {once: true});
            button.form.requestSubmit();
            return prevented;
        }""")
    finally:
        await route.fulfill(status=204)
        page.remove_listener("request", record)
    assert requests == ["POST"]

    # Reset the intercepted attempt, then commit through the normal page.
    await page.evaluate("""() => {
        document.querySelector("iframe[name=publication-result]").remove();
        window.dispatchEvent(new PageTransitionEvent("pageshow", {persisted: true}));
    }""")
    await expect(button).to_be_enabled()
    await button.evaluate("button => button.form.removeAttribute('target')")
    await button.press("Enter")


async def prepare(author, base):
    await author.goto(base + "/discover/programs/beginner-5x5")
    await press(author, "Follow Program")
    program = author.url
    assert (await author.request.post(program + "/rest", form={"rest_days": "1"})).ok
    nested = (
        await author.locator('a[href*="/workouts/"]')
        .filter(has_text="5×5 A")
        .first.get_attribute("href")
    )
    await author.goto(base + "/discover/workouts/full-body-ab-1")
    await press(author, "Create personal copy")
    workout = author.url
    await author.request.post(
        base + "/exercises",
        form={
            "exercise_type": "cardio",
            "activity_type": "swimming",
            "name": "Brook swim",
            "instructions": "Swim quietly",
        },
    )
    [movement] = await (
        await author.request.get(base + "/exercises/search?q=Brook")
    ).json()
    for path in (base + nested, workout):
        await author.goto(path)
        key = "data-workout-exercise-id"
        position = await author.locator(f"[{key}]").first.get_attribute(key)
        assert (
            await author.request.post(
                path + "/exercises",
                form={
                    "exercise_id": movement["id"],
                    "duration": "00:10:00",
                    "alternative_to": position,
                },
            )
        ).ok
    return program, workout, base + "/exercises/" + movement["id"]


async def reviews(page, program, workout, exercise, check):
    await page.goto(exercise)
    await check(page, "author", fields=1)
    await page.get_by_label("Public author name").fill("Swim coach")
    await press(page, "Preview publication")
    await check(page, "heading release proof actions", rows=1, panels=1, kinds=1)
    await page.get_by_role("link", name="Cancel").press("Enter")
    await expect(page).to_have_url(exercise)
    for path in (program, workout):
        await page.goto(path + "/publish")
        if path == workout:
            await check(
                page,
                "trail heading author actions",
                fields=3,
                rows=1,
                panels=1,
                kinds=1,
            )
            await page.get_by_label("Public author name").fill("Swim coach")
            await page.get_by_label("Recommended usage").fill("Gentle start")
            await press(page, "Preview publication")
        await check(
            page,
            "heading consent author replace cancel",
            fields=1,
            rows=2,
            panels=2,
            kinds=1,
            grids=1,
        )
        await page.get_by_label("Public author name").fill("Swim coach")
        approval = page.get_by_label("Publish Brook swim")
        await press(page, "Preview all publications")
        await expect(approval).to_be_focused()
        await approval.press("Space")
        await press(page, "Preview all publications")
        await expect(page.get_by_text("Swim quietly").first).to_be_visible()
        await expect(
            page.get_by_text("Variation based on", exact=False)
        ).to_contain_text("Chan Flex")
        await check(
            page,
            ("heading rest author" if path == program else "trail advice")
            + " source group release proof actions",
            fields=int(path == program),
            rows=1,
            panels=2 if path == program else 1,
            kinds=1,
            grids=int(path == program),
        )
        await page.get_by_role("link", name="Cancel").press("Enter")
        await expect(page).to_have_url(path)


# One distinct visible outline per CSS owner. Include the indirect editor
# and Run consumers of these rules alongside the publication routes.
RULES = [
    ("base.css", ".publication-field"),
    ("base.css", ".publication-actions"),
    ("base.css", ".publication-review"),
    ("base.css", ".publication-panel"),
    ("plans.css", ".publication-kind"),
    ("plans.css", ".template-actions button:last-child"),
]


@pytest.fixture(scope="module")
def publication_styles(tmp_path_factory):
    edits = []
    for width, (file, selector) in enumerate(RULES, 3):
        start = selector + " {"
        edits.append((file, start, start + f" outline: {width}px dotted magenta;"))
    return build_probes(tmp_path_factory, edits)


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [390, 1280])
async def test_publication_propagation(
    browser, browser_app, theme, width, monkeypatch, publication_styles
):
    base = browser_app["base_url"]
    author = await signed_in_page(browser, browser_app, width)
    reader = await browser.new_page(viewport={"width": width, "height": 844})
    await sign_in_locally(reader, base)
    for page in [author, reader]:
        page.set_default_timeout(5000)
        await page.add_init_script(f"localStorage.setItem('theme','{theme}')")
    sources = await prepare(author, base)

    async def compare(journey, edited=False):
        records = []

        async def check(
            page, expected, *, fields=0, rows=0, grids=0, panels=0, kinds=0, templates=0
        ):
            await expect(page.locator("html")).to_have_css("color-scheme", theme)
            await page.evaluate("document.fonts.ready")
            text = await page.locator("main").inner_text()
            actual = re.findall("★([a-z]+)", text.lower())
            assert sorted(actual) == (sorted(expected.split()) if edited else []), (
                page.url,
                expected,
                actual,
                text[:600],
            )
            controls = await page.locator('nav[aria-label="Main"]').evaluate("""nav => {
                const {font, color,backgroundColor}=getComputedStyle(nav)
                return [nav.innerText,font,color,backgroundColor,nav.offsetWidth,nav.offsetHeight]
            }""")
            counts = (fields, rows, grids, panels, kinds, templates)
            for index, ((_, selector), count) in enumerate(
                zip(RULES, counts, strict=True), 3
            ):
                styles = await page.locator(selector + ":visible").evaluate_all("""nodes=>nodes.map(el=>{
                     const {outlineStyle,outlineWidth}=getComputedStyle(el)
                     return [outlineStyle,outlineWidth]
                })""")
                assert len(styles) == count, (page.url, selector, styles, count)
                if edited:
                    assert styles == [["dotted", f"{index}px"]] * len(styles), (
                        page.url,
                        selector,
                        styles,
                    )
                else:
                    assert all(style != "dotted" for style, _ in styles)
            records.append(
                (
                    " ".join(re.sub("★[a-z]+", "", text, flags=re.I).split()),
                    controls,
                )
            )

        await journey(check)
        return records

    async def prove(journey):
        baseline = await compare(journey)
        with monkeypatch.context() as patch:
            patch.setattr(templates, "env", probe())
            pattern = "**/static/styles.css*"
            for page in [author, reader]:
                await page.route(
                    pattern, lambda route: route.fulfill(path=publication_styles)
                )
            assert await compare(journey, True) == baseline
            for page in [author, reader]:
                await page.unroute(pattern)
        assert await compare(journey) == baseline

    personal_program = base + "/programs/" + browser_app["program_id"]

    async def invalid_details(check):
        await author.goto(personal_program + "/publish")
        await author.get_by_label("Public author name").fill(" ")
        await author.get_by_label("Sessions per week").fill("8")
        # Send values that native constraints would normally block.
        await author.get_by_label("Experience").evaluate("""select => {
            select.add(new Option('Unknown', 'unknown', true, true));
            select.form.submit();
        }""")
        errors = author.get_by_role("alert")
        await expect(errors).to_have_count(4)
        ids = await errors.evaluate_all("nodes => nodes.map(node => node.id)")
        assert all(ids) and len(set(ids)) == 4
        assert await errors.evaluate_all("""nodes => nodes.every(node =>
            getComputedStyle(node).color === getComputedStyle(node.parentElement).color
        )""")
        await check(
            author,
            "heading proof author actions feedback feedback feedback feedback",
            fields=1,
            rows=1,
            panels=1,
            grids=1,
            kinds=1,
        )
        await expect(
            author.get_by_role("button", name="Confirm publication")
        ).to_be_enabled()

    await prove(invalid_details)
    await prove(lambda check: reviews(author, *sources, check))
    program, workout, exercise = sources
    await author.goto(program + "/publish")
    await author.get_by_label("Public author name").fill("Swim coach")
    await author.get_by_label("Publish Brook swim").check()
    await press(author, "Preview all publications")
    await author.get_by_label("Strength").check()
    await author.get_by_label("Experience").select_option("beginner")
    await author.get_by_label("Sessions per week").fill("3")
    await submit_once(author, "Confirm publication")
    await author.goto(workout + "/publish")
    await author.get_by_label("Public author name").fill("Swim coach")
    await author.get_by_label("Recommended usage").fill("Gentle start")
    await press(author, "Preview publication")
    await author.locator("input[name=publish_exercise]").check()
    await press(author, "Preview all publications")
    await submit_once(author, "Confirm publication")
    public = {}
    for collection in ("programs", "workouts", "exercises"):
        await author.goto(f"{base}/{collection}/published")
        card = author.get_by_role("link").filter(
            has=author.get_by_role("heading", level=2)
        )
        public[collection] = base + (await card.get_attribute("href")).split("?")[0]
    await reader.goto(public["programs"])
    await press(reader, "Follow Program")
    copy = reader.url
    assert (await author.request.post(program + "/rest", form={"rest_days": "2"})).ok
    await author.goto(program + "/publish")
    await author.get_by_label("Public author name").fill("Swim coach")
    await author.locator("input[name=publish_exercise]").check()
    await press(author, "Preview all publications")
    await submit_once(author, "Confirm update")

    placed = await author.request.post(
        personal_program + "/workouts/copy", form={"source_id": workout.split("/")[-1]}
    )
    assert placed.ok

    async def management(check):
        await author.goto(placed.url + "/review")
        await check(author, "", rows=1)
        await author.get_by_role("link", name="Keep my copy").press("Enter")
        await expect(author).to_have_url(placed.url)
        for kind in ("programs", "workouts"):
            await author.goto(f"{base}/{kind}/published")
            await check(author, "plans withdraw")
            await (
                author.get_by_role("link")
                .filter(has=author.get_by_role("heading", level=2))
                .press("Enter")
            )
            await expect(author.get_by_role("dialog")).to_be_visible()
            await check(
                author,
                "plans withdraw source " + ("rest" if kind == "programs" else "advice"),
            )
            await author.keyboard.press("Escape")
        await author.goto(exercise)
        await check(author, "author withdraw", fields=1)
        await reader.goto(copy)
        await press(reader, "Run again")
        await check(reader, "changes changes changes", rows=1)
        await reader.get_by_role("link", name="Cancel").press("Enter")
        await expect(reader).to_have_url(copy)

    markers = {
        "programs": "rest source changes",
        "workouts": "source advice",
        "exercises": "",
    }

    async def reports(check, received=False):
        for kind, url in public.items():
            exercise_report = kind == "exercises"
            report = (
                "Report Exercise"
                if exercise_report
                else "Report inappropriate " + kind[:-1].title()
            )
            await reader.goto(url)
            if received:
                await expect(reader.get_by_role("status")).to_contain_text("Report")
            else:
                await reader.get_by_text(report, exact=True).press("Enter")
                await expect(reader.get_by_label("Reason")).to_be_visible()
            await check(
                reader,
                markers[kind] + (" feedback" if received else " report"),
                fields=int(not received),
            )
            assert "Personal concern" not in await reader.content()

    async def dialogs(check):
        for kind in public:
            await reader.goto(f"{base}/discover/{kind}?source=community")
            href = public[kind].removeprefix(base)
            card = reader.locator(f'a[href^="{href}"]').first
            await card.press("Enter")
            dialog = reader.get_by_role("dialog")
            await expect(dialog).to_be_visible()
            await dialog.locator("summary").filter(has_text="Report").press("Enter")
            await expect(dialog.get_by_label("Reason")).to_be_visible()
            await check(reader, markers[kind] + " report", fields=1)
            await reader.keyboard.press("Escape")
            await expect(card).to_be_focused()

    await prove(reports)
    await prove(dialogs)
    for kind, url in public.items():
        await reader.goto(url)
        await reader.locator("summary").filter(has_text="Report").press("Enter")
        submit = "Submit private report" if kind == "exercises" else "Submit report"
        await press(reader, submit)
        reason = reader.get_by_label("Reason")
        await expect(reason).to_be_focused()
        await reason.fill("Personal concern")
        await submit_once(reader, submit)
        await expect(reader.get_by_role("status")).to_contain_text("Report")
        public[kind] = reader.url
        if kind == "programs":
            await reader.go_back()
            await reader.locator("summary").filter(has_text="Report").press("Enter")
            await expect(reader.get_by_role("button", name=submit)).to_be_enabled()
        await author.goto(url)
        await expect(author.get_by_role("heading", level=1)).to_be_visible()
        assert "Personal concern" not in await author.content()
        await expect(author.get_by_label("Reason")).to_have_count(0)
    await prove(lambda check: reports(check, True))
    await reader.goto(copy)
    await confirm_program_action(reader, "Complete run")

    async def rejected_adoption(check, withdrawn=False):
        await reader.goto(copy)
        await expect(reader.get_by_role("button", name="Run again")).to_be_visible()
        await reader.evaluate("""() => {
            const form = document.createElement('form');
            form.action = location.pathname + '/restore';
            form.method = 'post';
            form.innerHTML = '<input name="choice" value="adopt"><input name="review" value="expired">';
            document.body.append(form);
            form.submit();
        }""")
        await expect(reader.get_by_role("alert")).to_contain_text(
            "update is unavailable" if withdrawn else "comparison changed"
        )
        await expect(reader.get_by_role("alert")).to_have_css("padding", "16px")
        await check(
            reader,
            "feedback" if withdrawn else "feedback changes changes changes",
            rows=1,
        )
        await reader.get_by_role("link", name="Cancel").press("Enter")
        await expect(reader).to_have_url(copy)

    await prove(management)
    await prove(rejected_adoption)
    assert (
        await author.request.post(personal_program + "/rest", form={"rest_days": "0"})
    ).ok

    async def picker(check):
        for kind, personal in (("programs", personal_program), ("workouts", workout)):
            attr = "program" if kind == "programs" else "template"
            published = public[kind].split("?")[0].split("/")[-1]
            for item in (published, "library-" + personal.split("/")[-1]):
                await author.goto(f"{base}/{kind}/new")
                await press(author, "Use template")
                dialog = author.get_by_role("dialog", name="Use a template")
                if item != published:
                    await dialog.get_by_role(
                        "button", name="Library", exact=True
                    ).press("Enter")
                result = dialog.locator(f'[data-{attr}="{item}"]')
                async with author.expect_response(
                    f"{base}/{kind}/templates/{item}"
                ) as exchange:
                    await result.press("Enter")
                response = await exchange.value
                assert response.ok
                await expect(
                    dialog.get_by_role("button", name="Replace draft")
                ).to_be_visible()
                await check(
                    author,
                    "rest" if kind == "programs" else "source advice",
                    templates=1,
                )
                assert ("★" in await response.text()) == (
                    "★" in await dialog.inner_text()
                )
                await dialog.get_by_role("button", name="Back", exact=True).press(
                    "Enter"
                )
                await expect(result).to_be_visible()

    await prove(picker)
    for url, label in [
        (base + "/programs/published", "Withdraw"),
        (base + "/workouts/published", "Withdraw"),
        (exercise, "Withdraw Exercise"),
    ]:
        await author.goto(url)
        await submit_once(author, label)

    async def withdrawn(check):
        for kind in ("programs", "workouts"):
            await author.goto(f"{base}/{kind}/published")
            await expect(
                author.get_by_role("link", name="Review and republish")
            ).to_be_visible()
            await check(author, "plans")
        await author.goto(exercise)
        await check(author, "author", fields=1)
        await press(author, "Preview publication")
        await check(author, "heading release proof actions", rows=1, panels=1, kinds=1)
        await expect(
            author.get_by_role("button", name="Republish Exercise")
        ).to_be_visible()
        await author.get_by_role("link", name="Cancel").press("Enter")

    await prove(withdrawn)
    await prove(lambda check: rejected_adoption(check, True))

    await author.goto(exercise)
    await press(author, "Preview publication")
    await submit_once(author, "Republish Exercise")
    await expect(author).to_have_url(public["exercises"].split("?")[0])
    await expect(author.get_by_role("heading", level=1)).to_contain_text("Brook swim")


def probe():
    loader = templates.env.loader
    edited = {}
    for path, changes in {
        "components/publication.html": {
            "heading": '<p class="publication-kind">',
            "author": "Public author name",
            "actions": '<div class="publication-actions">',
            "proof": '<input type="hidden" name="preview_digest"',
            "source": "Variation based on",
            "group": "Exercise publications",
            "withdraw": '<form method="post" action="{{ url }}">',
            "plans": '<div class="library-actions">',
            "report": "Private report · Revision",
        },
        "components/forms.html": {
            "feedback": "{{ message }}",
        },
        "components/private_exercises.html": {
            "consent": "Publish together",
            "replace": "Replace Exercises",
            "cancel": '<div class="mt-6">',
        },
        "workouts/_publication.html": {"trail": "{{ breadcrumbs("},
        "workouts/_publication_info.html": {"advice": '<div class="mb-6'},
        "exercises/_release.html": {"release": '<section class="publication-panel">'},
        "programs/_snapshot_rest_days.html": {"rest": "Recommended rest days"},
        "programs/_revision_changes.html": {"changes": '<ul class="revision-changes">'},
    }.items():
        source, _, _ = loader.get_source(templates.env, path)
        for marker, token in changes.items():
            assert source.count(token) == 1, token
            prefix = f"★{marker} "
            if marker == "feedback":
                # Empty live regions stay empty until a message arrives.
                prefix = "{% if message %}★feedback {% endif %}"
            source = source.replace(token, prefix + token)
        edited[path] = source
    return templates.env.overlay(loader=ChoiceLoader([DictLoader(edited), loader]))
