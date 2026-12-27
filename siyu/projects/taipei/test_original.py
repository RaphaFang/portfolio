"""The original interface under /tdt/v1/ with its demo API."""
import re
import sqlite3
from datetime import timedelta
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from projects.taipei import original

app = FastAPI()
app.mount(original.PATH, original.app)
API = original.PATH + "/api"
tomorrow = (original.taipei_today() + timedelta(days=1)).isoformat()
trip = {"attractionId": 1, "date": tomorrow, "time": "afternoon", "price": 1}


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DATA_DIR", str(tmp_path))
    return TestClient(app)


@pytest.mark.parametrize("page", ["/", "/attraction/1", "/booking", "/thankyou", "/history_orders", "/photos"])
def test_pages_and_their_files(client, page):
    r = client.get(original.PATH + page)
    assert r.status_code == 200
    for f in re.findall(r'(?:src|href)="(/tdt/v1/static/[^"]+)"', r.text):
        assert client.get(f).status_code == 200, f


def test_nothing_private_is_asked_for():
    text = "".join(f.read_text() for f in Path(original.PAGES).rglob("*") if f.suffix in (".html", ".js"))
    assert not re.search(r'type="password"|tappay|TPDirect|google_login|[\u4e00-\u9fff]', text, re.I)


def test_sights(client):
    assert len(client.get(API + "/mrts").json()["data"]) > 20
    seen, page = [], 0
    while page is not None:
        r = client.get(API + "/attractions", params={"page": page}).json()
        seen += [a["id"] for a in r["data"]]
        page = r["nextPage"]
    assert len(seen) == len(set(seen)) == 58
    assert all("Xinbeitou" in a["mrt"] + a["name"] for a in client.get(API + "/attractions?page=0&keyword=xinbeitou").json()["data"])
    a = client.get(API + "/attraction/1").json()["data"]
    assert a["images"][0].startswith("https://upload.wikimedia.org/") and a["photo"]["author"] and a["photo"]["licence"]
    assert client.get(API + "/attraction/9999").status_code == 400


def test_booking_needs_the_demo_sign_in(client):
    assert client.get(API + "/user/auth").json() == {"data": None}
    for r in (client.get(API + "/booking"), client.post(API + "/booking", json=trip), client.delete(API + "/booking"), client.post(API + "/orders"), client.get(API + "/orders/history")):
        assert r.status_code == 403


def test_book_and_order(client):
    client.put(API + "/user/auth", json={})
    assert client.get(API + "/booking").json() == {"data": None}
    assert client.post(API + "/orders").status_code == 400
    assert client.post(API + "/booking", json=trip | {"date": "2020-01-01"}).status_code == 400
    assert client.post(API + "/booking", json=trip).json() == {"ok": True}
    assert client.get(API + "/booking").json()["data"]["price"] == 2500, "the server sets the price, not the browser"
    number = client.post(API + "/orders", json={"prime": "x"}).json()["data"]["number"]
    assert client.get(API + "/booking").json() == {"data": None}
    assert client.get(f"{API}/order/{number}").json()["data"]["trip"]["date"] == tomorrow
    assert len(client.get(API + "/orders/history").json()) == 1
    other = TestClient(app)
    other.put(API + "/user/auth", json={})
    assert other.get(f"{API}/order/{number}").status_code == 400, "orders of one visitor stay with that visitor"
    client.post(API + "/user/logout")
    assert client.get(API + "/orders/history").status_code == 403


def test_every_sight_is_in_english_with_a_credited_photo():
    for r in original.fetch("select * from attraction"):
        assert not re.search(r"[\u3000-\u303f\u3400-\u9fff\uff00-\uffef]", " ".join(str(v) for k, v in r.items() if k != "photo_author")), r["name"]
        assert r["photo"].startswith("https://upload.wikimedia.org/") and r["photo_page"].startswith("https://commons.wikimedia.org/wiki/File:")
        assert r["photo_author"] and re.match(r"CC0|CC BY|Public domain", r["photo_licence"])


def test_searching_is_safe(client):
    for text in ("no such place", "%", "' OR 1=1 --"):
        assert client.get(API + "/attractions", params={"page": 0, "keyword": text}).json() == {"data": [], "nextPage": None}


def test_visitors_are_deleted_after_a_day(client, tmp_path):
    cookie = client.put(API + "/user/auth", json={}).headers["set-cookie"].lower()
    assert "httponly" in cookie and "samesite=lax" in cookie and "max-age=86400" in cookie
    client.post(API + "/booking", json=trip)
    with sqlite3.connect(tmp_path / "taipei.sqlite") as con:
        con.execute("update original set created = created - ?", [original.LIFETIME])
    assert client.get(API + "/booking").status_code == 403
    with sqlite3.connect(tmp_path / "taipei.sqlite") as con:
        assert con.execute("select count(*) from original").fetchone()[0] == 0


def test_old_visitors_make_room(client, monkeypatch):
    monkeypatch.setattr(original, "MAX_VISITORS", 3)
    visitors = [TestClient(app) for _ in range(5)]
    for v in visitors:
        v.put(API + "/user/auth", json={})
    assert [v.get(API + "/booking").status_code for v in visitors] == [403, 403, 200, 200, 200]
