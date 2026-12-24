"""Run from the repository root: python -m pytest projects/reports"""
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from projects.reports.router import router

app = FastAPI()
app.include_router(router, prefix="/api/reports")
LOCAL = {"full", "full_think", "rag", "rag_think"}


@pytest.fixture(scope="module")
def data():
    response = TestClient(app).get("/api/reports/results")
    assert response.status_code == 200
    return response.json()


def test_shape(data):
    assert {r["id"] for r in data["runs"]} == LOCAL | {"claude"}
    assert len(data["scores"]) == 10
    assert len(data["questions"]) == 17
    assert sum(q["kind"] == "number" for q in data["questions"]) == 7


@pytest.mark.parametrize("sample, expected", [
    ("ordinary", {"full": 96.0, "full_think": 96.0, "rag": 96.0, "rag_think": 95.7, "claude": 99.3}),
    ("long", {"full": 77.8, "full_think": 81.5, "rag": 77.8, "rag_think": 80.9, "claude": 97.3}),
])
def test_overall_accuracy_matches_report(data, sample, expected):
    got = {s["run"]: round(100 * (s["number_right"] + s["text_right"]) / (s["number_n"] + s["text_n"]), 1)
           for s in data["scores"] if s["sample"] == sample}
    assert got == expected


@pytest.mark.parametrize("sample, expected", [
    ("ordinary", {"full": 3.5, "full_think": 4.4, "rag": 2.1, "rag_think": 3.0}),
    ("long", {"full": 4.8, "full_think": 4.3, "rag": 0.5, "rag_think": 1.0}),
])
def test_hours_match_report(data, sample, expected):
    got = {s["run"]: round(s["minutes"] / 60, 1) for s in data["scores"] if s["sample"] == sample and s["minutes"]}
    assert got == expected


def test_questions_add_up_to_scores(data):
    for s in data["scores"]:
        for kind in ("number", "text"):
            cells = [q["results"][s["sample"]][s["run"]] for q in data["questions"] if q["kind"] == kind]
            assert sum(c["right"] for c in cells) == s[f"{kind}_right"]
            assert sum(c["n"] for c in cells) == s[f"{kind}_n"]
            assert all(0 <= c["right"] <= c["n"] for c in cells)


def test_claude_is_not_scored_against_itself(data):
    for q in data["questions"]:
        for sample in ("ordinary", "long"):
            c = q["results"][sample]["claude"]
            assert c["n"] == c["xbrl"]


def test_checks(data):
    assert data["hand_check"] == {"right": 87, "n": 90}
    share = {(q["sample"], q["run"]): 100 * q["found"] / q["n"] for q in data["quotes"]}
    assert round(share["ordinary", "claude"], 1) == 99.6
    local = [share["ordinary", r] for r in LOCAL]
    assert (round(min(local)), round(max(local))) == (94, 97)
    long = [share["long", r] for r in LOCAL]
    assert (round(min(long)), round(max(long))) == (62, 75)


def test_no_names_or_company_numbers(data):
    assert "ApS" not in str(data) and "A/S" not in str(data)
