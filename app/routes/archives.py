from fastapi import Request
from fastapi.responses import RedirectResponse


def archive_redirect(
    request: Request, path: str, flag: str = "archived"
) -> RedirectResponse:
    """Keep filters and pagination from bookmarked archive URLs."""
    query = request.url.remove_query_params(flag).query
    return RedirectResponse(path + (f"?{query}" if query else ""), status_code=308)
