import numpy as np
import pytest

from projects.bitcoin import router
from projects.bitcoin.alerts import AFTER, BASE, MINUTE, QUIET, after, find, measure, series
from projects.bitcoin.vwap import Window

N = BASE + 400


def noisy(n=N, seed=1):
    return 100 + np.random.default_rng(seed).normal(0, .05, n), np.ones(n)


def test_measure_is_the_plain_definition():
    price, qty = noisy()
    qty = np.random.default_rng(2).uniform(.1, 9, N)
    mean, usual = measure(price, qty, 15)
    slow = lambda i: (price[i - 14:i + 1] * qty[i - 14:i + 1]).sum() / qty[i - 14:i + 1].sum()
    i = N - 3
    assert mean[i] == pytest.approx(slow(i)) and np.isnan(mean[13]) and not np.isnan(mean[14])
    away = np.array([price[k] / slow(k) - 1 for k in range(i - BASE, i)])
    assert usual[i] == pytest.approx(np.sqrt((away ** 2).mean()), rel=1e-6)
    assert np.isnan(usual[BASE + 14]) and not np.isnan(usual[BASE + 15])


def test_a_jump_gives_one_alert_and_nothing_later_changes_it():
    price, qty = noisy()
    jump = BASE + 200
    price[jump:] += 2
    mean, usual = measure(price, qty)
    assert find(price, mean, usual).tolist() == [jump]
    short = measure(price[:jump + 1], qty[:jump + 1])
    assert find(price[:jump + 1], *short).tolist() == [jump]


def test_a_new_alert_needs_a_quiet_hour():
    mean, usual, price = np.full(400, 100.0), np.full(400, .01), np.full(400, 100.0)
    price[[10, 11, 11 + QUIET, 12 + 2 * QUIET, 300]] = 110
    assert find(price, mean, usual).tolist() == [10, 12 + 2 * QUIET, 300]


def test_after_waits_for_the_whole_hour():
    price = np.arange(100.0, 200.0)
    got = after(price, np.array([0, 99 - AFTER, 100 - AFTER]))
    assert got[:2] == pytest.approx([AFTER / 100, AFTER / price[99 - AFTER]]) and np.isnan(got[2])


def test_missing_minutes_keep_the_price():
    start, price, qty = series({0: (5.0, 1.0), 3 * MINUTE: (7.0, 2.0)})
    assert start.tolist() == [0, MINUTE, 2 * MINUTE, 3 * MINUTE] and price.tolist() == [5, 5, 5, 7] and qty.tolist() == [1, 0, 0, 2]
    assert len(series({})[0]) == 0


def test_the_answer_for_the_page():
    feed = router.Feed()
    assert feed.alerts(60, 3, 24) == {"ready": False}
    price, _ = noisy(BASE + 3000)
    price[-200:] += 2
    feed.minutes = {i * MINUTE: (p, 1.0) for i, p in enumerate(price)}
    d = feed.alerts(60, 5, 24)  # random noise passes 3 now and then, but not 5
    assert [a[0] // MINUTE for a in d["alerts"]] == [len(price) - 200]
    at, p, away, times, moved = d["alerts"][0]
    assert away == pytest.approx(.02, abs=.002) and times > 5 and moved == pytest.approx(0, abs=.003)
    assert len(d["rows"]) == 720 and d["rows"][-1][0] == d["now"]["start"] and all(low < avg < high for _, _, avg, low, high in d["rows"])


def test_live_windows_make_a_minute_and_are_stored(tmp_path, monkeypatch):
    import asyncio
    monkeypatch.setenv("DATA_DIR", str(tmp_path))
    feed = router.Feed()
    m = router.now_ms() // MINUTE * MINUTE - MINUTE
    asyncio.run(live(feed, m))
    assert feed.minutes == {m: (pytest.approx(102.5), 6.0)}
    again = router.Store()
    windows, minutes = again.open()
    assert again.kind == "file" and len(windows) == 6 and minutes == feed.minutes
    again.close()


async def live(feed, m):
    feed.windows, feed.minutes = await feed.in_db(feed.store.open)
    for i in range(6):
        assert not feed.minutes
        await feed.push([Window(m + i * 10_000, 100.0 + i, 1.0, 1, 1, 100.0, 5, True)])
    await feed.in_db(feed.store.close)


def test_settings_that_do_not_exist():
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    app = FastAPI()
    app.get("/alerts")(router.alerts)
    get = lambda **q: TestClient(app).get("/alerts", params=q).status_code
    assert get() == get(average=15, limit=2.5, hours=168) == 200 and get(average=20) == get(hours=5) == get(limit=0) == get(average="x") == 422
