"""Check the per-story evidence files and render a local Markdown table."""

import argparse
import ast
import re
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / "docs"
STORY = re.compile(r"^\|\s*([A-Z][A-Z0-9_]*-\d+)\s*\|", re.M)
COLUMNS = ("Current browser evidence", "Other evidence and remaining checks")
REFERENCE = re.compile(
    r"\b(?:(?:tests|e2e)[./](?:\w+[./])*)?test_\w+"
    r"(?:\.py)?(?:(?:::|\.)\w+)*\b"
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
        module = ".".join(path.relative_to(folder.parent).with_suffix("").parts)
        yield module
        yield path.stem
        for name in test_names(ast.parse(path.read_text()).body):
            yield name.split(".")[-1]
            yield f"{module}.{name}"
            yield f"{path.stem}.{name}"


def check_browser_evidence(story, evidence, browser, other):
    for reference in REFERENCE.findall(evidence):
        name = reference.replace("/", ".").replace("::", ".").removesuffix(".py")
        name = name.replace(".py.", ".")
        if name in browser and name in other:
            raise ValueError(
                f"{story}: {reference} is ambiguous, qualify with path::test"
            )
        if name in browser:
            continue
        if name in other:
            raise ValueError(f"{story}: move {reference} to {COLUMNS[1]}")
        short_name = name.split(".")[-1]
        if short_name in browser or short_name in other:
            raise ValueError(
                f"{story}: check the path for {reference} or move it to {COLUMNS[1]}"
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
    browser = set(test_references(docs.parent / "e2e"))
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
