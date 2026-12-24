"""Window maths for the Bitcoin page. No network and no storage here, so it is easy to test.

The rules follow the Flink job in Crypto-Insights (MovingAverageCounter, VwapAgg, VwapWindow):
event time, VWAP = sum(price * quantity) / sum(quantity) with 8 decimals rounded half up,
2 seconds of waiting for trades that arrive out of order, 1 more second in which a late trade
still corrects a window. One difference: the Flink windows slide every second, these do not overlap.
"""
from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal

SIZE = 10_000  # ms, length of a window
OUT_OF_ORDER = 2_000  # ms, how long a window waits for trades that arrive out of order
LATENESS = 1_000  # ms, how long after that a late trade still updates the window
SCALE = Decimal("0.00000001")

FIT = 360  # the model is fitted on at most this many changes (one hour)
MIN_FIT = 30


@dataclass(slots=True)
class Window:
    start: int  # ms, event time
    vwap: float | None
    qty: float
    n: int
    seconds: int  # how many of the 10 seconds had a trade
    last: float | None  # price of the last trade
    latency: int | None = None  # ms from the last trade in the window to the result; unknown for history
    live: bool = False
    pred: float | None = None  # made from earlier windows only


def divide(pq: Decimal, qty: Decimal) -> float | None:
    return float((pq / qty).quantize(SCALE, ROUND_HALF_UP)) if qty else None


@dataclass(slots=True)
class Acc:
    pq: Decimal = Decimal(0)
    qty: Decimal = Decimal(0)
    n: int = 0
    max_ts: int = -1
    last: float | None = None
    seconds: set = field(default_factory=set)
    fired: bool = False

    def add(self, ts, price, qty):
        self.n += 1
        self.seconds.add(ts // 1000)
        if price is not None and qty is not None:
            self.pq += price * qty
            self.qty += qty
            if ts >= self.max_ts:
                self.last = float(price)
        self.max_ts = max(self.max_ts, ts)

    def result(self, start, now) -> Window:
        return Window(start, divide(self.pq, self.qty), float(self.qty), self.n, len(self.seconds), self.last, now - self.max_ts, True)


class Windower:
    """Tumbling event-time windows. add() returns the windows that this trade closed or corrected."""

    def __init__(self, first=0):
        self.first = first  # windows that start before this are incomplete and are ignored
        self.open: dict[int, Acc] = {}
        self.watermark = -1
        self.dropped = 0  # trades that came too late

    def add(self, ts: int, price: Decimal | None, qty: Decimal | None, now: int) -> list[Window]:
        out = []
        start = ts - ts % SIZE
        if start >= self.first:
            last_ms = start + SIZE - 1
            if last_ms + LATENESS <= self.watermark:
                self.dropped += 1
                return out
            acc = self.open.setdefault(start, Acc())
            acc.add(ts, price, qty)
            if last_ms <= self.watermark:  # already closed: send the corrected result again
                acc.fired = True
                out.append(acc.result(start, now))
        self.watermark = max(self.watermark, ts - OUT_OF_ORDER - 1)
        for start in sorted(self.open):
            acc, last_ms = self.open[start], start + SIZE - 1
            if last_ms <= self.watermark and not acc.fired:
                acc.fired = True
                out.append(acc.result(start, now))
            if last_ms + LATENESS <= self.watermark:
                del self.open[start]
        return out

    def current(self) -> Window | None:
        """The newest window that is still filling."""
        starts = [s for s, a in self.open.items() if not a.fired]
        return self.open[max(starts)].result(max(starts), 0) if starts else None


def from_seconds(rows) -> list[Window]:
    """True VWAP windows from Binance 1-second candles.

    Each candle carries the quantity (5), sum(price * quantity) (7) and the number of trades (8),
    so adding ten of them gives the same result as adding the trades. The last window is left out
    if the candles do not reach its end.
    """
    groups: dict[int, Acc] = {}
    for r in rows:
        if r[8]:
            a = groups.setdefault(r[0] - r[0] % SIZE, Acc())
            a.pq += Decimal(r[7])
            a.qty += Decimal(r[5])
            a.n += r[8]
            a.seconds.add(r[0] // 1000)
            a.last = float(r[4])
    end = rows[-1][0] + 1000 if rows else 0
    return [Window(s, divide(a.pq, a.qty), float(a.qty), a.n, len(a.seconds), a.last) for s, a in sorted(groups.items()) if s + SIZE <= end]


def _follows(a: Window, b: Window) -> bool:
    return b.start == a.start + SIZE and a.vwap is not None and b.vwap is not None


def predict(history: list[Window]) -> float | None:
    """VWAP of the window after history[-1]: last value + a * last change + b * the change before it.

    a and b are least squares fits on the changes of the last hour. Only `history` is used.
    """
    h = history[-(FIT + 3):]
    change = [b.vwap - a.vwap if _follows(a, b) else None for a, b in zip(h, h[1:])]
    if len(change) < 2 or change[-1] is None or change[-2] is None:
        return None
    s11 = s12 = s22 = s1y = s2y = 0.0
    n = 0
    for x2, x1, y in zip(change, change[1:], change[2:]):
        if x1 is None or x2 is None or y is None:
            continue
        n += 1
        s11 += x1 * x1
        s12 += x1 * x2
        s22 += x2 * x2
        s1y += x1 * y
        s2y += x2 * y
    if n < MIN_FIT:
        return None
    det = s11 * s22 - s12 * s12
    if det <= 1e-9 * s11 * s22:  # the price hardly moved: nothing to fit
        return h[-1].vwap
    a, b = (s1y * s22 - s2y * s12) / det, (s2y * s11 - s1y * s12) / det
    return h[-1].vwap + a * change[-1] + b * change[-2]


def extend(history: list[Window], batch: list[Window]) -> list[Window]:
    """A new list with the batch added. A corrected window replaces the old one but keeps its prediction."""
    out = list(history)
    for w in batch:
        if out and w.start <= out[-1].start:
            for i in range(len(out) - 1, max(-1, len(out) - 4), -1):
                if out[i].start == w.start:
                    w.pred = out[i].pred
                    out[i] = w
            continue
        w.pred = predict(out) if out and w.start == out[-1].start + SIZE else None
        out.append(w)
    return out


def score(windows: list[Window]) -> dict | None:
    """Mean absolute error of three guesses over the same windows, and how often the model got the direction right."""
    model = same = last = 0.0
    n = moved = right = 0
    for a, b in zip(windows, windows[1:]):
        if _follows(a, b) and b.pred is not None:
            n += 1
            model += abs(b.vwap - b.pred)
            same += abs(b.vwap - a.vwap)
            last += abs(b.vwap - a.last)
            if b.vwap != a.vwap:
                moved += 1
                right += (b.pred - a.vwap) * (b.vwap - a.vwap) > 0
    return {"n": n, "model": round(model / n, 4), "same": round(same / n, 4), "last": round(last / n, 4), "right": round(right / moved, 4) if moved else None} if n else None
