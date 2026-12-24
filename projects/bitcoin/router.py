"""Live Bitcoin prices and alerts: Binance trades > 10-second windows > minutes > DuckDB > Server-Sent Events.

Everything runs in the web process. If Binance cannot be reached the page keeps working with the
stored windows and the task keeps trying. Run a single uvicorn worker: DuckDB allows one writer.
"""
import asyncio
import json
import logging
import os
import random
import time
import urllib.request
from bisect import bisect_left
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager
from dataclasses import astuple
from decimal import Decimal
from pathlib import Path
from typing import Annotated, Literal

import duckdb
import numpy as np
import websockets
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import StreamingResponse
from pydantic import BeforeValidator

from .alerts import AVERAGE, AVERAGES, BASE, LIMIT, MINUTE, after, find, measure, series
from .vwap import OUT_OF_ORDER, SIZE, Window, Windower, extend, from_seconds, minute

log = logging.getLogger("bitcoin")
HOUR = 3_600_000
KEEP = 24 * HOUR
SEED = 6 * HOUR  # how many 10-second windows are fetched when nothing is stored
SHOWN = 7 * 1440  # minutes of alerts on the page. Each one needs the BASE minutes before it
KEEP_MINUTES = (SHOWN + BASE + max(AVERAGES) + 60) * MINUTE
MAX_STREAMS = 200
STREAM_SECONDS = 1800  # a stream ends after this; the browser reconnects by itself
# The second pair serves the same public market data and is tried when the first one fails.
HOSTS = [("https://api.binance.com", "wss://stream.binance.com:9443"), ("https://data-api.binance.vision", "wss://data-stream.binance.vision")]
if os.getenv("BINANCE_REST") and os.getenv("BINANCE_WS"):
    HOSTS = [(os.environ["BINANCE_REST"], os.environ["BINANCE_WS"])]


def now_ms() -> int:
    return time.time_ns() // 1_000_000


class Store:
    """The only writer to the DuckDB file. Always called from one thread."""

    def __init__(self):
        self.con, self.kind = None, "none"

    def open(self) -> tuple[list[Window], dict]:
        folder = Path(os.getenv("DATA_DIR") or Path(__file__).parent / ".runtime")
        options = {"threads": 1, "memory_limit": "128MB"}
        try:
            folder.mkdir(parents=True, exist_ok=True)
            self.con, self.kind = duckdb.connect(str(folder / "bitcoin.duckdb"), config=options), "file"
            return self._load()
        except (duckdb.Error, OSError) as e:  # locked by another process, damaged or not writable
            log.warning("DuckDB file not available, keeping windows in memory: %s", e)
            self.close()
            self.con, self.kind = duckdb.connect(":memory:", config=options), "memory"
            return self._load()

    def _load(self):
        self.con.execute("drop table if exists windows")  # an older form, with guesses
        self.con.execute(
            "create table if not exists ten_seconds(start bigint primary key, vwap double, qty double, n integer,"
            " seconds integer, last double, latency integer, live boolean)"
        )
        self.con.execute("create table if not exists minutes(start bigint primary key, price double, qty double)")
        windows = self.con.execute("select * from ten_seconds where start >= ? order by start", [now_ms() - KEEP]).fetchall()
        minutes = self.con.execute("select * from minutes where start >= ?", [now_ms() - KEEP_MINUTES]).fetchall()
        return [Window(*r) for r in windows], {start: (price, qty) for start, price, qty in minutes}

    def save(self, windows: list[Window], minutes: dict):
        try:
            self.con.execute("begin")
            if windows:
                self.con.executemany("insert or replace into ten_seconds values (?,?,?,?,?,?,?,?)", [astuple(w) for w in windows])
                self.con.execute("delete from ten_seconds where start < ?", [now_ms() - KEEP])
            if minutes:
                self.con.execute("insert or replace into minutes select unnest(?::bigint[]), unnest(?::double[]), unnest(?::double[])", [list(minutes), *map(list, zip(*minutes.values()))])
                self.con.execute("delete from minutes where start < ?", [now_ms() - KEEP_MINUTES])
            self.con.execute("commit")
        except duckdb.Error as e:
            log.warning("Could not store %d windows and %d minutes: %s", len(windows), len(minutes), e)
            try:
                self.con.execute("rollback")
            except duckdb.Error:
                pass

    def close(self):
        if self.con:
            self.con.close()
            self.con = None


