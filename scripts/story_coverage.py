"""Check the per-story evidence files and render a local Markdown table."""

import argparse
import re
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / "docs"
STORY = re.compile(r"^\|\s*([A-Z][A-Z0-9_]*-\d+)\s*\|", re.M)
COLUMNS = ("Current browser evidence", "Other evidence and remaining checks")


def render(docs=DOCS):
    ids = STORY.findall((docs / "product-spec.md").read_text())
    if not ids or len(ids) != len(set(ids)):
        raise ValueError("Missing or duplicate product story IDs")
    files = {path.stem: path for path in (docs / "coverage").glob("*.md")}
    if set(ids) != files.keys():
        raise ValueError(
            f"Missing coverage: {sorted(set(ids) - files.keys())}. Unknown stories: {sorted(files.keys() - set(ids))}"
        )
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
