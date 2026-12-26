from pathlib import Path
from typing import Annotated, Literal

import duckdb
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from . import detector

HERE = Path(__file__).parent
router = APIRouter()
# For each question: the true answer, the detector's answer, the texts it is about, whether it is right, rows, columns
QUESTIONS = {
    "written": ("label", "said", "true", "(label = 'human') = (said = 'human')", ["human", "ai_modified", "ai_generated"], ["human", "ai"]),
    "task": ("task", "pred_task", "label <> 'human'", "task = pred_task", detector.TASKS, detector.TASKS),
    "model": ("writer", "pred_model", "label <> 'human'", "writer = pred_model", detector.MODELS, detector.MODELS),
}
SOURCES = ["ICLR", "NeurIPS", "Reddit posts", "Questions", "MIRAGE DIG", "MIRAGE SIG"]
WRITERS = ["human", *detector.MODELS]


def _ask(sql, values=()):
    with duckdb.connect(str(HERE / "data.duckdb"), read_only=True) as db:
        return db.execute(sql, values).fetchall()


def _matrix(name, where="true", values=()):
    truth, answer, only, right, rows, cols = QUESTIONS[name]
    n = {(t, a): c for t, a, c in _ask(f"select {truth}, {answer}, sum(texts)::int from answers where {only} and {where} group by all", values)}
    ok = _ask(f"select sum(texts) filter ({right}) / sum(texts) from answers where {only} and {where}", values)[0][0]
    return {"rows": rows, "cols": cols, "texts": [[n.get((t, a), 0) for a in cols] for t in rows], "right": ok if n else None}


def _checked():
    """How often the detector is right on the test texts, for each of the three questions."""
    out = {name: _matrix(name) for name in QUESTIONS}
    kind = "case when source in ('ICLR', 'NeurIPS') then 'Peer reviews' when source like 'MIRAGE%' then 'Mixed texts' else source end"
    out["sources"] = [{"name": s, "texts": c, "wrong": w} for s, c, w in _ask(
        f"select {kind}, sum(texts)::int, sum(texts) filter ((said = 'human') <> (label = 'human')) / sum(texts) from answers group by 1 order by 3 desc")]
    return out


CHECKED = _checked()


class Text(BaseModel):
    text: str = Field(min_length=1, max_length=20000)


@router.get("/checked")
def checked():
    return CHECKED


@router.get("/tests")
def tests(question: Literal["written", "task", "model"] = "written", source: Literal["", *SOURCES] = "", writer: Literal["", *WRITERS] = "",
          picked: Annotated[list[str], Query(max_length=30)] = []):
    """The same answers for a part of the test texts. `picked` holds sources, or conferences with a year such as "ICLR 2017".

    The groups do not follow `picked`, because they are what a person picks from."""
    _, _, only, right, *_ = QUESTIONS[question]
    who, one = "(? = '' or writer = ?)", "(? = '' or source = ?)"

    def groups(by, where, values):
        return [{"source": s, "year": y, "texts": n, "wrong": w} for s, y, n, w in _ask(
            f"select {by}, sum(texts)::int, coalesce(sum(texts) filter (not ({right})), 0)::int from answers where {only} and {where} group by 1, 2 order by 1, 2", values)]

    by_source = groups("source, null", who, [writer, writer])
    return {
        "sources": sorted(by_source, key=lambda g: SOURCES.index(g["source"])),
        "years": groups("source, year", f"year is not null and {who} and {one}", [writer, writer, source, source]),
        **_matrix(question, f"{who} and {one} and (len(?::varchar[]) = 0 or list_contains(?::varchar[], source) or list_contains(?::varchar[], source || ' ' || year))",
                  [writer, writer, source, source, picked, picked, picked]),
    }


@router.post("/read")
def read(t: Text):
    """The text is used for this answer only. It is not stored."""
    if not t.text.split():
        raise HTTPException(422, "The text is empty.")
    return {"order": {"tasks": detector.TASKS, "models": detector.MODELS}, **detector.read(t.text)}
