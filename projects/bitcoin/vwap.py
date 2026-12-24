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


def extend(history: list[Window], batch: list[Window]) -> list[Window]:
    """A new list with the batch added. A corrected window replaces the old one."""
    out = list(history)
    for w in batch:
        if out and w.start <= out[-1].start:
            for i in range(len(out) - 1, max(-1, len(out) - 4), -1):
                if out[i].start == w.start:
                    out[i] = w
        else:
            out.append(w)
    return out


def minute(history: list[Window], start: int) -> tuple[float, float] | None:
    """Average price and amount of the minute at `start`, made from its 10-second windows."""
    parts = [w for w in history[-12:] if start <= w.start < start + 60_000 and w.vwap is not None]
    amount = sum(w.qty for w in parts)
    return (sum(w.vwap * w.qty for w in parts) / amount, amount) if amount else None
