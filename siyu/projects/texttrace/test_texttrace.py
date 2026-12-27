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
HERE = Path(__file__).parent
PAGE = (HERE / "page/examples.js").read_text()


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
    d = read("word " * 1600)
    assert len(d["words"]) == len(d["ai"]) == len(d["push"]) == 1500 and d["total"] == 1600
    assert read("Hi 😀\n\nthere")["breaks"] == [0, 0, 2]
    assert client.post("/read", json={"text": "  \n"}).status_code == 422
    assert client.post("/read", json={"text": "a" * 20001}).status_code == 422


def chosen(**choice):
    r = client.get("/tests", params=choice)
    assert r.status_code == 200
    return r.json()


def test_choosing_test_texts():
    every, checked = chosen(), client.get("/checked").json()
    for question in ("written", "task", "model"):
        assert chosen(question=question)["texts"] == checked[question]["texts"]
    total = lambda d: sum(map(sum, d["texts"]))
    assert total(every) == sum(g["texts"] for g in every["sources"]) == 59039
    # The parts add up to the whole, and a bar says the same as the table for that bar alone
    parts = [chosen(picked=[g["source"]]) for g in every["sources"]]
    assert sum(map(total, parts)) == 59039
    for g, part in zip(every["sources"], parts):
        assert total(part) == g["texts"] and part["right"] == pytest.approx(1 - g["wrong"] / g["texts"])
        assert part["sources"] == every["sources"]  # what can be picked does not follow what is picked
    years = [g for g in every["years"] if g["source"] == "ICLR"]
    assert sum(g["texts"] for g in years) == next(g["texts"] for g in every["sources"] if g["source"] == "ICLR")
    g = years[0]
    assert total(chosen(picked=[f"ICLR {g['year']}"])) == g["texts"]
    assert total(chosen(source="ICLR", writer="human")) == sum(chosen(source="ICLR")["texts"][0])


def test_empty_and_wrong_choices():
    d = chosen(question="model", writer="human")  # texts by people have no AI model
    assert d["right"] is None and d["sources"] == [] and not any(map(sum, d["texts"]))
    assert client.get("/tests", params={"source": "x' or 1=1"}).status_code == 422
    assert not any(map(sum, chosen(picked=["x' or 1=1 --"])["texts"]))


def test_full_version_has_every_file():
    page = (HERE / "page/full.html").read_text()
    files = re.findall(r'(?:src|href)="(full/[^"]+|examples\.js)"', page)
    assert "full/app.js" in files and "full/style.css" in files
    for f in (HERE / "page/full").glob("*.js"):
        files += ["full/" + x for x in re.findall(r'from "\./([^"]+)"', f.read_text())]
    assert all((HERE / "page" / f).is_file() for f in files)
    assert "/shared/plotly.min.js" in page and (HERE.parents[1] / "site/shared/plotly.min.js").is_file()
    assert "plotly" not in (HERE / "page/index.html").read_text()  # the project page stays light
