"""Checks the page's formula against the test people in the report (table 12)."""
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from projects.bodyfat.router import router

app = FastAPI()
app.include_router(router)
client = TestClient(app)


@pytest.mark.parametrize("person, estimate, margin", [
    (dict(sex="M", abdomen=115.6, height=187, age=41, wrist=19.7), 32.182, 8.214),
    (dict(sex="M", abdomen=69.4, height=173, age=40, wrist=16.5), 5.670, None),
    (dict(sex="F", abdomen=59.2, height=160, hip=87.3, knee=33.0), 15.055, 6.941),
    (dict(sex="F", abdomen=68.2, height=163, hip=93.4, knee=33.1), 19.772, 6.910),
])
def test_matches_report(person, estimate, margin):
    r = client.post("/predict", json=person).json()
    assert r["estimate"] == pytest.approx(estimate, abs=.051)
    if margin:
        assert r["margin"] == pytest.approx(margin, abs=.051)


def test_bad_input():
    assert client.post("/predict", json=dict(sex="M", height=180, abdomen=90)).status_code == 422
    assert client.post("/predict", json=dict(sex="F", height=900, abdomen=90, hip=90, knee=35)).status_code == 422
