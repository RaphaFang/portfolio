"""The portfolio site. Start it with ./run.sh"""
import json
import mimetypes
from collections import Counter
from hashlib import md5
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.exceptions import HTTPException

from . import content, pictures

HERE = Path(__file__).resolve().parent
SITE = "https://wu.all-at-once.here"
SIYU = HERE.parent.parent / "site"  # the look, the letters and the moving dots come from Siyu's site, so both stay alike
DATA = {f.stem: json.loads(f.read_text()) for f in (HERE / "data").glob("*.json")}
SLUGS = [p["slug"] for p in content.PROJECTS]
MODELS = {"gpt": "GPT-4o", "gemini": "Gemini 2.5 Pro", "claude": "Claude Sonnet 4.6", "mistral": "Mistral Large"}

mimetypes.add_type("font/woff2", ".woff2")  # the small Python image does not know this type
app = FastAPI(title=content.PROFILE["name"], docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(GZipMiddleware, minimum_size=1000)
app.mount("/static", StaticFiles(directory=HERE / "static"), name="static")


@app.api_route("/shared/hero.js", methods=["GET", "HEAD"])
def dots():
    return FileResponse(SIYU / "hero.js")


app.mount("/shared", StaticFiles(directory=SIYU / "shared"), name="shared")
templates = Jinja2Templates(directory=HERE / "templates")


def asset(name: str) -> str:
    """The address of a static file. It changes with the content, so browsers never show an old version."""
    return f"/static/{name}?v={md5((HERE / 'static' / name).read_bytes()).hexdigest()[:8]}"


templates.env.globals.update(profile=content.PROFILE, projects=content.PROJECTS, groups=content.GROUPS, data=DATA, asset=asset, models=MODELS, site=SITE)
templates.env.globals["drawings"] = {p["slug"]: pictures.draw(p["hero_shape"], DATA["hero"].get(p["hero_data"], [])) for p in content.PROJECTS}


@app.middleware("http")
async def headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
        "object-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'self'"
    )
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    if request.url.path.startswith(("/static/", "/shared/")):
        response.headers["Cache-Control"] = "public, max-age=31536000, immutable" if request.url.query else "no-cache"
    return response


Page = HTMLResponse


@app.api_route("/", methods=["GET", "HEAD"], response_class=Page)
def home(request: Request):
    shapes = [{
        "id": p["slug"], "name": p["title"], "caption": p["hero_caption"], "words": p["hero_shape"] == "text",
        "svg": templates.env.globals["drawings"][p["slug"]],
    } for p in content.PROJECTS]
    return templates.TemplateResponse(request, "home.html", {
        "shapes": shapes, "experience": content.EXPERIENCE, "education": content.EDUCATION,
        "certificates": content.CERTIFICATES, "languages": content.LANGUAGES,
    })


@app.api_route("/cv/", methods=["GET", "HEAD"], response_class=Page)
def cv(request: Request):
    return templates.TemplateResponse(request, "cv.html", {
        "experience": content.EXPERIENCE, "education": content.EDUCATION, "certificates": content.CERTIFICATES,
        "languages": content.LANGUAGES, "skills": content.SKILLS,
    })


@app.api_route("/projects/{slug}/", methods=["GET", "HEAD"], response_class=Page)
def project(request: Request, slug: str):
    if slug not in SLUGS:
        raise HTTPException(404)
    i = SLUGS.index(slug)
    extra = {"start": named_companies()} if slug == "ai-visibility" else {}
    return templates.TemplateResponse(request, f"projects/{slug}.html", {
        "project": content.PROJECTS[i], "next": content.PROJECTS[(i + 1) % len(SLUGS)], **extra,
    })


@app.get("/api/visibility")
def named_companies(
    model: Literal["all", "gpt", "gemini", "claude", "mistral"] = "all",
    language: Literal["all", "EN", "DA"] = "all",
    area: Literal["all", "ERP", "BI", "PLM", "FS"] = "all",
) -> dict:
    """Which companies the thesis answers name, for one selection of answers."""
    rows = [r for r in DATA["visibility"]["rows"]
            if model in ("all", r["model"]) and language in ("all", r["language"]) and area in ("all", r["area"])]
    named = Counter(c for r in rows for c in r["companies"])
    case = sum(r["case"] for r in rows)
    return {
        "answers": len(rows),
        "per_answer": round((named.total() + case + sum(len(r["former"]) for r in rows)) / len(rows), 1),
        "different": len(named) + (case > 0) + len({f for r in rows for f in r["former"]}),
        "case": case,
        "top": [{"name": name, "answers": n} for name, n in sorted(named.items(), key=lambda x: (-x[1], x[0]))[:8]],
    }


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok"}


@app.exception_handler(HTTPException)
async def http_error(request: Request, error: HTTPException) -> Response:
    if request.url.path.startswith("/api/") or error.status_code != 404:
        return JSONResponse({"error": error.detail}, status_code=error.status_code)
    return templates.TemplateResponse(request, "404.html", status_code=404)


@app.exception_handler(RequestValidationError)
async def bad_request(_: Request, error: RequestValidationError) -> JSONResponse:
    return JSONResponse({"error": "Unknown choice for: " + ", ".join(str(e["loc"][-1]) for e in error.errors())}, status_code=422)
