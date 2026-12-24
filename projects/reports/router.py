"""Stored results of the annual report project. The language model itself does not run here."""
from functools import lru_cache
from pathlib import Path

import duckdb
from fastapi import APIRouter

DB = Path(__file__).resolve().parent / "data.duckdb"
router = APIRouter()


@lru_cache
def load():
    with duckdb.connect(str(DB), read_only=True) as db:
        def rows(sql):
            cur = db.execute(sql)
            names = [c[0] for c in cur.description]
            return [dict(zip(names, r)) for r in cur.fetchall()]

        questions = rows("select id, name, kind, about from questions order by pos")
        for q in questions:
            q["results"] = {"ordinary": {}, "long": {}}
        by_id = {q["id"]: q for q in questions}
        for r in rows("from by_question"):
            by_id[r["question"]]["results"][r["sample"]][r["run"]] = {"right": r["n_right"], "n": r["n"], "xbrl": r["n_xbrl"]}
        return {
            "runs": rows("from runs"),
            "scores": rows("from scores"),
            "questions": questions,
            "quotes": rows('select sample, run, exact + spaces as found, close, not_found, exact + spaces + "close" + not_found as n from quotes'),
            "hand_check": rows("select n_right as right, n from hand_check")[0],
        }


@router.get("/results")
def results():
    """Counts of right answers and running times for every setting, sample and question."""
    return load()
