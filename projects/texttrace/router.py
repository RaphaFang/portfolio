from pathlib import Path

import duckdb
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from . import detector

HERE = Path(__file__).parent
router = APIRouter()
QUESTIONS = {
    "written": ("label", "said", "true", ["human", "ai_modified", "ai_generated"], ["human", "ai"]),
    "task": ("task", "pred_task", "label <> 'human'", detector.TASKS, detector.TASKS),
    "model": ("model", "pred_model", "label <> 'human'", detector.MODELS, detector.MODELS),
}


def _checked():
    """How often the detector is right on the test texts, for each of the three questions."""
    out = {}
    with duckdb.connect(str(HERE / "data.duckdb"), read_only=True) as db:
        for name, (truth, answer, only, rows, cols) in QUESTIONS.items():
            n = {(t, a): c for t, a, c in db.execute(f"select {truth}, {answer}, sum(texts)::int from answers where {only} group by all").fetchall()}
            right = sum(c for (t, a), c in n.items() if (t == a if name != "written" else (t == "human") == (a == "human")))
            out[name] = {"rows": rows, "cols": cols, "texts": [[n.get((t, a), 0) for a in cols] for t in rows], "right": right / sum(n.values())}
        out["sources"] = [{"name": s, "texts": c, "wrong": w} for s, c, w in db.execute(
            "select source, sum(texts)::int, sum(texts) filter ((said = 'human') <> (label = 'human')) / sum(texts) from answers group by 1 order by 3 desc").fetchall()]
    return out


CHECKED = _checked()


class Text(BaseModel):
    text: str = Field(min_length=1, max_length=8000)


@router.get("/checked")
def checked():
    return CHECKED


@router.post("/read")
def read(t: Text):
    """The text is used for this answer only. It is not stored."""
    if not t.text.split():
        raise HTTPException(422, "The text is empty.")
    return {"order": {"tasks": detector.TASKS, "models": detector.MODELS}, **detector.read(t.text)}
