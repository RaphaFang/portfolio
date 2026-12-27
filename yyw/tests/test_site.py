"""Run from the folder of the repository: yyw/.venv/bin/python -m pytest -q yyw"""
import json
import re
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from yyw.app.content import GROUPS, PROJECTS
from yyw.app.main import SITE, app

APP = Path(__file__).resolve().parent.parent / "app"
client = TestClient(app)
PAGES = ["/", "/cv/", *(f"/projects/{p['slug']}/" for p in PROJECTS)]


@pytest.mark.parametrize("path", PAGES)
def test_page_and_its_links_work(path):
    page = client.get(path)
    assert page.status_code == 200
    ids = re.findall(r'\sid="([^"]+)"', page.text)
    assert len(ids) == len(set(ids)), "an id is used twice"
    for link in set(re.findall(r'(?:href|src)="(/[^"]*)"', page.text)):
        target, _, spot = link.partition("#")
        res = client.get(target)
        assert res.status_code == 200, link
        assert not spot or f'id="{spot}"' in res.text, link
    for spot in re.findall(r'href="#([^"]+)"', page.text):
        assert spot in ids, spot


def test_team_members_are_anonymous_and_the_language_exam_is_shown():
    pages = {path: client.get(path).text for path in PAGES}
    assert not re.search(r"teammate|dissertation partner", "".join(pages.values()))
    for slug, others in {"ev-charging": "members 1, 2 and 3", "bank-customers": "members 1, 2 and 3", "green-hair-products": "member 1", "common-tongue": "members 1 and 2"}.items():
        assert f"with anonymous {others}" in pages[f"/projects/{slug}/"].lower()
    assert all(re.search(r"PD3\).{0,80}<span class=\"new\">New", pages[p]) for p in ("/", "/cv/"))


def test_the_parts_from_the_other_site_are_there():
    """The look and the dots come from Siyu's site/. This fails when something there is renamed or needs more from the home page."""
    for path in ("base.css", "fonts.css", "glass.js", "hero.js", "fonts/inter-latin.woff2"):
        assert client.get(f"/shared/{path}").status_code == 200, path
    assert client.get("/shared/fonts/inter-latin.woff2").headers["content-type"] == "font/woff2"
    page, dots = client.get("/").text, client.get("/shared/hero.js").text
    for spot in re.findall(r"""(?:\$|getElementById)\(["']([\w-]+)["']\)""", dots):
        assert f'id="{spot}"' in page, spot
    assert 'class="lit"' in page and page.count("data-dots=") == len(PROJECTS)
    names = set(re.findall(r"--[a-z][\w-]*", (APP / "static/style.css").read_text())) - {"--at", "--split", "--fx", "--bounce", "--bounce-t"}  # the page or a script sets these
    known = client.get("/shared/base.css").text
    assert not {name for name in names if f"{name}:" not in known}, "names that base.css does not have"


def test_shared_links_have_a_picture():
    for path in PAGES:
        page = client.get(path).text
        assert f'property="og:url" content="{SITE}{path}"' in page
        picture = re.search(r'property="og:image" content="([^"]+)"', page)[1]
        assert picture.startswith(SITE) and client.get(picture.removeprefix(SITE)).headers["content-type"] == "image/png"


def test_one_program_serves_both_sites():
    """The server runs app/main.py of the repository. The address decides which site answers."""
    from app.main import app as both
    server, name = TestClient(both), SITE.removeprefix("https://")
    for host, title in ((name, "Lexi Wu"), (name.upper(), "Lexi Wu"), ("wu.localhost:4173", "Lexi Wu"), ("siyu.all-at-once.here", "Si-Yu Fang"), ("localhost:8000", "Si-Yu Fang")):
        page = server.get("/", headers={"host": host})
        assert page.status_code == 200 and f"<title>{title}" in page.text, host
        assert server.get("/api/health", headers={"host": host}).json() == {"status": "ok"}
    assert server.get("/api/visibility?model=gemini", headers={"host": name}).json()["answers"] == 96
    assert server.get("/projects/bitcoin/", headers={"host": name}).status_code == 404  # each site has only its own pages
    assert name in (APP.parent.parent / "Caddyfile").read_text()


def test_unknown_pages_and_choices():
    assert client.get("/projects/nothing/").status_code == 404
    assert client.get("/api/visibility?model=other").status_code == 422


def test_every_project_is_in_every_list():
    for groups in GROUPS.values():
        assert {p["slug"] for _, items in groups for p in items} == {p["slug"] for p in PROJECTS}


@pytest.mark.parametrize("model,per_answer,different,case", [("gpt", 4.8, 46, 0), ("gemini", 10.4, 73, 26), ("claude", 8.9, 62, 0), ("mistral", 12.2, 76, 0)])
def test_numbers_match_the_thesis(model, per_answer, different, case):
    got = client.get("/api/visibility", params={"model": model}).json()
    assert (got["answers"], got["per_answer"], got["different"], got["case"]) == (96, per_answer, different, case)