class Feed:
    def __init__(self):
        self.windows: list[Window] = []
        self.minutes: dict[int, tuple[float, float]] = {}  # start > average price, amount
        self.state = "starting"  # starting, live, reconnecting
        self.price = self.price_at = None
        self.windower = None
        self.streams: set[asyncio.Queue] = set()
        self.store = Store()
        self.db = ThreadPoolExecutor(1, "bitcoin-db")

    def in_db(self, fn, *args):
        return asyncio.get_running_loop().run_in_executor(self.db, fn, *args)

    # ---- Binance ----
    async def run(self):
        try:
            self.windows, self.minutes = await self.in_db(self.store.open)
        except Exception:
            log.exception("Could not open any storage")
        failures = host = 0
        while True:
            rest, ws = HOSTS[host % len(HOSTS)]
            started = time.monotonic()
            try:
                await self.backfill(rest, now_ms() - OUT_OF_ORDER)
                await self.fill_minutes(rest, now_ms())
            except Exception as e:
                log.warning("No history from %s: %s", rest, e)
            try:
                await self.listen(rest, ws)
            except Exception as e:
                log.warning("Trade stream %s ended: %s", ws, repr(e))
            self.state, self.windower = "reconnecting", None
            if time.monotonic() - started > 120:  # it worked for a while, so start again quickly
                failures = 0
            else:
                failures, host = failures + 1, host + 1
            await asyncio.sleep(min(60, 2**failures) * random.uniform(0.7, 1.3))

    async def listen(self, rest, ws):
        async with websockets.connect(f"{ws}/ws/btcusdt@trade", open_timeout=10, ping_interval=20, ping_timeout=20, close_timeout=3, max_queue=4096) as sock:
            windower, gap = None, True
            while True:
                async with asyncio.timeout(30):  # Bitcoin always trades: silence means a dead connection
                    t = json.loads(await sock.recv())
                ts = t.get("T") or t.get("E")
                if not ts:
                    continue
                if windower is None:  # the window we joined halfway comes from the REST API instead
                    self.windower = windower = Windower(ts - ts % SIZE + SIZE)
                price, qty = (Decimal(t[k]) if t.get(k) else None for k in "pq")
                if price is not None:
                    self.price, self.price_at = float(price), ts
                self.state = "live"
                closed = windower.add(ts, price, qty, now_ms())
                if gap and ts >= windower.first + OUT_OF_ORDER + 500:
                    gap = False
                    try:
                        await self.backfill(rest, windower.first)
                        await self.fill_minutes(rest, windower.first)
                    except Exception as e:
                        log.warning("Gap before the live windows stays open: %s", e)
                if closed:
                    await self.push(closed)

    async def backfill(self, rest, until):
        """Fill the time from the last stored window up to `until` with 1-second candles."""
        until -= until % SIZE
        start = until - SEED
        if self.windows:
            start = max(start, self.windows[-1].start + SIZE)
        while start < until:
            url = f"{rest}/api/v3/klines?symbol=BTCUSDT&interval=1s&limit=1000&startTime={start}&endTime={until - 1}"
            rows = await asyncio.to_thread(self.get, url)
            await self.push(from_seconds(rows))
            start += 1000 * 1000

    async def fill_minutes(self, rest, until):
        """Get the finished minutes that are missing before `until` from 1-minute candles."""
        until -= until % MINUTE
        first = until - KEEP_MINUTES
        first = next((m for m in range(first, until, MINUTE) if m not in self.minutes), until)
        urls = [f"{rest}/api/v3/klines?symbol=BTCUSDT&interval=1m&limit=1000&startTime={s}&endTime={until - 1}" for s in range(first, until, 1000 * MINUTE)]
        new = {}
        for i in range(0, len(urls), 6):
            for rows in await asyncio.gather(*(asyncio.to_thread(self.get, u) for u in urls[i:i + 6])):
                new |= {r[0]: (float(r[7]) / float(r[5]), float(r[5])) for r in rows if float(r[5]) and r[0] < until}
        await self.push_minutes(new)

    async def push_minutes(self, new):
        if not new:
            return
        oldest = now_ms() - KEEP_MINUTES
        self.minutes = {start: v for start, v in (self.minutes | new).items() if start >= oldest}
        if self.store.con:
            await self.in_db(self.store.save, [], new)
        if self.streams:
            self.send("minute", {"start": max(new)})

    @staticmethod
    def get(url):
        with urllib.request.urlopen(url, timeout=10) as r:
            return json.load(r)

    async def push(self, batch):
        if not batch:
            return
        self.windows = extend(self.windows, batch)
        cut = bisect_left(self.windows, now_ms() - KEEP, key=lambda w: w.start)
        self.windows = self.windows[cut:]
        starts = {w.start for w in batch}
        kept = [w for w in self.windows[-len(batch) - 5:] if w.start in starts]
        if kept and self.store.con:
            await self.in_db(self.store.save, kept, {})
        if self.streams:
            self.send("windows", {"rows": [row(w) for w in kept]})
        # The last window of a minute finishes it, and a late trade can still correct it
        done = self.windows[-1].start + SIZE if self.windows else 0
        ended = {w.start - w.start % MINUTE for w in batch if w.live}
        await self.push_minutes({m: v for m in ended if m + MINUTE <= done and (v := minute(self.windows, m))})

    # ---- Page ----
    def since(self, minutes):
        return self.windows[bisect_left(self.windows, now_ms() - minutes * 60_000, key=lambda w: w.start):]

    def alerts(self, average, limit, hours):
        """The alerts of the last seven days with these settings, and the price with its usual range."""
        start, price, qty = series(self.minutes)
        mean, usual = measure(price, qty, average)
        known = np.flatnonzero(~np.isnan(usual))
        if not len(known):
            return {"ready": False}
        first = max(int(known[0]), len(price) - SHOWN)
        at = find(price, mean, usual, limit)
        at = at[at >= first]
        every = {6: 1, 24: 2, 168: 10}[hours]
        rows = np.arange(len(price) - 1, max(first, len(price) - hours * 60) - 1, -every)[::-1]
        band = limit * usual * mean
        away = price / mean - 1
        table = lambda places, *columns: [[int(start[i]), *(None if np.isnan(c[i]) else round(float(c[i]), 5) for c in columns)] for i in places]
        moved = np.full(len(price), np.nan)
        moved[at] = after(price, at)
        normal = np.abs(after(price, np.arange(first, len(price))))
        last = len(price) - 1
        return {
            "ready": True, "every": every, "rows": table(rows, price, mean, mean - band, mean + band),
            "alerts": table(at, price, away, away / usual, moved), "days": round((len(price) - first) / 1440, 1),
            "now": {"start": int(start[-1]), "price": float(price[-1]), "average": float(mean[-1]), "away": float(away[-1]), "usual": float(usual[-1]), "times": float(abs(away[-1]) / usual[-1])},
            "normal": float(np.nanmedian(normal)) if last - first > 60 else None,
        }

    def status(self):
        cur = self.windower.current() if self.windower else None
        return {"state": self.state, "price": self.price, "at": self.price_at, "filling": {"start": cur.start, "vwap": cur.vwap, "n": cur.n} if cur else None}

    def send(self, event, data):
        text = message(event, data)
        for q in list(self.streams):
            try:
                q.put_nowait(text)
            except asyncio.QueueFull:  # the reader stopped reading: end its stream
                self.streams.discard(q)
                while not q.empty():
                    q.get_nowait()
                q.put_nowait(None)

    async def tick(self):
        while True:
            await asyncio.sleep(1)
            if self.streams:
                self.send("now", self.status())


