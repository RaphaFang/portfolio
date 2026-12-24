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