def test_nothing_private_is_published():
    """No phone number, email, key or cardholder in anything the site can send, and no name for the case company."""
    root = Path(__file__).parent.parent / "app"
    text = "\n".join(f.read_text() for f in root.rglob("*") if f.suffix in {".py", ".html", ".json", ".js", ".css", ".svg"})
    patterns = [r"\+45", r"@gmail|@student", r"sk-[A-Za-z0-9]{8}", r"\b\d{6}-\d{4}\b"]
    own = Path(__file__).parent / "private-patterns.txt"  # more patterns, one on each line. Git ignores this file.
    patterns += own.read_text().split("\n") if own.exists() else []
    for pattern in filter(None, patterns):
        assert not re.search(pattern, text), "something private is on the site"
    rows = json.loads((root / "data/visibility.json").read_text())["rows"]
    assert all(isinstance(r["case"], bool) and all(isinstance(n, int) for n in r["former"]) for r in rows)
    assert set(json.loads((root / "data/pcards.json").read_text())) == {"checks", "limits", "amounts", "purchases", "spent", "people", "split_small"}


def test_numbers_written_in_the_text_match_the_data():
    """The findings are written by hand, so check them against the numbers that build_data.py calculated."""
    def read(name):
        return json.loads((Path(__file__).parent.parent / f"app/data/{name}.json").read_text())

    def says(slug, *parts):
        text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", client.get(f"/projects/{slug}/").text))
        for part in parts:
            assert part in text, part

    ev, bank, cards = read("ev"), read("bank"), read("pcards")
    slow, free, everyone = (ev["views"][k] for k in ("limited", "free", "all"))
    empty, routine, top = ev["drivers"]
    gain = {k: v[1] for k, v in everyone["gain"].items()}
    says("ev-charging",
         f"{ev['limited_share']:.0%}", f"{slow['kwh']:.0f} vs {free['kwh']:.0f}", f"{slow['asked']} kW against {free['asked']} kW",
         f"{empty['share']:.0%}", f"{routine['share']:.0%}", f"{top['share']:.0%}", f"{empty['limited']:.0%} of the cars that arrive nearly empty", f"{top['limited']:.0%} of those that only top up",
         f"{gain['Evening']} points", f"{gain['Morning']} points in the morning, {gain['Afternoon']} in the afternoon and {gain['Night']} at night", f"Only {everyone['gain']['Night'][3]} cars")
    assert slow["stay"] == free["stay"] == 30
    assert all(a > b for a, b in zip(slow["stays"], free["stays"]))

    satisfaction, loyalty = (bank["outcomes"][k]["drivers"][0] for k in ("satisfaction", "loyalty"))
    assert (satisfaction["name"], loyalty["name"]) == ("Service quality", "Social responsibility")
    says("bank-customers", f"{satisfaction['effect']:.2f}", f"{loyalty['effect']:.2f}", f"{bank['lines']['new'][1]:.2f} vs {bank['lines']['regular'][1]:.2f}", str(bank["n"]))

    hair = read("hair")
    says("green-hair-products", *(f"{hair['model'][k]:.2f} points" for k in ("product", "ease", "others")), f"{hair['buy']['women']:.2f} vs {hair['buy']['men']:.2f}", f"{hair['r2'] * 100:.0f}% of the differences",
         f"{hair['alpha']['buy']} to {hair['alpha']['others']}", f"{hair['countries']['Denmark']} of the {hair['n']} live in Denmark")
    agree = dict(hair["agree"]["others"])
    says("green-hair-products", f"{agree['Friends use or recommend it'] / hair['n']:.0%} say that friends", f"{agree['Celebrities use or recommend it'] / hair['n']:.0%} say it of celebrities")
    assert hair["p"]["product"] < .01 and hair["p"]["ease"] < .01 and hair["p"]["others"] > .5
    assert hair["moved"]["product"][1] < .01 and hair["moved"]["ease"][1] < .01 and hair["moved"]["others"][1] > .4

    amounts = cards["amounts"]
    says("card-purchases", f"{sum(amounts[10:12])} purchases sit just below", f"In the $500 above it there are {sum(amounts[12:14])}",
         f"{cards['split_small']} of {next(c['n'] for c in cards['checks'] if c['id'] == 'split')}", f"${cards['spent'] / 1e6:.1f} million", f"{cards['people']:,}")

    gemini = [r for r in read("visibility")["rows"] if r["model"] == "gemini"]
    named = {a: sum(r["case"] for r in gemini if r["area"] == a) for a in ("ERP", "BI")}
    says("ai-visibility", f"{named['ERP']} vs {named['BI']}", f"{sum(r['case'] for r in gemini)} of its {len(gemini)} answers")
