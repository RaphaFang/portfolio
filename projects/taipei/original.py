"""The original Taipei Day Trip from 2024 under its old address, /tdt/v1/.

The pages are the original ones (see build_original.py). The API keeps the original addresses and answers,
but it reads the English sights from data.duckdb and keeps bookings in SQLite for 24 hours under a random cookie,
in place of MySQL and Redis. It takes no name, email, password or card data, and it sets the price itself.
"""
import json
import os
import secrets
import sqlite3
import time
from contextlib import contextmanager
from datetime import date, datetime, timedelta, timezone
from html import escape
from pathlib import Path
from typing import Literal

import duckdb
from fastapi import FastAPI, HTTPException, Query, Request, Response
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

PATH = "/tdt/v1"
HERE = Path(__file__).resolve().parent
PAGES = HERE / "original"
PRICES = {"morning": 2000, "afternoon": 2500}  # NTD, as in the original
LIFETIME = 24 * 60 * 60
MAX_VISITORS, MAX_DAYS_AHEAD = 2000, 365
TAIPEI = timezone(timedelta(hours=8))  # Taiwan has no daylight saving time
COOKIE = "taipei_original"
CONTACT = {"name": "Demo visitor", "email": "demo@example.com", "phone": "0900 000 000"}
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
sights = duckdb.connect(str(HERE / "data.duckdb"), read_only=True)


def fetch(sql, params=()):
    result = sights.cursor().execute(sql, params)
    names = [c[0] for c in result.description]
    return [dict(zip(names, row)) for row in result.fetchall()]


def taipei_today() -> date:
    return datetime.now(TAIPEI).date()


@app.exception_handler(HTTPException)
def error(_, e):
    return JSONResponse({"error": True, "message": e.detail}, e.status_code)


def sight(row):
    """One sight in the shape of the original API, with the source of the photo added."""
    return {
        "id": row["id"], "name": row["name"], "category": row["category"], "description": row["description"], "address": row["address"],
        "transport": row["directions"], "mrt": row["station"] or "", "lat": row["lat"], "lng": row["lng"], "images": [row["photo"]],
        "photo": {k: row["photo_" + k] for k in ("alt", "note", "page", "author", "licence", "licence_url")},
    }


@app.get("/api/mrts")
def mrts():
    return {"data": [s["name"] for s in fetch("select station as name from attraction where station is not null group by station order by count(*) desc, station")]}


@app.get("/api/attractions")
def attractions(page: int = Query(ge=0, le=100), keyword: str = Query("", max_length=60)):
    match = "contains(lower(name), lower(?)) or contains(lower(coalesce(station, '')), lower(?))"
    rows = fetch(f"select * from attraction where {match} order by rowid limit 13 offset ?", [keyword.strip()] * 2 + [page * 12])
    data = [sight(r) for r in rows[:12]]
    for d, r in zip(data, rows):
        d["images"] = [r["photo_small"]]
    return {"data": data, "nextPage": page + 1 if len(rows) > 12 else None}


@app.get("/api/attraction/{number}")
def attraction(number: int):
    rows = fetch("select * from attraction where id = ?", [number]) if 0 < number < 10**6 else []
    if not rows:
        raise HTTPException(400, "This sight does not exist.")
    return {"data": sight(rows[0])}


@contextmanager
def store():
    """One SQLite connection and one write transaction per request. Old visitors are deleted first."""
    folder = Path(os.environ.get("DATA_DIR") or HERE / ".runtime")
    folder.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(folder / "taipei.sqlite", timeout=5, isolation_level=None)
    try:
        con.row_factory = sqlite3.Row
        con.execute("create table if not exists original (token text primary key, created integer not null, booking text, orders text not null default '[]')")
        con.execute("delete from original where created <= ?", [int(time.time()) - LIFETIME])
        con.execute("begin immediate")
        yield con
        con.execute("commit")
    finally:
        con.close()  # an open transaction is rolled back


def visitor(con, request: Request):
    row = con.execute("select * from original where token = ?", [request.cookies.get(COOKIE, "")]).fetchone()
    if not row:
        raise HTTPException(403, "Please sign in to open this page.")
    return row


@app.get("/api/user/auth")
def who(request: Request):
    with store() as con:
        try:
            visitor(con, request)
        except HTTPException:
            return {"data": None}
    return {"data": {"id": 1, "name": CONTACT["name"], "email": CONTACT["email"]}}


