from pathlib import Path
from typing import Annotated, Literal

import duckdb
from fastapi import APIRouter, HTTPException, Query

router = APIRouter()
db = duckdb.connect(str(Path(__file__).parent / "data.duckdb"), read_only=True)
OBSERVED = 2019  # Gapminder extends the series with UN estimates and forecasts after this year

Kind = Annotated[Literal["short", "long"], Query(description="short: change from the year before. long: distance to the ten-year average.")]
Threshold = Annotated[float, Query(ge=1, le=13)]
Until = Annotated[int, Query(ge=1810, le=2100)]


def rows(sql, *args):
    return db.cursor().execute(sql, args).fetchall()


@router.get("/countries")
def countries():
    return {"observed": OBSERVED, "countries": [{"id": i, "name": n} for i, n in rows("select id, name from country order by name")]}


@router.get("/series/{country}")
def series(country: str, kind: Kind = "short", threshold: Threshold = 3, until: Until = OBSERVED):
    found = rows("select name from country where id = ?", country)
    if not found:
        raise HTTPException(404, "Unknown country")
    data = rows(f"select year, value, round(z_{kind}, 2), z_{kind} > ? from score where country = ? and year <= ? order by year", threshold, country, until)
    return {"id": country, "name": found[0][0], "observed": OBSERVED, "years": [r[0] for r in data], "values": [r[1] for r in data],
            "scores": [r[2] for r in data], "unusual": [r[0] for r in data if r[3]]}


@router.get("/ranking")
def ranking(kind: Kind = "short", threshold: Threshold = 3, until: Until = OBSERVED):
    data = rows(f"""select id, name, count(*) as n from score join country on id = country
                    where z_{kind} > ? and year <= ? group by id, name order by n desc, name""", threshold, until)
    return [{"id": i, "name": n, "count": k} for i, n, k in data]


@router.get("/by-year")
def by_year(kind: Kind = "short", threshold: Threshold = 3, until: Until = OBSERVED):
    data = rows(f"""select year, count(*) filter (z_{kind} > ?), any_value(unchanged) from score join still using (year)
                    where year <= ? group by year order by year""", threshold, until)
    return {"years": [r[0] for r in data], "counts": [r[1] for r in data], "unchanged": [r[2] for r in data]}
