"""Check the component inventory against the working tree and a Git base."""

import argparse
import contextlib
import io
import re
import subprocess
import sys
import tarfile
import tomllib
from collections import defaultdict
from pathlib import Path

import ui_index
import ui_registry
import ui_ownership

FRONTEND = Path("app/frontend")
REGISTRY = Path("docs/ui.toml")


def base_sources(base):
    data = subprocess.check_output(
        ["git", "archive", base, str(REGISTRY), str(FRONTEND)]
    )
    with tarfile.open(fileobj=io.BytesIO(data)) as archive:
        registry = tomllib.load(archive.extractfile(str(REGISTRY)))
        files = {
            path: archive.extractfile(str(FRONTEND / path)).read().decode().splitlines()
            for path in registry["ledger"]
        }
    return registry, files


EXCLUDED = {
    "static/styles.css",
    "static/vendor/htmx-2.0.4.min.js",
    "static/vendor/sortable-1.15.2.min.js",
}


def authored_files():
    for path in Path("app").rglob("*"):
        if path.suffix == ".py":
            for number, line in enumerate(path.read_text().splitlines(), 1):
                if re.search(r"<[a-zA-Z][\w:-]*(?:\s|/?>)|\bHTMLResponse\s*\(", line):
                    sys.exit(f"{path}:{number}: move UI into a registered template.")
        elif path.suffix.lower() in {
            ".html",
            ".js",
            ".css",
            ".mjs",
            ".jinja",
            ".jinja2",
            ".j2",
        }:
            if not path.is_relative_to(FRONTEND):
                sys.exit(f"{path}: move UI under {FRONTEND} and register it.")
            name = path.relative_to(FRONTEND).as_posix()
            if name not in EXCLUDED:
                yield name, path.read_text().splitlines()


def ranges(registry, files):
    for path, regions in registry["ledger"].items():
        expected = 1
        if path not in files:
            sys.exit(f"{path}: remove dangling ledger entry.")
        for span, label in regions.items():
            first, last = map(int, span.split("-"))
            if first != expected or last < first or last > len(files[path]):
                sys.exit(
                    f"{path}:{expected}: correct the ledger span {span} and register each line once."
                )
            expected = last + 1
            yield path, first, label, files[path][first - 1 : last]

        if expected <= len(files[path]):
            sys.exit(f"{path}:{expected}: register uncovered source in {REGISTRY}.")


def frozen_labels(previous, registry):
    """Keep the original source identity when an issue leaves the rollout."""
    prior = previous.get("provenance", {})
    current = registry.get("provenance", {})
    active = {
        label
        for spans in registry["ledger"].values()
        for label in spans.values()
        if label.startswith("#")
    }
    retired = previous["rollout"].keys() - registry["rollout"].keys()
    if current.keys() - active or len(set(current.values())) != len(current):
        raise ValueError("remove stale or duplicate migration provenance")
    for label in active:
        if label in prior:
            if current.get(label) != prior[label]:
                raise ValueError(f"{label}: preserve migration provenance")
        elif label in current:
            source = current[label]
            issue = label.split()[0][1:]
            if (
                source.split()[0][1:] not in retired
                or issue not in previous["rollout"]
                or issue not in registry["rollout"]
                or not re.fullmatch(r"#\d+ \S.*", label)
            ):
                raise ValueError(f"{label}: reassign only retired migration work")
            yield label, source
        if label.split()[0][1:] in retired:
            raise ValueError(f"{label}: register remaining work before retiring issue")


def validate(base):
    previous, original = base_sources(base)
    registry = tomllib.loads(REGISTRY.read_text())
    files = dict(authored_files())
    for path in files.keys() - registry["ledger"].keys():
        sys.exit(f"{path}: register this source in {REGISTRY}.")
    original_regions = list(ranges(previous, original))
    # Consume each old range at most once, in source order. Retirements
    # may remove whole lines anywhere inside it.
    legacy = defaultdict(list)
    for path, _, label, lines in original_regions:
        if label.startswith("#"):
            legacy[path].append((label, lines))
    reassigned = dict(frozen_labels(previous, registry))
    # A registered call can replace the middle of a range. Only the
    # untouched suffix of that same range can follow the new owner.
    continuation = {}
    owners = {}
    for path, first, label, lines in ranges(registry, files):
        if label.startswith("#"):
            frozen = reassigned.get(label, label)
            if path in continuation:
                end, old_label, suffix = continuation.pop(path)
                # Require at least one retired line between the two pieces.
                if first > end and old_label == frozen and len(suffix) > 1:
                    legacy[path].insert(0, (old_label, suffix[1:]))
            while legacy[path]:
                old_label, original_lines = legacy[path].pop(0)
                remaining = iter(original_lines)
                if old_label == frozen and all(line in remaining for line in lines):
                    continuation[path] = (first + len(lines), frozen, list(remaining))
                    break
            else:
                raise ValueError(
                    f"{path}:{first}: changed migration exception {label}. Reuse or register an owner."
                )
        elif label.startswith("@"):
            for number in range(first, first + len(lines)):
                owners[path, number] = label[1:]
        else:
            raise ValueError(f"{path}:{first}: register a component ID")
    ui_registry.registrations(registry, files, owners, ui_index.template_references())
    if any("gallery" in entry for entry in registry["component"].values()):
        result = subprocess.run(
            ["uv", "run", "--locked", "python", "scripts/gallery.py", "--check"]
        )
        if result.returncode:
            sys.exit("Fix the gallery examples before regenerating the index.")
    ui_ownership.check_deprecated(previous, original, registry, files)
    ui_ownership.validate_regions(
        registry, files, ranges(registry, files), original_regions
    )
    with contextlib.redirect_stdout(io.StringIO()) as output:
        ui_index.main()
    if (
        not Path("docs/ui.md").exists()
        or Path("docs/ui.md").read_bytes() != output.getvalue().encode()
    ):
        sys.exit("Stale docs/ui.md. Run python3 scripts/ui_index.py > docs/ui.md")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default="HEAD")
    try:
        validate(parser.parse_args().base)
    except (ValueError, KeyError, TypeError, AttributeError, OSError) as exc:
        sys.exit(f"Fix {REGISTRY}: {exc}")
