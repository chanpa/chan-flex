"""Serve synthetic UI examples on loopback, independently of the application."""

import argparse
import socket
import tomllib
from pathlib import Path

import uvicorn
from jinja2 import Environment, FileSystemLoader, StrictUndefined, TemplateError
from starlette.applications import Starlette
from starlette.middleware.cors import CORSMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware
from starlette.responses import HTMLResponse
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles

ROOT = Path(__file__).resolve().parents[1]
FRONTEND = ROOT / "app/frontend"


def render():
    registry = tomllib.loads((ROOT / "docs/ui.toml").read_text())
    templates = Environment(
        loader=FileSystemLoader([FRONTEND / "templates", ROOT / "docs"]),
        autoescape=True,
        undefined=StrictUndefined,
    )
    templates.policies["json.dumps_kwargs"] = {"sort_keys": False}
    examples = {}
    for key, entry in registry["component"].items():
        if "gallery" not in entry:
            continue
        path = f"gallery/{key}.html"
        examples[key] = {}
        for state in entry["gallery"]:
            try:
                html = templates.get_template(path).render(
                    state=state, asset_versions={"draft-picker.js": "local"}
                )
                if not html.strip():
                    raise ValueError("empty example")
                examples[key][state] = html
            except (TemplateError, ValueError, TypeError) as error:
                raise SystemExit(f"Fix docs/{path} ({state}): {error}") from error
    return templates.get_template("gallery.html").render(
        registry=registry, examples=examples
    )


def serve(port, html):
    async def index(request):
        return HTMLResponse(
            html,
            headers={
                "Content-Security-Policy": "default-src 'none'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; "
                "frame-src 'self'; font-src 'self'; img-src 'self'; frame-ancestors 'none'; form-action 'none'; base-uri 'none'"
            },
        )

    app = Starlette(
        routes=[
            Route("/", index),
            Mount("/static", app=StaticFiles(directory=FRONTEND / "static")),
        ]
    )
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1"])
    # The sandbox gives previews an opaque origin, including for font requests.
    app.add_middleware(CORSMiddleware, allow_origins=["null"])
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", port))
        sock.listen()
        print(f"http://127.0.0.1:{sock.getsockname()[1]}/", flush=True)
        uvicorn.Server(uvicorn.Config(app, log_level="warning", access_log=False)).run(
            sockets=[sock]
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--port", type=int, default=8023)
    args = parser.parse_args()
    page = render()
    if not args.check:
        serve(args.port, page)
