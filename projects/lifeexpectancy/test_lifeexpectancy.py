"""Checks the stored scores against the saved notebook of the original project."""
from fastapi import FastAPI
from fastapi.testclient import TestClient

from projects.lifeexpectancy.router import router

app = FastAPI()
app.include_router(router)
client = TestClient(app)
get = lambda url, **q: client.get(url, params=q)


def test_countries():
    d = get("/countries").json()
    assert len(d["countries"]) == 184 and d["observed"] == 2019


def test_afghanistan_matches_notebook():
    d = get("/series/afg", kind="long", until=2100).json()
    assert d["unusual"] == [1984, 1989, 1990, 1991, 1992]
    assert d["values"][:3] == [28.21, 28.20, 28.19] and len(d["years"]) == 301


def test_rankings_match_the_notebook_charts():
    top = lambda kind: [(r["name"], r["count"]) for r in get("/ranking", kind=kind, until=2100).json()]
    assert len(top("short")) == 130
    assert top("short")[:4] == [("Iceland", 82), ("Mauritius", 67), ("Finland", 45), ("Nigeria", 36)]
    assert top("long")[:4] == [("Iceland", 65), ("Nigeria", 52), ("Finland", 46), ("Mauritius", 40)]


def test_forecasts_are_left_out_by_default():
    assert get("/series/nga").json()["years"][-1] == 2019
    assert get("/by-year").json()["years"][-1] == 2019


def test_counts_agree_and_threshold_filters():
    for kind in ("short", "long"):
        by_year, ranking = get("/by-year", kind=kind).json(), get("/ranking", kind=kind).json()
        assert sum(by_year["counts"]) == sum(r["count"] for r in ranking)
    assert len(get("/series/isl", threshold=6).json()["unusual"]) < len(get("/series/isl", threshold=3).json()["unusual"])
    assert get("/series/isl").json()["scores"][0] is None  # 1800 has no year before it


def test_bad_input():
    assert get("/series/xxx").status_code == 404
    assert get("/series/isl", kind="z").status_code == 422
    assert get("/ranking", threshold=99).status_code == 422
