import json
import pathlib
import re

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from projects.kolding.router import router

app = FastAPI()
app.include_router(router)
client = TestClient(app)


def day(date):
    r = client.get("/day", params={"date": date})
    assert r.status_code == 200
    return r.json()


def test_days():
    d = client.get("/days").json()
    assert (len(d["days"]), d["days"][0]["date"], d["days"][-1]["date"], d["capacity"]) == (89, "2026-02-09", "2026-05-08", 2723)
    assert {g["group"]: (g["days"], g["stay"]) for g in d["groups"]} == {
        "weekday_regular": (50, 2), "weekday_special": (15, 4), "weekend_regular": (15, 4), "weekend_special": (9, 6)}
    assert d["stress"]["p50"] == pytest.approx(.206966, abs=1e-6)
    assert d["stress"]["p90"] == pytest.approx(.308973, abs=1e-6)


def test_day_matches_source_file():
    # Row 2026-02-14, 14:00 of cache_parking_hourly_sim.csv
    d = day("2026-02-14")
    h = d["hours"][14]
    assert (d["group"], d["stay"], d["similar_days"], len(d["hours"])) == ("weekend_special", 6, 9, 24)
    assert h["occupancy"] == pytest.approx(.389730, abs=1e-6)
    assert h["stress"] == 3


@pytest.mark.parametrize("date", ["2026-02-24", "2026-03-21", "2026-04-18"])
def test_unusual_hours_are_outside_the_range(date):
    d = day(date)
    for h in d["hours"]:
        outside = 1 if h["occupancy"] > h["upper"] else -1 if h["occupancy"] < h["lower"] else 0
        assert h["unusual"] == outside
    assert any(h["unusual"] for h in d["hours"])
    listed = next(x for x in client.get("/days").json()["days"] if x["date"] == date)
    assert listed["unusual"] == sum(h["unusual"] != 0 for h in d["hours"])


def test_hours_without_gate_data_are_empty():
    first = day("2026-02-09")["hours"]
    assert first[14]["occupancy"] is None and first[14]["unusual"] == 0 and not first[14]["covered"]
    assert first[15]["occupancy"] is not None


def test_carparks():
    d = client.get("/carparks").json()
    assert (len(d["carparks"]), d["read_at"][:16]) == (66, "2026-05-25T23:46")
    assert sum(c["spaces"] for c in d["carparks"]) == 3283
    assert all(0 <= c["free"] <= c["spaces"] for c in d["carparks"])


@pytest.mark.parametrize("params, status", [
    ({}, 422), ({"date": "nonsense"}, 422), ({"date": "2026-02-30"}, 422), ({"date": "' or 1=1 --"}, 422),
    ({"date": "2025-01-01"}, 404), ({"date": "2026-05-09"}, 404)])
def test_bad_dates(params, status):
    assert client.get("/day", params=params).status_code == status


def test_read_only():
    assert client.post("/day", params={"date": "2026-02-14"}).status_code == 405


def test_full_dashboard_copy():
    """The static copy of the original holds the same parking numbers as this page and loads nothing from other sites but photos."""
    here = pathlib.Path(__file__).parent / "page/original"
    days = json.loads((here / "data/days.json").read_text())
    assert len(days) == 89
    for date in ("2026-02-14", "2026-04-10"):
        shown = next(t for t in days[date]["parking"]["data"] if t.get("name") == "Observed")["y"]
        ours = [h["occupancy"] for h in day(date)["hours"]]
        assert shown == pytest.approx(ours, abs=1e-3)
    for f in here.glob("*.html"):
        text = f.read_text()
        assert not re.search(r'<(?:script|link|iframe)[^>]+(?:src|href)="https?:', text), f.name
        for name in re.findall(r'(?:src|href)="((?!https?:|/|#|data:)[^"]+)"', text):
            assert (here / name).exists(), (f.name, name)
        assert "chat-toggle" not in text and "not an official site" in text


def test_worked_example_on_the_page():
    """Friday 10 April, 12:00: cars from the night plus 40% of the street vehicles of the last two hours."""
    from projects.kolding.router import DB
    with DB.cursor() as cur:
        now, before = [cur.execute("select vehicles, occupancy from hours where date = '2026-04-10' and hour = ?", [h]).fetchone() for h in (12, 11)]
    night, parked = int(.15 * 2723), .4 * (now[0] + before[0])
    assert (night, round(now[0] + before[0]), round(parked), round(night + parked)) == (408, 1113, 445, 853)
    assert (night + parked) / 2723 == pytest.approx(now[1]) and round(now[1] * 100) == 31
    page = (pathlib.Path(__file__).parent / "page/index.html").read_text()
    assert all(x in page for x in ("408 cars", "1,113 vehicles", "them, 445,", "853 cars in 2,723", "31%"))
