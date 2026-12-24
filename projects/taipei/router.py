"""Taipei Day Trip: browse sights, fill a cart and place a demo order.

Sights are read from data.duckdb. Carts and orders are kept in SQLite for 24 hours,
under a random cookie. No account, name, email or payment data is ever asked for or stored.
"""

import json
import os
import re
import secrets
import sqlite3
import time
from contextlib import contextmanager
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Annotated, Literal

import duckdb
from fastapi import APIRouter, HTTPException, Query, Request, Response
from fastapi import Path as PathParam
from pydantic import BaseModel, ConfigDict

HERE = Path(__file__).resolve().parent
PRICES = {"morning": 2000, "afternoon": 2500}  # NTD, as in the original
PAGE_SIZE = 12
COOKIE = "taipei_session"
TOKEN = re.compile(r"^[A-Za-z0-9_-]{32}$")
LIFETIME = 24 * 60 * 60
MAX_CART, MAX_ORDERS, MAX_SESSIONS, MAX_DAYS_AHEAD = 10, 10, 2000, 365
TAIPEI = timezone(timedelta(hours=8))  # Taiwan has no daylight saving time

router = APIRouter()
sights = duckdb.connect(str(HERE / "data.duckdb"), read_only=True)

LIST_COLUMNS = "id, name, category, station, photo_small, photo_alt, photo_note, photo_page, photo_author, photo_licence, photo_licence_url"
Id = Annotated[int, PathParam(ge=1, le=10**6)]


# Sights


def fetch(sql: str, params: list) -> list[dict]:
    result = sights.cursor().execute(sql, params)
    names = [c[0] for c in result.description]
    return [dict(zip(names, row)) for row in result.fetchall()]


@router.get("/attractions")
def attractions(
    keyword: Annotated[str, Query(max_length=60)] = "",
    station: Annotated[str, Query(max_length=60)] = "",
    category: Annotated[str, Query(max_length=60)] = "",
    page: Annotated[int, Query(ge=0, le=100)] = 0,
):
    """Search in names and stations, as the original did. 12 sights a page."""
    where, params = [], []
    if keyword.strip():
        where.append(
            "(contains(lower(name), lower(?)) OR contains(lower(coalesce(station, '')), lower(?)))"
        )
        params += [keyword.strip()] * 2
    for column, value in (("station", station), ("category", category)):
        if value:
            where.append(f"{column} = ?")
            params.append(value)
    condition = "WHERE " + " AND ".join(where) if where else ""
    total = fetch(f"SELECT count(*) AS n FROM attraction {condition}", params)[0]["n"]
    data = fetch(
        f"SELECT {LIST_COLUMNS} FROM attraction {condition} ORDER BY rowid LIMIT ? OFFSET ?",
        params + [PAGE_SIZE, page * PAGE_SIZE],
    )
    return {
        "data": data,
        "total": total,
        "nextPage": page + 1 if total > (page + 1) * PAGE_SIZE else None,
    }


@router.get("/attractions/{sight_id}")
def attraction(sight_id: Id):
    found = fetch("SELECT * FROM attraction WHERE id = ?", [sight_id])
    if not found:
        raise HTTPException(404, "This sight does not exist.")
    today = taipei_today()
    return {
        "data": found[0],
        "booking": {
            "prices": PRICES,
            "firstDate": today,
            "lastDate": today + timedelta(days=MAX_DAYS_AHEAD),
        },
    }


@router.get("/stations")
def stations():
    """Metro stations, the one with the most sights first."""
    return {
        "data": fetch(
            "SELECT station AS name, count(*) AS sights FROM attraction WHERE station IS NOT NULL GROUP BY station ORDER BY sights DESC, name",
            [],
        )
    }


@router.get("/categories")
def categories():
    return {
        "data": fetch(
            "SELECT category AS name, count(*) AS sights FROM attraction GROUP BY category ORDER BY sights DESC, name",
            [],
        )
    }


