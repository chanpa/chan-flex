import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def generate():
    return subprocess.check_output(
        [sys.executable, "scripts/ui_index.py"], cwd=ROOT, text=True
    )


def test_find_primary_action():
    index = generate()
    action = index.split("### primary-action")[1].split("\n###")[0]
    assert "primary action" in action
    assert ".btn-primary" in action
    assert "base.css#L153" in action
    assert "home/landing.html" in action
    assert "disabled" in action
    assert "test_ui_screenshots" in action


def test_find_shared_empty_state_and_picker_row():
    index = generate()
    empty = index.split("### library-empty")[1].split("\n###")[0]
    assert "empty state" in empty and "empty_library" in empty
    assert "programs/list.html" in empty and "exercises/collection.html" in empty
    row = index.split("### picker-row")[1].split("\n###")[0]
    assert "search-and-select" in row and "draft-picker.js#L" in row
    assert "program-draft.js" in row and "workout-draft.js" in row
    assert "Retry" in row and "aria-pressed" in row


def test_find_scalar_dialog_and_boundaries():
    index = generate()
    dialogs = index.split("## One-line input dialog")[1].split("\n## ")[0]
    for term in (
        "Recovery",
        "Save rest days",
        "programs/_preferences.html",
        "#427",
        "Equipment setup",
        "Dashboard",
        "Current",
        "Defer to a date",
        "search-and-select",
        "multiline",
        "confirmation",
        "multi-field",
    ):
        assert term in dialogs


def test_reconcile_frontend_sources():
    import re

    inventory = generate().split("## Source ledger")[-1]
    frontend = ROOT / "app/frontend"
    for pattern in ("templates/**/*.html", "*.css", "static/*.js"):
        for path in frontend.glob(pattern):
            name = path.relative_to(frontend).as_posix()
            ranges = re.findall(
                re.escape(f"../app/frontend/{name}#L") + r"(\d+)-L(\d+)\)", inventory
            )
            lines = [
                i for start, end in ranges for i in range(int(start), int(end) + 1)
            ]
            assert lines == list(range(1, len(path.read_text().splitlines()) + 1)), name
            if "{% extends " in path.read_text() and path.suffix == ".html":
                assert len(ranges) > 1, name


def test_migration_totals_and_duplicates():
    import tomllib
    from collections import Counter

    registry = tomllib.loads((ROOT / "docs/ui.toml").read_text())
    gaps = Counter(
        label.split()[0]
        for regions in registry["ledger"].values()
        for label in regions.values()
        if label.startswith("#")
    )
    index = generate()
    for issue, count in gaps.items():
        assert f"| {issue} | {count} |" in index
    assert "programs/new.html" in index and "workouts/new.html" in index
    assert "draft-empty" in index and "#426" in index


def test_reproduce_component_index():
    first = generate()
    assert first == generate()
    assert first == (ROOT / "docs/ui.md").read_text()


def test_follow_response_paths():
    index = generate()
    for template, handler in (
        ("progress/_workouts.html", "routes/progress.py"),
        ("exercises/_selected.html", "routes/exercises.py"),
        ("error.html", "application.py"),
        ("sessions/start_conflict.html", "routes/sessions.py"),
    ):
        entry = index.split(f"### `templates/{template}`")[1].split("\n###")[0]
        assert handler in entry


def test_find_program_specific_preview():
    preview = generate().split("### rest-preview")[1].split("\n##")[0]
    assert "program-detail.js" in preview and "programs/_preferences.html" in preview
    assert "Return" in preview and "invalid" in preview