def message(event, data) -> str:
    return f"event: {event}\ndata: {json.dumps(data, separators=(',', ':'))}\n\n"


COLUMNS = ["start", "vwap", "n", "qty", "latency", "last"]


def row(w: Window):
    return [w.start, w.vwap and round(w.vwap, 2), w.n, round(w.qty, 5), w.latency, w.last]


feed = Feed()


@asynccontextmanager
async def lifespan(_):
    tasks = [asyncio.create_task(feed.run()), asyncio.create_task(feed.tick())]
    try:
        yield
    finally:
        for t in tasks:
            t.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        await feed.in_db(feed.store.close)
        feed.db.shutdown()


router = APIRouter(lifespan=lifespan)


@router.get("/windows")
async def windows(minutes: int = Query(60, ge=1, le=1440)):
    """The 10-second windows of the last minutes, oldest first."""
    rows = feed.since(minutes)
    return {**feed.status(), "columns": COLUMNS, "rows": [row(w) for w in rows]}


@router.get("/alerts")
def alerts(average: Annotated[Literal[15, 60, 240], BeforeValidator(int)] = AVERAGE, limit: float = Query(LIMIT, ge=1.5, le=5), hours: Annotated[Literal[6, 24, 168], BeforeValidator(int)] = 24):
    """Minutes when the price was more than `limit` times its usual distance from its moving average."""
    return feed.alerts(average, limit, hours)


@router.get("/status")
async def status():
    return {**feed.status(), "windows": len(feed.windows), "minutes": len(feed.minutes), "storage": feed.store.kind, "streams": len(feed.streams), "late_trades": feed.windower.dropped if feed.windower else 0}


@router.get("/stream")
async def stream():
    """Server-Sent Events: `now` every second, `windows` when a window closes and `minute` when a minute is complete."""
    if len(feed.streams) >= MAX_STREAMS:
        raise HTTPException(503, "Too many open streams")

    async def events():
        q = asyncio.Queue(30)
        feed.streams.add(q)
        try:
            yield "retry: 5000\n\n" + message("now", feed.status())
            async with asyncio.timeout(STREAM_SECONDS):
                while (text := await q.get()) is not None:
                    yield text
        except TimeoutError:
            pass
        finally:
            feed.streams.discard(q)

    return StreamingResponse(events(), media_type="text/event-stream", headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"})
