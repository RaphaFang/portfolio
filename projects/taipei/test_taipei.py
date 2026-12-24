"""Run from the repository root: python3 -m pytest projects/taipei"""
import re
import sqlite3
from datetime import timedelta

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from projects.taipei import router as taipei

app = FastAPI()
app.include_router(taipei.router, prefix="/api/taipei")
API = "/api/taipei"
tomorrow = (taipei.taipei_today() + timedelta(days=1)).isoformat()


@pytest.fixture(autouse=True)
def data_dir(tmp_path, monkeypatch):
    monkeypatch.setenv("DATA_DIR", str(tmp_path))
    return tmp_path


@pytest.fixture
def client():
    return TestClient(app)


def add(client, sight=25, date=tomorrow, time="morning"):
    return client.post(f"{API}/cart", json={"attraction_id": sight, "date": date, "time": time})


def listed(client, **params):
    r = client.get(f"{API}/attractions", params=params)
    assert r.status_code == 200
    return r.json()


def test_paging_covers_all_58_sights_once(client):
    ids, page = [], 0
    while page is not None:
        r = listed(client, page=page)
        assert r["total"] == 58 and len(r["data"]) <= 12
        ids += [x["id"] for x in r["data"]]
        page = r["nextPage"]
    assert len(ids) == len(set(ids)) == 58
    assert listed(client, page=99) == {"data": [], "total": 58, "nextPage": None}


def test_keyword_searches_names_and_stations(client):
    assert [x["name"] for x in listed(client, keyword="taipei 101")["data"]] == ["Taipei 101"]
    beitou = listed(client, keyword=" XINBEITOU ")["data"]
    assert {x["station"] for x in beitou} == {"Xinbeitou"} and len(beitou) > 1
    for text in ("no such place", "%", "' OR 1=1 --"):
        assert listed(client, keyword=text)["total"] == 0


def test_station_and_category_filters(client):
    stations = client.get(f"{API}/stations").json()["data"]
    counts = [s["sights"] for s in stations]
    assert counts == sorted(counts, reverse=True) and sum(counts) == 57  # one sight has no station
    for s in stations:
        assert listed(client, station=s["name"])["total"] == s["sights"]
    categories = client.get(f"{API}/categories").json()["data"]
    assert sum(c["sights"] for c in categories) == 58
    both = listed(client, station="Xinbeitou", category="Hot springs")["data"]
    assert both and {(x["station"], x["category"]) for x in both} == {("Xinbeitou", "Hot springs")}


def test_every_sight_is_in_english_with_a_credited_photo(client):
    rows = taipei.fetch("SELECT * FROM attraction", [])
    for r in rows:
        assert not re.search(r"[\u3000-\u303f\u3400-\u9fff\uff00-\uffef]", " ".join(str(v) for k, v in r.items() if k != "photo_author")), r["name"]
        assert r["photo"].startswith("https://upload.wikimedia.org/") and r["photo_page"].startswith("https://commons.wikimedia.org/wiki/File:")
        assert r["photo_author"] and re.match(r"CC0|CC BY|Public domain", r["photo_licence"])
        assert client.get(f"{API}/attractions/{r['id']}").json()["data"]["name"] == r["name"]


@pytest.mark.parametrize("path,status", [("attractions/9999", 404), ("attractions/abc", 422), ("attractions/99999999999999999999", 422), ("attractions?page=-1", 422), (f"attractions?keyword={'x' * 61}", 422), ("orders/1", 422), ("orders/DEMO-00000000", 404)])
def test_bad_reads(client, path, status):
    assert client.get(f"{API}/{path}").status_code == status


