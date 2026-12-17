import re


def compact_html(html: str) -> str:
    """Ignore template line wrapping in markup assertions."""
    return (
        re.sub(r"\s+>", ">", " ".join(html.split()))
        .replace("> ", ">")
        .replace(" <", "<")
    )
