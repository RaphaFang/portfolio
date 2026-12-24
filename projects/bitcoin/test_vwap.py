from decimal import Decimal

import pytest

from projects.bitcoin.vwap import MIN_FIT, SIZE, Window, Windower, extend, from_seconds, predict, score

T = 1_700_000_000_000  # a multiple of 10 seconds


def trade(w, at, price="100", qty="1", now=None):
    return w.add(T + at, price and Decimal(price), qty and Decimal(qty), T + at if now is None else T + now)


def series(values, start=T):
    return [Window(start + i * SIZE, v, 1.0, 1, 1, v) for i, v in enumerate(values)]


def test_vwap_is_weighted_by_quantity():
    w = Windower()
    trade(w, 0, "100", "1")
    trade(w, 9_999, "200", "3")
    (r,) = trade(w, 12_000, "999", "1", now=12_050)
    assert (r.start, r.vwap, r.qty, r.n, r.seconds, r.last) == (T, 175.0, 4.0, 2, 2, 200.0)
    assert r.latency == 12_050 - 9_999


def test_rounds_half_up_to_8_decimals():
    w = Windower()
    trade(w, 0, "1", "2")
    trade(w, 1, "2", "1")
    assert trade(w, 12_000)[0].vwap == 1.33333333


def test_boundaries_and_two_second_wait():
    w = Windower()
    trade(w, 9_999)
    assert trade(w, 10_000) == []  # belongs to the next window
    assert trade(w, 11_999) == []  # still waiting for trades out of order
    (r,) = trade(w, 12_000)
    assert (r.start, r.n) == (T, 1)


def test_out_of_order_trade_is_counted():
    w = Windower()
    trade(w, 5_000)
    trade(w, 11_500)
    trade(w, 9_000, "300")
    assert trade(w, 12_000)[0].vwap == 200.0


def test_late_trade_corrects_the_window_then_is_dropped():
    w = Windower()
    trade(w, 5_000, "100")
    assert len(trade(w, 12_000)) == 1
    (fixed,) = trade(w, 9_000, "300")
    assert (fixed.start, fixed.vwap, fixed.n) == (T, 200.0, 2)
    assert trade(w, 13_000) == []
    assert trade(w, 9_500, "900") == [] and w.dropped == 1


def test_first_trade_of_a_closed_window_is_sent_once():
    w = Windower()
    trade(w, 12_500)
    assert [r.start for r in trade(w, 9_000)] == [T]
    assert trade(w, 12_600) == []


def test_empty_windows_give_no_result():
    w = Windower()
    trade(w, 1_000)
    out = trade(w, 45_000)
    assert [r.start for r in out] == [T]
    assert [r.start for r in trade(w, 60_000)] == [T + 40_000]


def test_trade_without_price_counts_but_has_no_vwap():
    w = Windower()
    trade(w, 0, None, None)
    (r,) = trade(w, 12_000)
    assert (r.n, r.qty, r.vwap) == (1, 0.0, None)


def test_window_joined_halfway_is_ignored():
    w = Windower(first=T + SIZE)
    trade(w, 9_000)
    trade(w, 10_500)
    out = trade(w, 22_000)
    assert [r.start for r in out] == [T + SIZE] and w.dropped == 0


def test_current_is_the_filling_window():
    w = Windower()
    assert w.current() is None
    trade(w, 9_000)
    trade(w, 12_000, "50")
    assert (w.current().start, w.current().vwap) == (T + SIZE, 50.0)


def candle(at, qty, quote, n, close="1"):
    return [T + at, "0", "0", "0", close, qty, T + at + 999, quote, n, "0", "0", "0"]


def test_candles_give_the_same_vwap():
    rows = [candle(i * 1000, "0", "0", 0) for i in range(25)]
    rows[0], rows[9] = candle(0, "1", "100", 1, "100"), candle(9_000, "3", "600", 2, "200")
    rows[21] = candle(21_000, "1", "100", 1)
    (r,) = from_seconds(rows)  # second window is empty, third one is not complete
    assert (r.start, r.vwap, r.n, r.seconds, r.last, r.latency) == (T, 175.0, 3, 2, 200.0, None)
    assert from_seconds([]) == []


def alternating(n):
    """Each change is minus one half of the change before it, so the model can be exact."""
    v, d, out = 100.0, 8.0, []
    for i in range(n):
        out.append(v)
        v, d = v + d, -0.5 * d if i % 7 else 8.0
    return out


def test_model_recovers_a_linear_rule():
    values, d = [1000.0, 1010.0, 1004.0], [10.0, -6.0]
    for i in range(80):
        d.append(0.6 * d[-1] - 0.9 * d[-2])
        values.append(values[-1] + d[-1])
    assert predict(series(values[:-1])) == pytest.approx(values[-1], abs=1e-6)


def test_model_needs_enough_connected_history():
    assert predict(series(alternating(MIN_FIT))) is None
    h = series(alternating(200))
    assert predict(h) is not None
    h[-1].start += SIZE  # a gap just before the guess
    assert predict(h) is None


def test_flat_price_predicts_the_same_price():
    assert predict(series([100.0] * 100)) == 100.0


def test_predictions_never_use_later_windows():
    values = alternating(120)
    full = extend([], series(values))
    part = extend([], series(values[:80] + [1.0] * 40))
    assert [w.pred for w in full[:80]] == [w.pred for w in part[:80]]
    assert full[80].pred == part[80].pred  # made before the values differ


def test_correction_keeps_the_prediction():
    h = extend([], series(alternating(60)))
    fix = Window(h[-1].start, 1.0, 2.0, 2, 1, 1.0)
    out = extend(h, [fix])
    assert len(out) == len(h) and out[-1].vwap == 1.0 and out[-1].pred == h[-1].pred


def test_score_uses_the_same_windows_for_every_guess():
    h = series([100.0, 110.0, 130.0, 100.0])
    h[1].last = 125.0
    h[2].pred = 128.0
    h[3].pred = 100.0
    h[3].start += SIZE  # after a gap: not scored
    assert score(h) == {"n": 1, "model": 2.0, "same": 20.0, "last": 5.0, "right": 1.0}
    assert score(h[:1]) is None
