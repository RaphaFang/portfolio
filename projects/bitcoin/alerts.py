"""Finds the minutes when the price is unusually far from its moving average. No network and no storage here.

The same functions run live on the page and in study.py on 240 days of prices.
Every value uses only prices up to its own minute.
"""
import numpy as np

MINUTE = 60_000  # ms
BASE = 7 * 1440  # minutes: "usual" is what the last seven days looked like
QUIET = 60  # minutes without an unusual price before the next alert may come
AFTER = 60  # minutes: how far to look at what happened after an alert
AVERAGES = (15, 60, 240)  # minutes, the first and last are there to compare
AVERAGE, LIMIT = 60, 3.0


def series(minutes: dict[int, tuple[float, float]]):
    """Start times, prices and amounts without gaps. A minute with no trades keeps the price before it."""
    if not minutes:
        return np.empty(0, np.int64), np.empty(0), np.empty(0)
    first, last = min(minutes), max(minutes)
    start = np.arange(first, last + MINUTE, MINUTE)
    price, qty = np.full(len(start), np.nan), np.zeros(len(start))
    at = (np.fromiter(minutes, np.int64, len(minutes)) - first) // MINUTE
    price[at], qty[at] = np.array(list(minutes.values())).T
    known = np.maximum.accumulate(np.where(np.isnan(price), 0, np.arange(len(price))))
    return start, price[known], qty


def measure(price, qty, average=AVERAGE):
    """The moving average, and the usual distance to it.

    average[i] = sum(price * amount) / sum(amount) of the last `average` minutes.
    usual[i] = square root of the mean squared distance (in parts of the average) of the BASE minutes before i.
    """
    n = len(price)
    mean, usual = np.full(n, np.nan), np.full(n, np.nan)
    if n >= average:
        paid, amount = (np.r_[0, v.cumsum()] for v in (price * qty, qty))
        total = amount[average:] - amount[:-average]
        mean[average - 1:] = np.divide(paid[average:] - paid[:-average], total, out=price[average - 1:].copy(), where=total > 1e-9)
    if n > average + BASE:
        squares = np.r_[0, np.nan_to_num((price / mean - 1) ** 2).cumsum()]
        usual[average + BASE:] = np.sqrt(np.maximum(squares[average + BASE:-1] - squares[average:-BASE - 1], 0) / BASE)
    return mean, usual


def find(price, mean, usual, limit=LIMIT):
    """Places of the alerts: the first unusual minute, then nothing until QUIET minutes have been normal."""
    with np.errstate(invalid="ignore"):
        hot = np.flatnonzero(np.abs(price / mean - 1) > limit * usual)
    return hot[np.diff(hot, prepend=-QUIET - 1) > QUIET]


def after(price, places):
    """How the price changed in the hour after each place, as a part of the price. NaN if the hour is not over."""
    out = np.full(len(places), np.nan)
    done = places + AFTER < len(price)
    out[done] = price[places[done] + AFTER] / price[places[done]] - 1
    return out
