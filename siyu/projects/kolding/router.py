"""Parking in Kolding. Read-only results; hourly occupancy is simulated, see build_data.py."""
import datetime as dt
from pathlib import Path
from typing import Annotated

import duckdb
from fastapi import APIRouter, Depends, HTTPException

router = APIRouter()
DB = duckdb.connect(str(Path(__file__).resolve().parent / "data.duckdb"), read_only=True)

# One row per hour with its normal range. Hours without gate data are never called unusual.
HOURS = """select h.*, b.mean, b.lower, b.upper, b.n,
    (h.occupancy >= s.p50)::int + (h.occupancy >= s.p75)::int + (h.occupancy >= s.p90)::int as stress,
    case when not h.covered then 0 when h.occupancy > b.upper then 1 when h.occupancy < b.lower then -1 else 0 end as unusual
    from hours h join baseline b using (grp, hour), stress s"""


def cursor():
    with DB.cursor() as cur:
        yield cur


Cursor = Annotated[duckdb.DuckDBPyConnection, Depends(cursor)]


def rows(cur, sql, args=()):
    cur.execute(sql, args)
    names = [c[0] for c in cur.description]
    return [dict(zip(names, r)) for r in cur.fetchall()]


@router.get("/days")
def days(cur: Cursor):
    """Every day in the data, the four kinds of day and the stress limits."""
    return {
        "capacity": rows(cur, "select capacity from meta")[0]["capacity"],
        "stress": rows(cur, "from stress")[0],
        "days": rows(cur, f"""select date, d.grp as "group", event, count(*) filter (unusual <> 0) as unusual, max(occupancy) filter (covered) as peak
            from ({HOURS}) join days d using (date) group by all order by date"""),
        "groups": rows(cur, """select b.grp as "group", max(n) as days, max(stay) as stay, max(mean) as peak, arg_max(hour, mean) as peak_hour
            from baseline b join (select grp, max(stay) as stay from days group by grp) using (grp) group by b.grp order by b.grp"""),
    }


@router.get("/day")
def day(date: dt.date, cur: Cursor):
    """One day, hour by hour, next to the normal range for that kind of day."""
    found = rows(cur, 'select date, grp as "group", stay, event from days where date = ?', [date])
    if not found:
        raise HTTPException(404, "There is no data for this day")
    hours = rows(cur, f"select hour, occupancy, mean, lower, upper, n, stress, unusual, covered, cars from ({HOURS}) where date = ? order by hour", [date])
    n = hours[0]["n"]
    for h in hours:
        del h["n"]
        if not h["covered"]:
            h |= {"occupancy": None, "cars": None, "stress": None}
    return found[0] | {"similar_days": n, "hours": hours}


@router.get("/carparks")
def carparks(cur: Cursor):
    """One stored reading of every car park, closest to the centre first."""
    parks = rows(cur, "select name, metres, spaces, free, occupancy from carparks order by metres, name")
    return {"read_at": rows(cur, "select max(read_at) as t from carparks")[0]["t"], "carparks": parks}
