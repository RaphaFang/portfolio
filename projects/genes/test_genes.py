"""Checks the recomputed scores against the report's table 2 and the saved run of all 50 sets."""
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from projects.genes.router import router

app = FastAPI()
app.include_router(router)
client = TestClient(app)
DATA = client.get("/sets").json()
SETS = {s["id"]: s for s in DATA["sets"]}


def test_all_sets_present():
    assert len(SETS) == 50 and len(DATA["report"]) == 5 and DATA["ranked_genes"] == 12643


@pytest.mark.parametrize("set_id", SETS)
def test_curve_peak_matches_saved_run(set_id):
    d = client.get(f"/curve/{set_id}").json()
    assert d["peak"]["es"] == pytest.approx(SETS[set_id]["es"], abs=1e-9)
    assert len(d["ranks"]) == SETS[set_id]["genes"]
    assert d["points"][0] == [0, 0] and d["points"][-1][1] == pytest.approx(0, abs=1e-5)


@pytest.mark.parametrize("row", DATA["report"], ids=lambda r: r["id"])
def test_report_table(row):
    s = SETS[row["id"]]
    assert row["genes"] == s["genes"]
    assert round(s["es"], 4) == row["es"] and round(s["t2_p"], 4) == row["t2_p"]


def test_only_pi3k_changes_verdict_between_report_and_saved_run():
    changed = [r["id"] for r in DATA["report"] if (r["gsea_p"] < .05) != (SETS[r["id"]]["gsea_p"] < .05)]
    assert changed == ["HALLMARK_PI3K_AKT_MTOR_SIGNALING"]


def test_counts_in_the_notebook():
    g, t = ({i for i, s in SETS.items() if s[k] <= .05} for k in ("gsea_p", "t2_p"))
    assert (len(g), len(t), len(g & t), len(g - t), len(t - g)) == (8, 34, 4, 4, 30)


def test_no_patient_values_stored():
    from projects.genes.router import rows
    assert {t for t, in rows("select table_name from information_schema.tables")} == {"gene", "member", "gene_set", "report", "check", "size"}


def test_size_limit_gives_the_same_verdict_as_the_p_value():
    d = client.get("/size").json()
    needed = dict(zip(d["genes"], d["needed"]))
    assert all((s["t2"] > needed[s["genes"]]) == (s["t2_p"] < .05) for s in SETS.values())
    assert dict(zip(d["genes"], d["average"]))[102] == 160.0  # 284 * 102 / 181


def test_unknown_set():
    assert client.get("/curve/NOPE").status_code == 404
