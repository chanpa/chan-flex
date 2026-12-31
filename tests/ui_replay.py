"""Opt-in Chromium rehearsal against real responses from the HTTP journeys."""

import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import pytest
from jinja2 import ChoiceLoader, DictLoader
from jinja2.runtime import Context, Macro
from playwright.sync_api import sync_playwright

from app.frontend import templates
from e2e.ui_probe import outlined_class

CLASSES = {
    "primary-action": "btn-primary",
    "secondary-action": "btn-ghost",
    "surfaces": "panel",
    "typography": "display",
    "field-label": "field-label",
    "input-field": "input-field",
}
ALIASES = {"checkbox_option": "checkbox", "confirm_action": "confirmation"}
OWNERS = {
    "select-field": ("components/forms.html", ("<select\n",)),
    "select-form": (
        "components/forms.html",
        ('<form method="post" action="{{ destination }}"',),
    ),
    "entry-field": ("components/forms.html", ('<label for="{{ name }}">',)),
    "choice-group": ("components/forms.html", ('<fieldset class="draft-role">',)),
    "checkbox": ("components/ui.html", ('<label\n        class="checkbox-option"',)),
    "sheet-heading": ("components/choice_sheet.html", ("<h2 data-sheet-title",)),
    "confirmation": ("components/choice_sheet.html", ('<dialog\n        class="{{',)),
    "theme-switch": (
        "_account.html",
        ('<button\n        type="button"\n        data-theme-action',),
    ),
    "action": ("components/forms.html", ("<a\n", "<button\n")),
    "feedback": ("components/forms.html", ("<span\n        {% if kind",)),
    "icon": ("components/icon.html", ("<svg\n",)),
}
MARK = ' style="outline:3px dotted magenta"'


def indexed():
    index = Path("docs/ui.md").read_text()
    for owner in [*OWNERS, *CLASSES]:
        calls = (
            index.split(f"### {owner}\n")[1].split("**Consumers** ")[1].splitlines()[0]
        )
        for location in re.findall(r"\[(.*?)\]", calls):
            yield owner, location


def edited(env, owner):
    path, tags = OWNERS[owner]
    source, _, _ = env.loader.get_source(env, path)
    for tag in tags:
        assert source.count(tag) == 1, (path, tag)
        source = source.replace(
            tag, re.sub(r"^<\w+", lambda match: match[0] + MARK, tag)
        )
    return env.overlay(loader=ChoiceLoader([DictLoader({path: source}), env.loader]))


SITE = re.compile(r" probe-site-(\d+)")


def class_sites(env, sites):
    # A separate census render follows branches (including ternaries) and
    # includes. Only the original unmarked response goes to the CSS probe.
    sources = {}
    for number, (owner, site) in enumerate(sites):
        path, line = site.split(":")
        if path not in sources:
            sources[path] = env.loader.get_source(env, path)[0].splitlines(True)
        lines = sources[path]
        index = int(line) - 1
        token = CLASSES[owner]
        assert lines[index].count(token) == 1, site
        lines[index] = lines[index].replace(token, f"{token} probe-site-{number}")
    loader = DictLoader({path: "".join(lines) for path, lines in sources.items()})
    return env.overlay(loader=ChoiceLoader([loader, env.loader]))


