"""Apply disposable changes to shared UI for Chromium."""

import shutil
import subprocess
from pathlib import Path

import pytest
from playwright.async_api import expect

MEASUREMENT_SUFFIX = {"{{ row.display }}": "{{ row.display }}★"}


def build_probe(tmp_path_factory, original, replacement, stylesheet="base.css"):
    return build_probes(tmp_path_factory, [(stylesheet, original, replacement)])


def build_by_source(tmp_path_factory, edits):
    """Build each stylesheet independently so callers cannot mask owner edits."""
    grouped = {}
    for edit in edits:
        grouped.setdefault(edit[0], []).append(edit)
    return {
        sheet: build_probes(tmp_path_factory, group) for sheet, group in grouped.items()
    }


def build_probes(tmp_path_factory, edits):
    """Apply one distinct edit per shared design in one stylesheet."""
    assert len({sheet for sheet, _, _ in edits}) == 1
    root = Path(__file__).resolve().parents[1]
    build = tmp_path_factory.mktemp("probe")
    shutil.copytree(root / "app/frontend", build / "frontend")
    (build / "node_modules").symlink_to(root / "node_modules", target_is_directory=True)
    for stylesheet, original, replacement in edits:
        source = build / "frontend" / stylesheet
        source.write_text(source.read_text().replace(original, replacement, 1))
    subprocess.run(
        [
            build / "node_modules/.bin/tailwindcss",
            "-i",
            "frontend/input_styles.css",
            "-o",
            "probe.css",
        ],
        cwd=build,
        check=True,
    )
    return build / "probe.css"


@pytest.fixture(scope="module", name="rounder_input_dialog")
def input_dialog_probe(tmp_path_factory):
    return build_probe(
        tmp_path_factory,
        ".input-dialog { border-radius: 20px;",
        ".input-dialog { border-radius: 32px;",
        "create.css",
    )


@pytest.fixture(scope="module", name="outlined_credits")
def credit_probe(tmp_path_factory):
    start = ".tile-credit, .preview-credit {"
    return build_probe(
        tmp_path_factory, start, start + " outline: 3px dotted magenta;", "catalog.css"
    )


async def check_credits(scope, edited, *, tile=False, compact=False):
    selector = ".tile-credit" if tile else ".preview-credit"
    styles = await scope.locator(selector + ":visible").evaluate_all(
        "nodes=>nodes.map(node=>getComputedStyle(node).outlineStyle)"
    )
    # List deliberately resets the floating credit pill to inline text.
    assert styles and styles == ["dotted" if edited and not compact else "none"] * len(
        styles
    ), styles


def outlined_class(tmp_path_factory, token):
    if token == "input-field":
        # The adjacent fitted select is a separate comparison control.
        selector = ".input-field, .select-field {"
        return build_probe(
            tmp_path_factory,
            selector,
            ".input-field { outline:3px dotted magenta; }\n" + selector,
        )
    selector = f".{token} {{"
    return build_probe(
        tmp_path_factory, selector, selector + " outline:3px dotted magenta;"
    )


async def check_created_control(page, target, control, stylesheet):
    """Swap a complete build without reloading away the live recovery UI."""

    async def outline(node):
        await node.evaluate(
            "node => Promise.all(node.getAnimations().map(a => a.finished))"
        )
        return await node.evaluate("node => getComputedStyle(node).outline")

    original, unrelated = await outline(target), await outline(control)
    link = page.locator('link[href*="/static/styles.css"]')
    replacement = await page.add_style_tag(content=stylesheet.read_text())
    await link.evaluate("node => node.disabled = true")
    try:
        await expect(target).to_have_css("outline", "rgb(255, 0, 255) dotted 3px")
        assert await outline(control) == unrelated
    finally:
        await link.evaluate("node => node.disabled = false")
        await replacement.evaluate("node => node.remove()")
    await expect(target).to_have_css("outline", original)
    assert await outline(control) == unrelated
