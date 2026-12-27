"""Checks that hold for the whole site: every project has what the home page promises."""
import html
import json
import re
import subprocess
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parent.parent
PROJECTS = json.loads(subprocess.run(["node", "-e", (ROOT / "site/projects.js").read_text() + ";console.log(JSON.stringify(projects))"], capture_output=True, text=True, check=True).stdout)
OPEN = [p for p in PROJECTS if p["status"] != "soon"]


@pytest.fixture(scope="module")
def client(tmp_path_factory):
    import os
    os.environ["DATA_DIR"] = str(tmp_path_factory.mktemp("data"))
    from app.main import app
    return TestClient(app)


def test_home_and_health(client):
    assert client.get("/").status_code == 200
    assert client.get("/api/health").json() == {"status": "ok"}


def test_every_router_loaded(client):
    paths = client.get("/api/openapi.json").json()["paths"]
    for router in (ROOT / "projects").glob("*/router.py"):
        assert any(path.startswith(f"/api/{router.parent.name}/") for path in paths), router.parent.name


@pytest.mark.parametrize("p", OPEN, ids=lambda p: p["id"])
def test_project_is_complete(client, p):
    page = client.get(f"/projects/{p['id']}/")
    assert page.status_code == 200 and f'data-project="{p["id"]}"' in page.text and 'class="demo' in page.text
    for f in re.findall(r'(?:src|href)="([^"#:]+)"', page.text):
        url = f if f.startswith("/") else f"/projects/{p['id']}/{f}"
        assert client.get(url, follow_redirects=False).status_code == 200, url
    assert f'"{p["id"]}": [' in client.get("/covers.js").text
    if p.get("report"):
        r = client.get(f"/projects/{p['id']}/report.pdf")
        assert r.status_code == 200 and r.content[:4] == b"%PDF"


@pytest.mark.parametrize("p", [p for p in PROJECTS if p["status"] == "soon"], ids=lambda p: p["id"])
def test_coming_soon_has_no_page(client, p):
    assert client.get(f"/projects/{p['id']}/").status_code == 404


def test_every_page_has_theme_and_list(client):
    for url in ["/"] + [f"/projects/{p['id']}/" for p in OPEN]:
        assert '<script src="/shared/shell.js"></script>' in client.get(url).text.split("</head>")[0], url


def test_top_of_home_page_shows_every_open_project(client):
    page = client.get("/").text
    assert sorted(re.findall(r'data-dots="(\w+)"', page)) == sorted(p["id"] for p in OPEN)


@pytest.mark.parametrize("address, image", [("/", "home")] + [(f"/projects/{p['id']}/", p["id"]) for p in OPEN])
def test_shared_link_has_picture_and_text(client, address, image):
    """If this fails after a change in projects.js, run scripts/make_share_images.py."""
    tags = dict(re.findall(r'<meta (?:property|name)="([^"]+)" content="([^"]*)">', client.get(address).text))
    assert tags["og:url"] == "https://siyu.all-at-once.here" + address and tags["description"]
    assert tags["og:image"] == f"https://siyu.all-at-once.here/share/{image}.png"
    assert client.get(f"/share/{image}.png").content[:4] == b"\x89PNG"
    if image != "home":
        p = next(p for p in OPEN if p["id"] == image)
        assert html.unescape(tags["og:title"]).startswith(p["name"]) and html.unescape(tags["og:description"]) == p["line"]


def test_every_topic_is_listed():
    topics = re.search(r"const topics=\[(.*?)\]", (ROOT / "site/projects.js").read_text())[1]
    assert {p["topic"] for p in PROJECTS} == set(re.findall(r"'([^']+)'", topics))


def test_no_private_files_are_served(client):
    for url in ("/projects/diabetes/data.duckdb", "/projects/diabetes/router.py", "/projects/taipei/data.duckdb", "/app/main.py", "/projects/diabetes/..%2frouter.py"):
        assert client.get(url).status_code == 404, url


def test_wrong_address_shows_a_page(client):
    browser = {"accept": "text/html,application/xhtml+xml,*/*;q=0.8"}
    for url in ("/nope", "/projects/nope/", "/projects/diabetes/nope", "/projects/energy/"):
        r = client.get(url, headers=browser)
        assert r.status_code == 404 and "Page not found" in r.text, url
    for f in re.findall(r'(?:src|href)="(/[^"#$]+)"', r.text):
        assert client.get(f).status_code == 200, f
    assert client.get("/api/nope", headers=browser).json() == {"detail": "Not Found"}
    assert client.get("/share/nope.png", headers={"accept": "image/*"}).json() == {"detail": "Not Found"}


def test_last_slash_may_be_missing(client):
    for path in [f"/projects/{p['id']}" for p in OPEN] + ["/projects/kolding/original", "/tdt/v1"]:
        r = client.get(path, follow_redirects=False)
        assert r.status_code in (307, 308) and r.headers["location"].endswith(path + "/"), path


def test_letters_come_from_this_site(client):
    """No page may ask a font service for letters: that would send the visitor's address to it."""
    css = client.get("/shared/fonts.css").text
    files = re.findall(r"url\((fonts/[\w.-]+)\)", css)
    assert len(files) == 2
    for f in files:
        r = client.get("/shared/" + f)
        assert r.status_code == 200 and r.content[:4] == b"wOF2" and r.headers["content-type"] == "font/woff2"
    assert '@import "fonts.css"' in client.get("/shared/base.css").text
    text = [f for d in ("site", "projects") for f in (ROOT / d).rglob("*") if f.suffix in (".html", ".css", ".js")]
    assert not [f for f in text if re.search(r"fonts\.(googleapis|gstatic)\.com|use\.typekit", f.read_text())]


def test_cv_button_and_no_phone_number(client):
    assert 'class="btn cv" href="cv.pdf"' in client.get("/").text
    r = client.get("/cv.pdf")
    assert r.status_code == 200 and r.content[:4] == b"%PDF"
    pymupdf = pytest.importorskip("pymupdf")
    from scripts.make_cv import found
    doc = pymupdf.open(stream=r.content)
    assert "Si-Yu Fang" in doc[0].get_text() and "@" in doc[0].get_text() and not found(doc)
