import re
from html import unescape
from urllib.parse import parse_qs, urlsplit


def link_query(href: str) -> dict[str, list[str]]:
    """Read query parameters from an HTML-escaped href."""
    return parse_qs(urlsplit(unescape(href)).query)


def selection_id(html: str, occurrence_id: str) -> str:
    return re.search(
        rf'id="exercise-{occurrence_id}"[^>]*data-selection-id="([^"]+)"', html
    )[1]


def compact_html(html: str) -> str:
    """Ignore template line wrapping in markup assertions."""
    return (
        re.sub(r"\s+>", ">", " ".join(html.split()))
        .replace("> ", ">")
        .replace(" <", "<")
    )


def exercise_text(html):
    """Read exercise names, targets and notes across inline and grouped layouts."""
    html = re.sub(r"<p[^>]*>\s*Required equipment[^<]*</p>", "", html)
    return " ".join(re.sub(r"<[^>]*>|·", " ", html).split())


def publication_changes(preview: str, review: str) -> list[str]:
    """Read the follower's published changes and require both screens to agree."""
    section = preview.split('aria-label="Publication changes"')[1].split("</section>")[
        0
    ]
    published = review.split("Published changes since revision")[1].split(
        "Your private edits"
    )[0]
    lines = re.findall(r"<li>(.*?)</li>", compact_html(section))
    assert lines == re.findall(r"<li>(.*?)</li>", compact_html(published))
    return lines