@pytest.fixture(scope="session", autouse=True)
def collect(request, tmp_path_factory):
    pending = set(indexed())
    expected = Counter(owner for owner, _ in pending)
    assert expected == {
        "icon": 374,
        "action": 24,
        "feedback": 61,
        "theme-switch": 3,
        "primary-action": 64,
        "secondary-action": 93,
        "surfaces": 58,
        "typography": 45,
        "field-label": 9,
        "input-field": 66,
        "select-field": 4,
        "select-form": 1,
        "entry-field": 6,
        "choice-group": 2,
        "checkbox": 5,
        "sheet-heading": 12,
        "confirmation": 8,
    }, "Reconcile changes against docs/ui-verification.md"
    live = {
        ("input-field", "static/workout-draft.js:123"): "test_shared_field_spacing",
        ("input-field", "static/workout-draft.js:179"): "test_shared_field_spacing",
        (
            "secondary-action",
            "static/cardio-timers.js:248",
        ): "test_finish_refresh_after_another_tab_times_a_different_option",
        ("surfaces", "static/session-dialogs.js:159"): "test_finished_report",
    }
    assert live.keys() <= pending
    pending.difference_update(live)
    seen = set()
    real = templates.TemplateResponse
    env = templates.env
    variants = {owner: edited(env, owner) for owner in OWNERS}
    sites_by_id = sorted(
        (owner, site)
        for owner, site in pending
        if owner in CLASSES and ".html:" in site
    )
    census = class_sites(env, sites_by_id)
    calls = defaultdict(list)
    samples = []

    class Trace(Context):
        # Record the index location only. The browser proof uses uninstrumented
        # response markup and separate edits, never a modified caller.
        def call(self, obj, *args, **kwargs):
            owner = (
                ALIASES.get(obj.name, obj.name.replace("_", "-"))
                if isinstance(obj, Macro)
                else None
            )
            if owner in OWNERS:
                frame = sys._getframe(1)
                source = frame.f_globals["__jinja_template__"]
                line = source.get_corresponding_lineno(frame.f_lineno)
                calls[owner].append(f"{source.name}:{line}")
            return super().call(obj, *args, **kwargs)

    def capture(*args, **kwargs):
        calls.clear()
        response = real(*args, **kwargs)
        name = response.template.name
        original = response.body.decode()
        marked = census.get_template(name).render(response.context)
        assert SITE.sub("", marked) == original, name
        for match in SITE.findall(marked):
            owner, site = sites_by_id[int(match)]
            calls[owner].append(site)
        for owner, sites in calls.items():
            paths = {(name, owner, site) for site in sites}
            if paths <= seen:
                continue
            change = restored = original
            if owner in OWNERS:
                change = variants[owner].get_template(name).render(response.context)
                restored = env.get_template(name).render(response.context)
                assert change.count(MARK) == len(sites), (
                    name,
                    sites,
                    change.count(MARK),
                )
                assert original == change.replace(MARK, "") == restored
            samples.append((name, owner, original, change, restored, len(sites)))
            seen.update(paths)
            pending.difference_update((owner, site) for site in sites)
        return response

    with pytest.MonkeyPatch.context() as patch:
        traced = env.overlay()
        traced.context_class = Trace
        patch.setattr(templates, "env", traced)
        patch.setattr(templates, "TemplateResponse", capture)
        yield
    assert not pending, "\n".join(map(str, sorted(pending)))
    compare(samples, tmp_path_factory)
    terminal = request.config.pluginmanager.getplugin("terminalreporter")
    if terminal:
        terminal.write_line(
            f"Replayed {len(samples)} responses for {len(seen)} consumer paths at both widths and themes"
        )
        for owner, count in expected.items():
            separate = sum(key == owner for key, _ in live)
            terminal.write_line(
                f"{owner}: {count - separate} lines replayed, {separate} assigned to live Chromium"
            )
        for (owner, site), test in live.items():
            terminal.write_line(f"{owner} {site} requires {test}")


OBSERVE = """({html,theme,token,edit}) => {
    for (const style of document.head.querySelectorAll("style"))
        style.disabled = style.id !== edit;
    const doc = new DOMParser().parseFromString(html, "text/html");
    document.documentElement.classList.toggle("light",theme==="light");
    document.body.replaceWith(document.adoptNode(doc.body));
    function nodes(root) {
        const all = [...root.querySelectorAll("*")];
        for (const template of root.querySelectorAll("template")) {
            if (token) {
                const host = document.createElement("div");
                host.hidden = true;
                host.append(template.content.cloneNode(true));
                document.body.append(host);
                all.push(...nodes(host));
            } else {
                all.push(...nodes(template.content));
            }
        }
        return all;
    }
    const items = nodes(document.body);
    const subject = items.map((node,index) => (token ? node.classList.contains(token) : node.style?.outlineColor === "magenta") ? index : -1)
        .filter(index => index !== -1);
    const styles = items.map(node => {
        const style = getComputedStyle(node);
        // Template contents have no computed style until cloned.
        return node.isConnected ? style.outline : node.style?.outline;
    });
    const control = document.querySelector(".skip-content,h1,h2,main") || document.body;
    const css = getComputedStyle(control);
    return {subject,styles,control:[control.tagName,css.font,css.color,css.backgroundColor],
        scheme:getComputedStyle(document.documentElement).colorScheme};
}"""


def compare(samples, tmp_path_factory):
    css = Path("app/frontend/static/styles.css").read_text()
    sheets = {
        owner: outlined_class(tmp_path_factory, token).read_text()
        for owner, token in CLASSES.items()
    }
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(java_script_enabled=False)
        page.route("**/*", lambda route: route.abort())
        page.evaluate(
            """sheets => {
                for (const [id, css] of Object.entries(sheets)) {
                    const style = document.head.appendChild(document.createElement("style"));
                    style.id = id;
                    style.textContent = css;
                }
            }""",
            {"original": css, **sheets},
        )
        for width in (390, 1280):
            page.set_viewport_size({"width": width, "height": 844})
            for theme in ("light", "dark"):
                for name, owner, original, changed, restored, count in samples:
                    token = CLASSES.get(owner)
                    before, after, back = [
                        page.evaluate(
                            OBSERVE,
                            dict(
                                html=html,
                                theme=theme,
                                token=token,
                                edit=owner if token and phase == 1 else "original",
                            ),
                        )
                        for phase, html in enumerate((original, changed, restored))
                    ]
                    assert before == back, (name, owner)
                    assert before["subject"] == (after["subject"] if token else []), (
                        name,
                        owner,
                    )
                    assert before["scheme"] == after["scheme"] == theme
                    assert before["control"] == after["control"]
                    targets = after["subject"]
                    assert len(targets) == count, (
                        name,
                        owner,
                        len(targets),
                        count,
                    )
                    for index, (old, new) in enumerate(
                        zip(before["styles"], after["styles"], strict=True)
                    ):
                        if index in targets:
                            assert new != old and "dotted" in new and "3px" in new, (
                                name,
                                owner,
                                index,
                                new,
                            )
                        else:
                            assert old == new, (name, owner, index, old, new)
        browser.close()
