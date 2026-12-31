"""Opt-in Chromium rehearsal against real responses from the HTTP journeys."""

import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from jinja2 import ChoiceLoader, DictLoader
from jinja2.runtime import Context, Macro
from playwright.sync_api import sync_playwright
import pytest

from app.frontend import templates

OWNERS = {
    "action": ("components/forms.html", ("<a\n", "<button\n")),
    "feedback": ("components/forms.html", ("<span\n        {% if kind",)),
    "icon": ("components/icon.html", ("<svg\n",)),
}
MARK = ' style="outline:3px dotted magenta"'


def indexed():
    index = Path("docs/ui.md").read_text()
    for owner in OWNERS:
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
        source = source.replace(tag, tag.replace("\n", MARK + "\n", 1))
    return env.overlay(loader=ChoiceLoader([DictLoader({path: source}), env.loader]))


@pytest.fixture(scope="session", autouse=True)
def collect(request):
    pending = set(indexed())
    expected = Counter(owner for owner, _ in pending)
    assert expected == {"icon": 374, "action": 24, "feedback": 61}, (
        "Reconcile changes against docs/ui-verification.md"
    )
    seen = set()
    real = templates.TemplateResponse
    env = templates.env
    variants = {owner: edited(env, owner) for owner in OWNERS}
    calls = defaultdict(list)
    samples = []

    class Trace(Context):
        # Record the index location only. The browser proof uses uninstrumented
        # response markup and separate edits, never a modified caller.
        def call(self, obj, *args, **kwargs):
            if isinstance(obj, Macro) and obj.name in OWNERS:
                frame = sys._getframe(1)
                source = frame.f_globals["__jinja_template__"]
                line = source.get_corresponding_lineno(frame.f_lineno)
                calls[obj.name].append(f"{source.name}:{line}")
            return super().call(obj, *args, **kwargs)

    def capture(*args, **kwargs):
        calls.clear()
        response = real(*args, **kwargs)
        for owner, sites in calls.items():
            name = response.template.name
            paths = {(name, owner, site) for site in sites}
            if paths <= seen:
                continue
            original = response.body.decode()
            change = variants[owner].get_template(name).render(response.context)
            restored = env.get_template(name).render(response.context)
            assert change.count(MARK) == len(sites), (name, sites, change.count(MARK))
            assert original == change.replace(MARK, "") == restored
            samples.append((name, owner, original, change, restored))
            seen.update(paths)
            pending.difference_update((owner, site) for site in sites)
        return response

    with pytest.MonkeyPatch.context() as patch:
        traced = env.overlay()
        traced.context_class = Trace
        patch.setattr(templates, "env", traced)
        patch.setattr(templates, "TemplateResponse", capture)
        yield
    assert not pending, sorted(pending)
    compare(samples)
    terminal = request.config.pluginmanager.getplugin("terminalreporter")
    if terminal:
        terminal.write_line(
            f"Replayed {len(samples)} responses for {len(seen)} consumer paths at both widths and themes"
        )
        for owner, count in expected.items():
            terminal.write_line(f"{owner}: {count} indexed lines reached")


OBSERVE = """({html,theme}) => {
    const doc = new DOMParser().parseFromString(html, "text/html");
    document.documentElement.classList.toggle("light",theme==="light");
    document.body.replaceWith(document.adoptNode(doc.body));
    function nodes(root) {
        const all = [...root.querySelectorAll("*")];
        for (const template of root.querySelectorAll("template"))
            all.push(...nodes(template.content));
        return all;
    }
    const items = nodes(document.body);
    const subject = items.map((node,index) => node.style?.outlineColor === "magenta" ? index : -1)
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


def compare(samples):
    css = Path("app/frontend/static/styles.css").read_text()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(java_script_enabled=False)
        page.route("**/*", lambda route: route.abort())
        page.evaluate(
            'css => {document.head.appendChild(document.createElement("style")).textContent=css}',
            css,
        )
        for width in (390, 1280):
            page.set_viewport_size({"width": width, "height": 844})
            for theme in ("light", "dark"):
                for name, owner, original, changed, restored in samples:
                    before, after, back = [
                        page.evaluate(OBSERVE, dict(html=html, theme=theme))
                        for html in (original, changed, restored)
                    ]
                    assert before == back and not before["subject"], (name, owner)
                    assert before["scheme"] == after["scheme"] == theme
                    assert before["control"] == after["control"]
                    targets = after["subject"]
                    assert len(targets) == changed.count(MARK), (
                        name,
                        owner,
                        len(targets),
                        changed.count(MARK),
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
