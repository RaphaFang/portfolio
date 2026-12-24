from pathlib import Path

import duckdb
import joblib
import numpy as np
from fastapi import APIRouter
from pydantic import BaseModel, Field

HERE = Path(__file__).parent
router = APIRouter()
model = joblib.load(HERE / "model.joblib")
with duckdb.connect(str(HERE / "data.duckdb"), read_only=True) as c:
    rows = lambda q: [dict(zip([d[0] for d in c.description], r)) for r in c.execute(q).fetchall()]
    BANDS, CV = rows("from bands order by band"), rows("from cv order by accuracy desc")
    FACTS = {r["name"]: r["value"] for r in rows("from facts")}
    TYPICAL = rows("from typical order by position")
NAMES, BASE = [t["name"] for t in TYPICAL], np.array([t["typical"] for t in TYPICAL])
yes_no = lambda: Field(ge=0, le=1)


class Answers(BaseModel):
    HighBP: int = yes_no()
    HighChol: int = yes_no()
    CholCheck: int = yes_no()
    BMI: float = Field(ge=12, le=98)
    Smoker: int = yes_no()
    Stroke: int = yes_no()
    HeartDiseaseorAttack: int = yes_no()
    PhysActivity: int = yes_no()
    Fruits: int = yes_no()
    Veggies: int = yes_no()
    HvyAlcoholConsump: int = yes_no()
    AnyHealthcare: int = yes_no()
    NoDocbcCost: int = yes_no()
    GenHlth: int = Field(ge=1, le=5)
    MentHlth: int = Field(ge=0, le=30)
    PhysHlth: int = Field(ge=0, le=30)
    DiffWalk: int = yes_no()
    Age: int = Field(ge=1, le=13)
    Education: int = Field(ge=1, le=6)
    Income: int = Field(ge=1, le=8)
    Gender: int = yes_no()


@router.get("/about")
def about():
    return {"facts": FACTS, "bands": BANDS, "cv": CV}


@router.post("/predict")
def predict(a: Answers):
    x = np.array([getattr(a, n) for n in NAMES], float)
    # Row 0 is the person. Row i+1 is the same person with one answer set to the typical one.
    table = np.tile(x, (len(x) + 1, 1))
    table[np.arange(1, len(x) + 1), np.arange(len(x))] = BASE
    p = model.predict_proba(table)[:, 1]
    moves = sorted(({"name": n, "effect": float(p[0] - q)} for n, q in zip(NAMES, p[1:])), key=lambda m: -abs(m["effect"]))
    band = next((b for b in BANDS if b["band"] == min(9, int(p[0] * 10))), None)
    return {"probability": float(p[0]), "answer": bool(p[0] >= .5), "band": band, "moves": [m for m in moves[:5] if abs(m["effect"]) >= .005]}
