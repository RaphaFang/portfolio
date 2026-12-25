"""Checks the numbers in the report, the examples on the page, and that the word pushes add up."""
import math
import re
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from projects.texttrace.router import router

app = FastAPI()
app.include_router(router)
client = TestClient(app)
PAGE = (Path(__file__).parent / "page/page.js").read_text()


def example(name):
    return re.search(r"\n" + name + r":\{.*?text:`(.*?)`", PAGE, re.S)[1].replace("\\n", "\n")


def read(text):
    r = client.post("/read", json={"text": text})
    assert r.status_code == 200
    return r.json()


def test_matches_report():
    c = client.get("/checked").json()
    assert sum(map(sum, c["written"]["texts"])) == 59039
    assert round(c["written"]["right"], 2) == 0.97 and round(c["model"]["right"], 2) == 0.81
    assert c["written"]["texts"][0] == [14648, 544]  # texts by people: 544 called AI
    polish = c["task"]["texts"][0]
    assert [round(n / sum(polish), 2) for n in polish[:2]] == [0.52, 0.41]
    assert [round(s["wrong"], 3) for s in c["sources"]][0] == 0.048


@pytest.mark.parametrize("name, low, high", [("alice", 0, 0.1), ("ai", 0.9, 1), ("mixed", 0.1, 0.5)])
def test_examples_do_what_the_page_says(name, low, high):
    assert low <= read(example(name))["ai"][-1] <= high


@pytest.mark.parametrize("name, answer", [("alice", 0.0022), ("ai", 0.9965), ("mixed", 0.3763)])
def test_same_answers_as_scikit_learn(name, answer):
    """The answers of the original program. The site does the same sums with numpy, which keeps the image small."""
    assert read(example(name))["ai"][-1] == pytest.approx(answer, abs=0.0002)


def test_ai_example_names_the_wrong_model():
    d = read(example("ai"))
    assert d["order"]["models"][max(range(6), key=d["models"][-1].__getitem__)] != "claude"


def test_pushes_add_up_to_the_answer():
    d = read(example("mixed"))
    p = d["ai"][-1]
    assert sum(d["push"]) == pytest.approx(math.log(p / (1 - p)), abs=0.02)


def test_long_odd_and_empty_texts():
    d = read("word " * 700)
    assert len(d["words"]) == len(d["ai"]) == len(d["push"]) == 600 and d["total"] == 700
    assert read("Hi 😀\n\nthere")["breaks"] == [0, 0, 2]
    assert client.post("/read", json={"text": "  \n"}).status_code == 422
    assert client.post("/read", json={"text": "a" * 8001}).status_code == 422


def test_link_to_the_full_app(monkeypatch):
    from fastapi.testclient import TestClient
    from projects.texttrace import original

    c = TestClient(original.app, follow_redirects=False)
    monkeypatch.setattr(original, "CHECK", "http://127.0.0.1:9")
    r = c.get("/")
    assert r.status_code == 503 and "not running" in r.text
    monkeypatch.setattr(original.urllib.request, "urlopen", lambda *a, **k: open("/dev/null"))
    assert c.get("/").headers["location"] == original.LOCAL
