"""Rebuild data.duckdb from the source repository.

    python projects/kolding/build_data.py /path/to/hackathon_2026

Hourly occupancy in the source is a simulation (cache_parking_hourly_sim.csv).
The script that made it is the notebook packup.ipynb, kept outside the repository. Its columns follow
one rule exactly. This script applies that rule again, works out the day groups,
baselines and stress limits with the source's formulas, and stops if anything
differs from the stored files.
"""
import re
import sys
from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent
START, SHARE = 0.15, 0.4  # every day starts 15% full, then 40% of recent vehicles count as parked
CLOSE = 1e-9

SQL = """
create temp table sim as select * from read_csv('{data}/cache_parking_hourly_sim.csv');
create temp table old_baseline as select * from read_csv('{data}/cache_parking_baseline.csv');
create temp table gates as
  select substr(timestamp, 1, 10)::date as date, substr(timestamp, 12, 2)::int as hour, category, direction, amount
  from read_csv('{data}/movement_stats_hourly.csv', types={{'timestamp': 'VARCHAR'}});
create temp table span as
  select min(date + to_hours(hour)) as a, max(date + to_hours(hour)) as b from gates;

create table carparks as
  select name, latitude as lat, longitude as lon, round(distance_km * 1000)::int as metres, spaceCount::int as spaces,
         free_spaces::int as free, occupancy_rate as occupancy, snapshot_time::timestamp as read_at
  from read_csv('{data}/parking_snapshot.csv') order by distance_km, name;
create table meta as
  select (select sum(spaceCount)::int from read_csv('{data}/parking_snapshot.csv') where distance_km <= 0.7) as capacity, a as first_hour, b as last_hour from span;

create table days as
  select date, max(stay_hours)::int as stay,
         if(isodow(date) >= 6, 'weekend', 'weekday') || if(date in (select date from special), '_special', '_regular') as grp,
         (select string_agg(distinct upper(trim(event)[1]) || trim(event)[2:], ', ') from read_csv('{data}/Holidays_data_updated', header=true) h where h.date = sim.date) as event
  from sim group by date;

create temp table filled as
  select s.date, s.hour, d.grp, d.stay, coalesce(s.parking_vehicles, 0) as v from sim s join days d using (date);
create table hours as
  select f.date, f.hour, f.grp,
         (floor({start} * m.capacity) + {share} * sum(b.v)) / m.capacity as occupancy,
         max(f.v) as vehicles,
         f.date + to_hours(f.hour) between m.first_hour and m.last_hour as covered,
         coalesce((select sum(amount) from gates g where g.date = f.date and g.hour = f.hour and direction = 'IN' and category in ('car', 'van')), 0)::int as cars
  from filled f join filled b on b.date = f.date and b.hour between f.hour - f.stay + 1 and f.hour, meta m
  group by f.date, f.hour, f.grp, m.capacity, m.first_hour, m.last_hour order by f.date, f.hour;

create table baseline as
  select grp, hour, avg(occupancy) as mean, stddev_samp(occupancy) as sd, count(*)::int as n,
         mean + 2 * sd as upper, greatest(mean - 2 * sd, 0) as lower
  from hours group by grp, hour order by grp, hour;
create table stress as
  select quantile_cont(occupancy, .5) as p50, quantile_cont(occupancy, .75) as p75, quantile_cont(occupancy, .9) as p90 from hours;
"""


def build(source):
    data = source / "koldi_Hack/backend/data"
    code = (source / "koldi_Hack/backend/parking_analysis.py").read_text(encoding="utf-8")
    special = re.findall(r'"(\d{4}-\d\d-\d\d)"', code.split("SPECIAL_DATES = {")[1].split("}")[0])

    target = HERE / "data.duckdb"
    target.unlink(missing_ok=True)
    with duckdb.connect(str(target)) as db:
        db.execute("create temp table special(date date)")
        db.executemany("insert into special values (?)", [[d] for d in special])
        db.execute(SQL.format(data=data, start=START, share=SHARE))

        groups, gap = db.execute("""select count(*) filter (h.grp <> s."group"), max(abs(h.occupancy - s.occupancy_rate))
            from hours h join sim s using (date, hour)""").fetchone()
        rows = db.execute("select (select count(*) from hours), (select count(*) from sim)").fetchone()
        base = db.execute("""select max(greatest(abs(b.mean - o.mean), abs(b.sd - o.std), abs(b.upper - o.upper), abs(b.lower - o.lower), abs(b.n - o.n)))
            from baseline b join old_baseline o on o."group" = b.grp and o.hour = b.hour""").fetchone()[0]
        assert rows[0] == rows[1] and groups == 0 and gap < CLOSE and base < CLOSE, (rows, groups, gap, base)
        print(f"{rows[0]} hours match the stored simulation, largest gap {gap:.1e}; baseline gap {base:.1e}")
        print("average per hour (estimated vehicles, cars and vans counted going in):",
              db.execute("select avg(vehicles), avg(cars) from hours where covered").fetchone())
    print(f"wrote {target}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    build(Path(sys.argv[1]))