@app.put("/api/user/auth")
def sign_in(request: Request, response: Response):
    token = secrets.token_urlsafe(24)
    with store() as con:
        con.execute("insert into original (token, created) values (?, ?)", [token, int(time.time())])
        con.execute("delete from original where token not in (select token from original order by created desc, rowid desc limit ?)", [MAX_VISITORS])
    https = "https" in (request.url.scheme, request.headers.get("x-forwarded-proto"))
    response.set_cookie(COOKIE, token, max_age=LIFETIME, path=PATH, httponly=True, samesite="lax", secure=https)
    return {"ok": True}


@app.post("/api/user/logout")
def sign_out(request: Request, response: Response):
    with store() as con:
        con.execute("delete from original where token = ?", [request.cookies.get(COOKIE, "")])
    response.delete_cookie(COOKIE, path=PATH)
    return {"ok": True}


class Booking(BaseModel):
    attractionId: int
    date: date
    time: Literal["morning", "afternoon"]


@app.get("/api/booking")
def booking(request: Request):
    with store() as con:
        saved = visitor(con, request)["booking"]
    return {"data": json.loads(saved) if saved else None}


@app.post("/api/booking")
def book(trip: Booking, request: Request):
    today = taipei_today()
    with store() as con:
        token = visitor(con, request)["token"]
        if not today - timedelta(days=1) <= trip.date <= today + timedelta(days=MAX_DAYS_AHEAD):
            raise HTTPException(400, "Choose a date from today up to one year ahead.")
        a = attraction(trip.attractionId)["data"]
        data = {"attraction": {"id": a["id"], "name": a["name"], "address": a["address"], "image": a["images"][0]},
                "date": trip.date.isoformat(), "time": trip.time, "price": PRICES[trip.time]}
        con.execute("update original set booking = ? where token = ?", [json.dumps(data), token])
    return {"ok": True}


@app.delete("/api/booking")
def unbook(request: Request):
    with store() as con:
        con.execute("update original set booking = null where token = ?", [visitor(con, request)["token"]])
    return {"ok": True}


@app.post("/api/orders")
def order(request: Request):
    """Nothing is sent to a payment service. The booking becomes a demo order."""
    with store() as con:
        me = visitor(con, request)
        if not me["booking"]:
            raise HTTPException(400, "there is nothing to pay for")
        trip = json.loads(me["booking"])
        number = str(time.time_ns())
        new = {"number": number, "price": trip.pop("price"), "trip": trip, "contact": CONTACT, "status": 1}
        con.execute("update original set booking = null, orders = ? where token = ?", [json.dumps([new, *json.loads(me["orders"])][:10]), me["token"]])
    return {"data": {"number": number, "payment": {"status": 0, "message": "demo payment"}}}


@app.get("/api/orders/history")
def history(request: Request):
    with store() as con:
        orders = json.loads(visitor(con, request)["orders"])
    return [{"data": o} for o in orders] or {"data": None}


@app.get("/api/order/{number}")
def one_order(number: str, request: Request):
    with store() as con:
        for o in json.loads(visitor(con, request)["orders"]):
            if o["number"] == number:
                return {"data": o}
    raise HTTPException(400, "This order does not exist, or it has expired.")


@app.get("/photos", response_class=HTMLResponse)
def photos():
    link = lambda url, text: f'<a href="{escape(url)}">{escape(text)}</a>' if url else escape(text or "")
    items = "".join(f"<li>{escape(p['name'])}: {link(p['photo_page'], p['photo_author'])}, {link(p['photo_licence_url'], p['photo_licence'])}. {escape(p['photo_note'] or '')}</li>"
                    for p in fetch("select * from attraction order by name"))
    return ('<!DOCTYPE html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Photo credits</title>'
            '<link rel="stylesheet" href="/shared/fonts.css"><body style="font:16px/1.6 Inter,system-ui;max-width:760px;margin:40px auto;padding:0 20px"><h1>Photo credits</h1><p>All photos come from Wikimedia Commons. '
            f'<a href="{PATH}/">Back to Taipei Day Trip</a></p><ul>{items}</ul>')


page = lambda name: lambda: FileResponse(PAGES / f"{name}.html")
for address, name in {"/": "index", "/attraction/{number}": "attraction", "/booking": "booking", "/thankyou": "thankyou", "/history_orders": "history_orders"}.items():
    app.add_api_route(address, page(name))
app.mount("/static", StaticFiles(directory=PAGES / "static"))
