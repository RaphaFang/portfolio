"""One FastAPI service for the whole portfolio.

Every folder in projects/ is one project:
  router.py   optional, its `router` is served under /api/<folder>
  page/       static files, served under /projects/<folder>/
  original.py optional, the full original app: its `app` is served under its `PATH`
Everything else comes from site/.

Lexi Wu's site in yyw/ runs in this service too. The address decides which of the two sites answers.
"""
import logging
import mimetypes
from importlib import import_module
from pathlib import Path

from fastapi import FastAPI
from fastapi.exception_handlers import http_exception_handler
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse, PlainTextResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException

ROOT = Path(__file__).resolve().parent.parent
mimetypes.add_type("font/woff2", ".woff2")  # the small Python image does not know this type
app = FastAPI(title="Si-Yu Fang portfolio", docs_url="/api/docs", openapi_url="/api/openapi.json", redoc_url=None)
app.add_middleware(GZipMiddleware, minimum_size=1000)


@app.middleware("http")
async def headers(request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers.setdefault("Cache-Control", "no-cache")
    return response


@app.exception_handler(HTTPException)
async def not_found(request, error):
    """A person who opens a wrong address gets a page. The API and missing files keep the short JSON answer.

    The page is not called site/404.html, because StaticFiles would then send it for everything that is missing.
    """
    if error.status_code == 404 and not request.url.path.startswith("/api/") and "text/html" in request.headers.get("accept", ""):
        return FileResponse(ROOT / "app" / "not_found.html", status_code=404)
    return await http_exception_handler(request, error)


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    return FileResponse(ROOT / "site" / "favicon.svg", media_type="image/svg+xml")


def mount(path, part):
    """Serve part under path/, and send an address without the last slash there."""
    app.mount(path, part)
    app.add_api_route(path, lambda: RedirectResponse(path + "/", 308), methods=["GET", "HEAD"], include_in_schema=False)


for folder in sorted(p for p in (ROOT / "projects").iterdir() if p.is_dir()):
    if (folder / "router.py").exists():
        try:
            router = import_module(f"projects.{folder.name}.router").router
        except Exception:
            # One broken project must not take the whole site down
            logging.getLogger("uvicorn.error").exception("Project %s is off, its router failed to load", folder.name)
        else:
            app.include_router(router, prefix=f"/api/{folder.name}", tags=[folder.name])
    if (folder / "original.py").exists():
        try:
            original = import_module(f"projects.{folder.name}.original")
        except Exception:
            logging.getLogger("uvicorn.error").exception("The original app of %s is off, it failed to load", folder.name)
        else:
            mount(original.PATH, original.app)
    if (folder / "page").is_dir():
        mount(f"/projects/{folder.name}", StaticFiles(directory=folder / "page", html=True))

app.mount("/", StaticFiles(directory=ROOT / "site", html=True))

try:
    from yyw.app.main import app as wu
except Exception:
    logging.getLogger("uvicorn.error").exception("wu.all-at-once.here is off, yyw/ failed to load")
    wu = PlainTextResponse("This site is off for the moment.", 503)


class ByAddress:
    """Addresses that start with wu. (wu.all-at-once.here, or wu.localhost on your own computer) go to the site in yyw/."""
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        host = dict(scope.get("headers", [])).get(b"host", b"").lower()
        await (wu if host.startswith(b"wu.") else self.app)(scope, receive, send)


app.add_middleware(ByAddress)  # added last, so it comes first
