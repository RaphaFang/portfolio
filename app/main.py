"""One FastAPI service for the whole portfolio.

Every folder in projects/ is one project:
  router.py   optional, its `router` is served under /api/<folder>
  page/       static files, served under /projects/<folder>/
  original.py optional, the full original app: its `app` is served under its `PATH`
Everything else comes from site/.
"""
import logging
import mimetypes
from importlib import import_module
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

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


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    return FileResponse(ROOT / "site" / "favicon.svg", media_type="image/svg+xml")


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
            app.mount(original.PATH, original.app)
    if (folder / "page").is_dir():
        app.mount(f"/projects/{folder.name}", StaticFiles(directory=folder / "page", html=True))

app.mount("/", StaticFiles(directory=ROOT / "site", html=True))
