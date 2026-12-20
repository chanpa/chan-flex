import re
from datetime import date
from urllib.parse import urlencode


TAB_PATHS = {
    "overview": "/progress",
    "exercises": "/progress/exercises",
    "workouts": "/progress/workouts",
    "programs": "/progress/programs",
}

# These routes take precedence over the corresponding detail routes.
RESERVED_PATHS = {
    "/programs/archived",
    "/workouts/archived",
    "/exercises/archived",
    "/exercises/new",
    "/exercises/search",
    "/programs/discover",
    "/programs/mine",
    "/programs/new",
    "/programs/published",
    "/programs/saved",
}


def resolve_tab(path: str, legacy_tab: str) -> str:
    if path == TAB_PATHS["overview"] and legacy_tab in TAB_PATHS:
        return legacy_tab
    return next((tab for tab, url in TAB_PATHS.items() if url == path), "overview")


def _return_link(value: str | None) -> tuple[str | None, str | None]:
    if (
        not value
        or value in RESERVED_PATHS
        or value.endswith(("/workouts/new", "/workouts/archived"))
    ):
        return None, None
    routes = (
        (r"(?:/discover)?/exercises/[A-Za-z0-9_-]+", "Back to Exercise"),
        (r"/sessions/[A-Za-z0-9_-]+", "Back to Finished Session"),
        (r"(?:/programs/[A-Za-z0-9_-]+)?/workouts/[A-Za-z0-9_-]+", "Back to Workout"),
        (r"/programs/[A-Za-z0-9_-]+", "Back to Program"),
    )
    for pattern, label in routes:
        if re.fullmatch(pattern, value):
            return value, label
    return None, None


class ProgressNavigation:
    """Build links from resolved filters so they also work after a partial update."""

    tabs = TAB_PATHS.keys()

    def __init__(self, tab: str, data: dict, return_to: str | None):
        self.path = TAB_PATHS[tab]
        self.return_to, self.return_label = _return_link(return_to)
        self.filters = {"range": data["range_key"]}
        if data["range_key"] == "custom" and data["start_date"] and data["end_date"]:
            self.filters.update(start=data["start_date"], end=data["end_date"])
        if tab == "overview":
            self.filters["bucket"] = data["bucket"]
        elif tab == "programs" and data["program"]:
            self.filters.update(program_id=data["program"].id, metric=data["metric"])
            if data["run_id"]:
                self.filters["run_id"] = data["run_id"]
        elif tab == "exercises":
            self.filters["q"] = data["query"]
            for key in ("program_id", "workout_id"):
                if data[key]:
                    self.filters[key] = data[key]

    def _url(self, path: str, **params) -> str:
        if self.return_to:
            params["return_to"] = self.return_to
        return path + "?" + urlencode(params, safe="/") if params else path

    def tab_url(self, tab: str) -> str:
        return self._url(TAB_PATHS[tab])

    def period_url(self, start: date, end: date) -> str:
        return self._url(self.path, **self.filters, focus_start=start, focus_end=end)

    def exercise_url(self, exercise_id: str) -> str:
        return self._url(self.path, exercise_id=exercise_id, **self.filters)

    def change_exercise_url(self) -> str:
        return self._url(self.path, q=self.filters["q"])
