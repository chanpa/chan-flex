"""Check the per-story evidence files and render a local Markdown table."""

import argparse
import ast
import re
from collections import Counter
from pathlib import Path, PurePosixPath

DOCS = Path(__file__).resolve().parents[1] / "docs"
STORY = re.compile(r"^\|\s*([A-Z][A-Z0-9_]*-\d+)\s*\|", re.M)
COLUMNS = ("Current browser evidence", "Other evidence and remaining checks")
# Skip the whole rehearsal link. Check labels on other web links.
EXTERNAL_LINK = re.compile(
    r"\[[^\[\]]*\]\((?:(?:\.\./)*|https?://[^)\s?#]+/)rehearsals/[^)\n]*\)"
    r"|\]\(https?://[^)\n]*\)"
)
LINKED_SUITE = re.compile(r"\]\(\.\./\.\./(e2e|tests)/")
# Keep ./, ../ and empty segments so a wrong path cannot match a short filename.
REFERENCE = re.compile(
    r"(?<!\w)(?:[\w-]+(?:[./]|::)|\.{0,2}/)*test_\w+(?:(?:::|\.)\w+)*\b"
)


def test_names(body, prefix=""):
    for node in body:
        if isinstance(node, ast.ClassDef) and node.name.startswith("Test"):
            yield from test_names(node.body, f"{prefix}{node.name}.")
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if node.name.startswith("test_"):
                yield prefix + node.name


def test_references(folder):
    for path in folder.rglob("test_*.py"):
        relative = path.relative_to(folder.parent)
        module = ".".join(relative.with_suffix("").parts)
        yield module
        yield relative.as_posix()
        yield path.name
        for name in test_names(ast.parse(path.read_text()).body):
            node = name.replace(".", "::")
            yield name.split(".")[-1]
            yield f"{module}.{name}"
            yield f"{path.stem}.{name}"
            yield f"{relative.as_posix()}::{node}"
            yield f"{path.name}::{node}"


def check_browser_evidence(story, evidence, browser, other):
    citations = EXTERNAL_LINK.sub(" ", evidence)
    # Only Markdown destinations are relative to docs/coverage/.
    citations = LINKED_SUITE.sub(r" \1/", citations)
    for reference in REFERENCE.findall(citations):
        # Collapse ./ and // but never turn ./test_file.py into a short name.
        path = PurePosixPath(reference).as_posix()
        key = path if "/" in path else reference
        if browser[key] > 1 or (key in browser and key in other):
            raise ValueError(
                f"{story}: {reference} is ambiguous, qualify with path::test"
            )
        if key in browser:
            continue
        if key in other:
            raise ValueError(f"{story}: move {reference} to {COLUMNS[1]}")
        raise ValueError(
            f"{story}: no match for {reference} in e2e/. Check the path and test name."
        )


def render(docs=DOCS):
    ids = STORY.findall((docs / "product-spec.md").read_text())
    if not ids or len(ids) != len(set(ids)):
        raise ValueError("Missing or duplicate product story IDs")
    files = {path.stem: path for path in (docs / "coverage").glob("*.md")}
    if set(ids) != files.keys():
        raise ValueError(
            f"Missing coverage: {sorted(set(ids) - files.keys())}. Unknown stories: {sorted(files.keys() - set(ids))}"
        )
    other = set(test_references(docs.parent / "tests"))
    browser = Counter(test_references(docs.parent / "e2e"))
    rows = ["| Story | " + " | ".join(COLUMNS) + " |", "|---|---|---|"]
    for key in ids:
        title, *sections = files[key].read_text().strip().split("\n## ")
        if title.strip() != f"# {key}" or len(sections) != 2:
            raise ValueError(f"Check headings in {files[key]}")
        cells = []
        for label, section in zip(COLUMNS, sections):
            heading, _, evidence = section.partition("\n")
            if heading != label or not evidence.strip():
                raise ValueError(f"Missing {label} in {files[key]}")
            if label == COLUMNS[0]:
                check_browser_evidence(key, evidence, browser, other)
            cell = "<br>".join(evidence.strip().splitlines()).replace("|", r"\|")
            cells.append(cell.replace("](../", "]("))
        rows.append(f"| [{key}](coverage/{key}.md) | " + " | ".join(cells) + " |")
    return "\n".join(rows) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    try:
        table = render()
    except ValueError as exc:
        parser.error(str(exc))
    if not args.check:
        (DOCS / "story-coverage.generated.md").write_text(table)
