import json
import os
import subprocess
import sys
from pathlib import Path


def test_desktop_chart_mismatch_retains_metric_history(tmp_path):
    """Stop one change before HTMX sees it and inspect the failed journey's files."""
    (tmp_path / "hold_chart.py").write_text("""
import pytest
from playwright.async_api import BrowserContext


@pytest.fixture(autouse=True)
def hold_chart(monkeypatch):
    new_page = BrowserContext.new_page

    async def open_page(context):
        page = await new_page(context)
        await page.add_init_script('''
            document.addEventListener("change", event => {
                if (event.target.name === "metric") event.stopPropagation();
            }, true);
        ''')
        return page

    monkeypatch.setattr(BrowserContext, "new_page", open_page)
""")
    result, output = run_with_diagnostics(
        tmp_path,
        "hold_chart",
        "e2e/test_cardio_exercise_progress.py::"
        "test_cardio_milestone_across_exercise_overview_and_finished_session[desktop]",
    )
    assert result.returncode == 1 and "Duration chart" in result.stdout, result.stdout
    (artifact,) = output.glob("browser[0-9]*/diagnostics/*-chart.json")
    report = json.loads(artifact.read_text())
    assert report["viewport"] == {"width": 1280, "height": 844}
    assert report["selected"] == report["requested"] == "duration"
    assert report["rendered"] == "pace"
    assert report["htmx"] == "processed"
    # Picking an exercise replaces the form once before the deliberately blocked metric change.
    events = report["events"]
    assert events.count("form-processed") == 2
    assert events.count("beforeRequest") == events.count("afterSwap") == 1
    assert events[-1] == "change:duration"
    assert "Pool Swim" not in artifact.read_text()


def test_only_failed_teardown_keeps_screenshot_diagnostics(tmp_path):
    (tmp_path / "fail_teardown.py").write_text("""
import pytest


@pytest.fixture(autouse=True)
def fail_dark_teardown(request):
    yield
    if request.node.name.endswith("[390-dark]"):
        pytest.fail("deliberate teardown failure")
""")
    case = "e2e/test_ui_regressions.py::test_ui_screenshots"
    result, output = run_with_diagnostics(
        tmp_path, "fail_teardown", f"{case}[390-light]", f"{case}[390-dark]"
    )
    assert result.returncode == 1 and "2 passed, 1 error" in result.stdout, (
        result.stdout
    )
    assert "deliberate teardown failure" in result.stdout
    (folder,) = output.glob("browser[0-9]*/diagnostics")
    assert (folder / "test.txt").read_text() == f"{case}[390-dark]"
    assert list(folder.glob("*-chart.json"))
    assert list(folder.glob("*.png"))
    assert list(folder.glob("*.zip"))


def run_with_diagnostics(tmp_path, plugin, *cases):
    output = tmp_path / "artifacts"
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "-p",
            plugin,
            f"--basetemp={output}",
            *cases,
        ],
        env={
            **os.environ,
            "PYTHONPATH": str(tmp_path),
            "PYTEST_ADDOPTS": "",
            "UPDATE_UI_SCREENSHOTS": "0",
            "CHANFLEX_BROWSER_DIAGNOSTICS": "1",
        },
        cwd=Path(__file__).resolve().parents[1],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        timeout=90,
    )
    return result, output
