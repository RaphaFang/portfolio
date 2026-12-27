"""Tests the alert on 240 days of real prices and writes page/study.json, which the page shows.

Usage: python -m projects.bitcoin.study
The prices are public one-minute candles from Binance. They are not stored.
"""
import json
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

from .alerts import AFTER, AVERAGE, AVERAGES, BASE, LIMIT, MINUTE, after, find, measure

END, DAYS = 1_798_070_400_000, 240  # until 24 December 2026, 00:00 UTC
FROM = END - DAYS * 1440 * MINUTE


def get(start):
    url = f"https://data-api.binance.vision/api/v3/klines?symbol=BTCUSDT&interval=1m&limit=1000&startTime={start}&endTime={END - 1}"
    with urllib.request.urlopen(url, timeout=20) as r:
        return [(k[0], float(k[7]) / float(k[5]) if float(k[5]) else float(k[4]), float(k[5])) for k in json.load(r)]


def main():
    with ThreadPoolExecutor(8) as pool:
        start, price, qty = np.array([k for part in pool.map(get, range(FROM, END, 1000 * MINUTE)) for k in part]).T
    assert len(price) == DAYS * 1440 and (np.diff(start) == MINUTE).all()
    first = max(AVERAGES) + BASE  # the same days for every row
    tested = np.arange(first, len(price) - AFTER)
    normal = np.median(np.abs(after(price, tested)))
    rows = []
    for average in AVERAGES:
        mean, usual = measure(price, qty, average)
        for limit in (2.0, 2.5, 3.0, 3.5, 4.0):
            at = find(price, mean, usual, limit)
            at = at[(at >= first) & (at < len(price) - AFTER)]
            move, side = after(price, at), np.sign(price[at] - mean[at])
            rows.append({"average": average, "limit": limit, "alerts": len(at), "per_day": round(len(at) / len(tested) * 1440, 2),
                         "move": round(float(np.median(np.abs(move))) * 100, 3), "onward": round(float((move * side > 0).mean()), 3)})
    day = lambda ms: time.strftime("%Y-%m-%d", time.gmtime(ms / 1000))
    out = {"from": day(FROM + first * MINUTE), "to": day(END - MINUTE), "days": round(len(tested) / 1440), "normal": round(float(normal) * 100, 3), "chosen": [AVERAGE, LIMIT], "rows": rows}
    (Path(__file__).parent / "page/study.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out))


if __name__ == "__main__":
    main()