def test_cart_adds_prices_and_removes(client):
    assert client.get(f"{API}/cart").json()["items"] == [] and not client.cookies
    r = add(client)
    assert r.status_code == 201
    cookie = r.headers["set-cookie"].lower()
    assert "httponly" in cookie and "samesite=lax" in cookie and "max-age=86400" in cookie
    cart = add(client, sight=4, time="afternoon").json()
    assert cart["total"] == 2000 + 2500 and len(cart["items"]) == 2
    assert add(client).status_code == 409  # same trip twice
    item = cart["items"][0]["id"]
    assert len(client.delete(f"{API}/cart/{item}").json()["items"]) == 1
    assert client.delete(f"{API}/cart/{item}").status_code == 404


@pytest.mark.parametrize("trip,status", [
    ({"date": (taipei.taipei_today() - timedelta(days=1)).isoformat()}, 400),
    ({"date": (taipei.taipei_today() + timedelta(days=400)).isoformat()}, 400),
    ({"date": "soon"}, 422), ({"time": "night"}, 422), ({"attraction_id": 9999}, 404), ({"attraction_id": 10**30}, 404),
    ({"attraction_id": "1; DROP TABLE cart"}, 422), ({"price": 1}, 422)])
def test_bad_trips_are_refused(client, trip, status):
    r = client.post(f"{API}/cart", json={"attraction_id": 25, "date": tomorrow, "time": "morning"} | trip)
    assert r.status_code == status and client.get(f"{API}/cart").json()["items"] == []


def test_cart_is_limited(client):
    codes = [add(client, date=(taipei.taipei_today() + timedelta(days=n)).isoformat()).status_code for n in range(taipei.MAX_CART + 1)]
    assert codes == [201] * taipei.MAX_CART + [409]


def test_order_empties_the_cart_and_is_private(client):
    assert client.post(f"{API}/orders").status_code == 400
    add(client), add(client, sight=4, time="afternoon")
    r = client.post(f"{API}/orders")
    assert r.status_code == 201
    order = r.json()
    assert order["total"] == 4500 and {x["name"] for x in order["items"]} == {"Taipei 101", "National Palace Museum"}
    assert client.get(f"{API}/cart").json()["items"] == [] and client.post(f"{API}/orders").status_code == 400
    assert client.get(f"{API}/orders/{order['number']}").json() == order == client.get(f"{API}/orders").json()["data"][0]
    other = TestClient(app)
    add(other)
    assert other.get(f"{API}/orders").json()["data"] == [] and other.get(f"{API}/orders/{order['number']}").status_code == 404


def test_orders_are_limited(client):
    codes = []
    for _ in range(taipei.MAX_ORDERS + 1):
        add(client)
        codes.append(client.post(f"{API}/orders").status_code)
    assert codes == [201] * taipei.MAX_ORDERS + [409]


def test_session_expires_and_unknown_cookies_are_replaced(client, data_dir):
    add(client)
    client.post(f"{API}/orders")
    add(client)
    with sqlite3.connect(data_dir / "taipei.sqlite") as con:
        con.execute("UPDATE session SET created = created - ?", [taipei.LIFETIME])
    assert client.get(f"{API}/cart").json()["items"] == [] and client.get(f"{API}/orders").json()["data"] == []
    with sqlite3.connect(data_dir / "taipei.sqlite") as con:
        assert [con.execute(f"SELECT count(*) FROM {t}").fetchone()[0] for t in ("session", "cart", "orders")] == [0, 0, 0]
    forged = "A" * 32
    r = TestClient(app).post(f"{API}/cart", json={"attraction_id": 25, "date": tomorrow, "time": "morning"}, headers={"cookie": f"{taipei.COOKIE}={forged}"})
    assert r.status_code == 201 and forged not in r.headers["set-cookie"]


def test_old_sessions_make_room(monkeypatch, data_dir):
    monkeypatch.setattr(taipei, "MAX_SESSIONS", 3)
    clients = [TestClient(app) for _ in range(5)]
    for c in clients:
        add(c)
    assert [len(c.get(f"{API}/cart").json()["items"]) for c in clients] == [0, 0, 1, 1, 1]
