from urllib.parse import urlencode

from fastapi import Request


def matches_search(request: Request, *fields: str | None) -> bool:
    """Search only the fields displayed from the account's scoped results."""
    term = request.query_params.get("search", "").strip().casefold()
    return not term or any(term in field.casefold() for field in fields if field)


def library_search_suffix(request: Request, separator: str = "?") -> str:
    term = request.query_params.get("search")
    return separator + urlencode({"search": term}) if term else ""
