"""Rebuild one shared style rule in a disposable copy for Chromium."""

import shutil
import subprocess
from pathlib import Path

import pytest


def build_probe(tmp_path_factory, original, replacement, stylesheet="base.css"):
    root = Path(__file__).resolve().parents[1]
    build = tmp_path_factory.mktemp("probe")
    shutil.copytree(root / "app/frontend", build / "frontend")
    (build / "node_modules").symlink_to(root / "node_modules", target_is_directory=True)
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
