"""Downloads Gapminder's life expectancy table, runs the anomaly score and stores it in data.duckdb.

Usage: python -m projects.lifeexpectancy.build_data PATH_TO/sdu-25-final-team-project

The input file of the report is not in its repository. Version 14 of the public Gapminder table (March 2024)
gives the same numbers as the saved notebooks, so that version is pinned here. The source path is only used
to read the list of the 184 countries that were kept after cleaning.
Free data from Gapminder.org, CC BY 4.0.
"""
import ast, json, pathlib, sys
import duckdb, pandas as pd

URL = "https://raw.githubusercontent.com/open-numbers/ddf--gapminder--fasttrack/11068e35d29a1597a51eeec8ed6a0a5ce07efd86/"
src, out = pathlib.Path(sys.argv[1]), pathlib.Path(__file__).parent / "data.duckdb"

# The 184 countries, from the saved output of alert_func(1) in the notebook
cells = json.loads((src / "modules/si_yu.ipynb").read_text())["cells"]
cell = next(c for c in cells if "".join(c["source"]).strip().endswith("alert_func(1)"))
kept = set(ast.literal_eval("".join(cell["outputs"][0]["data"]["text/plain"]))["index_to_country"].values())
assert len(kept) == 184

names = pd.read_csv(URL + "ddf--entities--geo--country.csv", keep_default_na=False).set_index("country")["name"]
long = pd.read_csv(URL + "countries_etc_datapoints/ddf--datapoints--lex--by--country--time.csv")
df = long.pivot(index="country", columns="time", values="lex")
df = df[df.index.map(names).isin(kept)]
assert df.shape == (184, 301) and not df.isna().any().any()

# compute_anomaly_core() from modules/siyu_analysis/core_func.py. mean() and std() work down each year column,
# so a country is compared with all other countries in the same year.
diff = df.diff(axis=1)
z_short = abs((diff - diff.mean()) / diff.std())
gap = df - df.T.rolling(window=10).mean().T
z_long = abs((gap - gap.mean()) / gap.std())

# Known results from the saved notebook
assert (z_short > 3).any(axis=1).sum() == 130
assert [y for y in df.columns if z_long.loc["afg", y] > 3] == [1984, 1989, 1990, 1991, 1992]

tables = {"value": df, "z_short": z_short, "z_long": z_long}
parts = [t.stack().rename(k) for k, t in tables.items()]
score = pd.concat(parts, axis=1).rename_axis(["country", "year"]).reset_index()
country = pd.DataFrame({"id": df.index, "name": df.index.map(names)})
still = pd.DataFrame({"year": df.columns, "unchanged": (diff == 0).sum().values})
out.unlink(missing_ok=True)
with duckdb.connect(str(out)) as c:
    c.execute("create table country as select * from country order by name")
    c.execute("create table score as select country, year::smallint as year, value, z_short, z_long from score order by country, year")
    c.execute("create table still as select year::smallint as year, unchanged::smallint as unchanged from still order by year")
print(len(country), "countries,", len(score), "rows,", out.stat().st_size // 1024, "KB")
