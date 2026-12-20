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
    output = tmp_path / "artifacts"
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "-p",
            "hold_chart",
            f"--basetemp={output}",
            "e2e/test_cardio_exercise_progress.py::"
            "test_cardio_milestone_across_exercise_overview_and_finished_session[desktop]",
        ],
        env={
            **os.environ,
            "PYTHONPATH": str(tmp_path),
            "PYTEST_ADDOPTS": "",
            "CHANFLEX_BROWSER_DIAGNOSTICS": "1",
        },
        cwd=Path(__file__).resolve().parents[1],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        timeout=90,
    )
    assert result.returncode == 1 and "Duration chart" in result.stdout, result.stdout
    (artifact,) = output.glob("browser[0-9]*/diagnostics/*-chart.json")
    report = json.loads(artifact.read_text())
    assert report["viewport"] == {"width": 1280, "height": 844}
    assert report["selected"] == report["requested"] == "duration"
    assert report["rendered"] == "pace"
    assert report["htmx"] == "processed"
    assert report["events"] == ["form-processed", "change:duration"]
    assert "Pool Swim" not in artifact.read_text()