# Cart and demo orders


def taipei_today() -> date:
    return datetime.now(TAIPEI).date()


@contextmanager
def store():
    """One SQLite connection and one write transaction per request."""
    folder = Path(os.environ.get("DATA_DIR") or HERE / ".runtime")
    folder.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(folder / "taipei.sqlite", timeout=5, isolation_level=None)
    try:
        con.row_factory = sqlite3.Row
        con.executescript("""
            PRAGMA foreign_keys = ON;
            CREATE TABLE IF NOT EXISTS session (token TEXT PRIMARY KEY, created INTEGER NOT NULL);
            CREATE TABLE IF NOT EXISTS cart (
                id INTEGER PRIMARY KEY, token TEXT NOT NULL REFERENCES session ON DELETE CASCADE,
                sight INTEGER NOT NULL, day TEXT NOT NULL, slot TEXT NOT NULL, UNIQUE (token, sight, day, slot));
            CREATE TABLE IF NOT EXISTS orders (
                number TEXT PRIMARY KEY, token TEXT NOT NULL REFERENCES session ON DELETE CASCADE,
                created INTEGER NOT NULL, total INTEGER NOT NULL, items TEXT NOT NULL);
            CREATE INDEX IF NOT EXISTS orders_token ON orders (token);
        """)
        con.execute("BEGIN IMMEDIATE")
        con.execute(
            "DELETE FROM session WHERE created <= ?", [int(time.time()) - LIFETIME]
        )
        yield con
        con.execute("COMMIT")
    finally:
        con.close()  # an open transaction is rolled back


def current(con, request: Request) -> str | None:
    """The visitor's session, only if the cookie names one that still exists."""
    token = request.cookies.get(COOKIE, "")
    if (
        TOKEN.match(token)
        and con.execute("SELECT 1 FROM session WHERE token = ?", [token]).fetchone()
    ):
        return token
    return None


def start(con, request: Request, response: Response) -> str:
    token = secrets.token_urlsafe(24)
    con.execute("INSERT INTO session VALUES (?, ?)", [token, int(time.time())])
    con.execute(
        "DELETE FROM session WHERE token NOT IN (SELECT token FROM session ORDER BY created DESC, rowid DESC LIMIT ?)",
        [MAX_SESSIONS],
    )
    https = (
        request.url.scheme == "https"
        or request.headers.get("x-forwarded-proto") == "https"
    )
    response.set_cookie(
        COOKIE,
        token,
        max_age=LIFETIME,
        path="/api/taipei",
        httponly=True,
        samesite="lax",
        secure=https,
    )
    return token


def cart_items(con, token: str | None) -> list[dict]:
    lines = con.execute(
        "SELECT id, sight, day, slot FROM cart WHERE token = ? ORDER BY day, slot DESC, id",
        [token],
    ).fetchall()
    if not lines:
        return []
    ids = list({x["sight"] for x in lines})
    known = {
        x["id"]: x
        for x in fetch(
            f"SELECT {LIST_COLUMNS}, address FROM attraction WHERE id IN ({', '.join('?' * len(ids))})",
            ids,
        )
    }
    return [
        {
            "id": x["id"],
            "date": x["day"],
            "time": x["slot"],
            "price": PRICES[x["slot"]],
            "attraction": known[x["sight"]],
        }
        for x in lines
        if x["sight"] in known
    ]


def cart_view(con, token: str | None) -> dict:
    items = cart_items(con, token)
    return {"items": items, "total": sum(x["price"] for x in items), "limit": MAX_CART}


def order_view(row) -> dict:
    return {
        "number": row["number"],
        "placed": datetime.fromtimestamp(row["created"], timezone.utc),
        "total": row["total"],
        "items": json.loads(row["items"]),
    }


class Trip(BaseModel):
    model_config = ConfigDict(extra="forbid")
    attraction_id: int
    date: date
    time: Literal["morning", "afternoon"]


