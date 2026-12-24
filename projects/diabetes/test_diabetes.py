import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from projects.diabetes.router import NAMES, TYPICAL, router

app = FastAPI()
app.include_router(router)
client = TestClient(app)
typical = {t["name"]: t["typical"] for t in TYPICAL}


def test_typical_person_is_low_and_has_no_moves():
    r = client.post("/predict", json=typical).json()
    assert r["probability"] < .5 and not r["answer"] and r["moves"] == []


def test_risk_factors_raise_the_score():
    ill = typical | dict(HighBP=1, HighChol=1, BMI=38, GenHlth=5, Age=10, HeartDiseaseorAttack=1)
    r = client.post("/predict", json=ill).json()
    assert r["probability"] > .8 and r["answer"] and r["moves"][0]["effect"] > 0


def test_same_answers_as_scikit_learn():
    """The answers of the trained model before build_data.py stored its trees as plain numbers."""
    ill = typical | dict(HighBP=1, HighChol=1, BMI=38, GenHlth=5, Age=10, HeartDiseaseorAttack=1)
    assert [client.post("/predict", json=a).json()["probability"] for a in (typical, ill)] == pytest.approx([0.12527468491530547, 0.929002158153389], abs=1e-9)


def test_about_matches_the_notebook():
    d = client.get("/about").json()
    assert d["facts"]["accuracy"] == pytest.approx(.758, abs=.001)
    assert sum(b["people"] for b in d["bands"]) == d["facts"]["test"]


@pytest.mark.parametrize("bad", [dict(BMI=5), dict(Age=14), dict(HighBP=2)])
def test_bad_input(bad):
    assert client.post("/predict", json=typical | bad).status_code == 422


def test_missing_answer():
    assert client.post("/predict", json={n: typical[n] for n in NAMES[1:]}).status_code == 422
