import re
from html import unescape
from urllib.parse import parse_qs, urlsplit


def link_query(href: str) -> dict[str, list[str]]:
    """Read query parameters from an HTML-escaped href."""
    return parse_qs(urlsplit(unescape(href)).query)


def compact_html(html: str) -> str:
    """Ignore template line wrapping in markup assertions."""
    return (
        re.sub(r"\s+>", ">", " ".join(html.split()))
        .replace("> ", ">")
        .replace(" <", "<")
    )