@router.get("/cart")
def get_cart(request: Request):
    with store() as con:
        return cart_view(con, current(con, request))


@router.post("/cart", status_code=201)
def add_to_cart(trip: Trip, request: Request, response: Response):
    today = taipei_today()
    if trip.date < today:
        raise HTTPException(400, "Choose a date that is not in the past.")
    if trip.date > today + timedelta(days=MAX_DAYS_AHEAD):
        raise HTTPException(400, "Choose a date within the next year.")
    if not 0 < trip.attraction_id <= 10**6 or not fetch(
        "SELECT 1 AS n FROM attraction WHERE id = ?", [trip.attraction_id]
    ):
        raise HTTPException(404, "This sight does not exist.")
    with store() as con:
        token = current(con, request) or start(con, request, response)
        if (
            con.execute(
                "SELECT count(*) FROM cart WHERE token = ?", [token]
            ).fetchone()[0]
            >= MAX_CART
        ):
            raise HTTPException(409, f"The cart holds at most {MAX_CART} trips.")
        try:
            con.execute(
                "INSERT INTO cart (token, sight, day, slot) VALUES (?, ?, ?, ?)",
                [token, trip.attraction_id, trip.date.isoformat(), trip.time],
            )
        except sqlite3.IntegrityError:
            raise HTTPException(409, "This trip is already in your cart.")
        return cart_view(con, token)


@router.delete("/cart/{item_id}")
def remove_from_cart(item_id: Id, request: Request):
    with store() as con:
        token = current(con, request)
        if not con.execute(
            "DELETE FROM cart WHERE id = ? AND token = ?", [item_id, token]
        ).rowcount:
            raise HTTPException(404, "This trip is not in your cart.")
        return cart_view(con, token)


@router.post("/orders", status_code=201)
def place_order(request: Request):
    """Turns the cart into a demo order. Nothing is charged and nothing is booked."""
    with store() as con:
        token = current(con, request)
        items = cart_items(con, token)
        if not items:
            raise HTTPException(400, "Your cart is empty.")
        if items[0]["date"] < taipei_today().isoformat():
            raise HTTPException(
                400, "A trip in your cart is now in the past. Remove it first."
            )
        if (
            con.execute(
                "SELECT count(*) FROM orders WHERE token = ?", [token]
            ).fetchone()[0]
            >= MAX_ORDERS
        ):
            raise HTTPException(
                409, f"This demo keeps at most {MAX_ORDERS} orders per visitor."
            )
        lines = [
            {
                "attractionId": x["attraction"]["id"],
                "name": x["attraction"]["name"],
                "address": x["attraction"]["address"],
                "date": x["date"],
                "time": x["time"],
                "price": x["price"],
            }
            for x in items
        ]
        number = f"DEMO-{secrets.token_hex(4).upper()}"
        con.execute(
            "INSERT INTO orders VALUES (?, ?, ?, ?, ?)",
            [
                number,
                token,
                int(time.time()),
                sum(x["price"] for x in items),
                json.dumps(lines),
            ],
        )
        con.execute("DELETE FROM cart WHERE token = ?", [token])
        return order_view(
            con.execute("SELECT * FROM orders WHERE number = ?", [number]).fetchone()
        )


@router.get("/orders")
def orders(request: Request):
    with store() as con:
        return {
            "data": [
                order_view(x)
                for x in con.execute(
                    "SELECT * FROM orders WHERE token = ? ORDER BY created DESC, rowid DESC",
                    [current(con, request)],
                )
            ]
        }


@router.get("/orders/{number}")
def order(
    number: Annotated[str, PathParam(pattern=r"^DEMO-[0-9A-F]{8}$")], request: Request
):
    with store() as con:
        row = con.execute(
            "SELECT * FROM orders WHERE number = ? AND token = ?",
            [number, current(con, request)],
        ).fetchone()
        if not row:
            raise HTTPException(404, "This order does not exist, or it has expired.")
        return order_view(row)
