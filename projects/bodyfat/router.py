import json
from pathlib import Path
from typing import Literal

import duckdb
import numpy as np
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

router = APIRouter()
with duckdb.connect(str(Path(__file__).parent / "data.duckdb"), read_only=True) as c:
    FITS = {sex: json.loads(fit) for sex, fit in c.execute("select sex, fit from model").fetchall()}
# 97.5% points of Student's t for the two models' degrees of freedom
T = {"M": 1.9697, "F": 1.9733}


class Person(BaseModel):
    sex: Literal["M", "F"]
    height: float = Field(ge=120, le=220)
    abdomen: float = Field(ge=40, le=180)
    age: float | None = Field(None, ge=15, le=100)
    wrist: float | None = Field(None, ge=10, le=30)
    hip: float | None = Field(None, ge=60, le=180)
    knee: float | None = Field(None, ge=20, le=80)


@router.get("/model")
def model():
    return {s: {k: f[k] for k in ("cols", "coef", "rse", "r2", "n", "low", "high", "median")} for s, f in FITS.items()}


@router.post("/predict")
def predict(p: Person):
    f = FITS[p.sex]
    values = [getattr(p, c) for c in f["cols"]]
    if None in values:
        raise HTTPException(422, "Missing " + ", ".join(c for c, v in zip(f["cols"], values) if v is None))
    x = np.array([1, *values])
    estimate = float(x @ f["coef"])
    margin = float(T[p.sex] * f["rse"] * np.sqrt(1 + x @ np.array(f["cov"]) @ x))
    outside = [c for c, v, lo, hi in zip(f["cols"], values, f["low"], f["high"]) if not lo <= v <= hi]
    parts = [{"name": c, "coef": b, "value": v} for c, b, v in zip(f["cols"], f["coef"][1:], values)]
    return {"estimate": round(estimate, 1), "margin": round(margin, 1), "outside": outside, "constant": f["coef"][0], "parts": parts}
