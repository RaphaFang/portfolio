"""Refits the two final formulas and stores them in data.duckdb.

Usage: python -m projects.bodyfat.build_data PATH_TO/817_statistic_modeling/project/data
The people measured are not stored, only the fitted formulas.
"""
import json, pathlib, sys
import duckdb, numpy as np, pandas as pd

src, out = pathlib.Path(sys.argv[1]), pathlib.Path(__file__).parent / "data.duckdb"
d = pd.read_csv(src / "examdata.csv")
d["height"] *= 100  # metres to centimetres, as in main.R
men, women = d[d.sex == "M"], d[d.sex == "F"]
# The three outliers removed in the report (table 9), found by their values
drop = (men.fat_percent.eq(34.5) & men.abdomen.eq(148.1)) | men.height.round().eq(75) | men.fat_percent.eq(0)
assert drop.sum() == 3, men[drop]
fits = {}
for sex, x, cols in [("M", men[~drop], ["height", "abdomen", "age", "wrist"]), ("F", women, ["height", "abdomen", "hip", "knee"])]:
    X, y = np.c_[np.ones(len(x)), x[cols]], x.fat_percent.to_numpy()
    V = np.linalg.inv(X.T @ X); b = V @ X.T @ y; r = y - X @ b; df = len(x) - X.shape[1]
    fits[sex] = dict(cols=cols, coef=b.tolist(), cov=V.tolist(), rse=float((r @ r / df) ** .5), df=df, n=len(x),
                     r2=float(1 - r @ r / ((y - y.mean()) ** 2).sum()), low=x[cols].min().tolist(), high=x[cols].max().tolist(), median=x[cols].median().tolist())
    print(sex, len(x), b.round(3), "RSE", round(fits[sex]["rse"], 3), "R2", round(fits[sex]["r2"], 3))
out.unlink(missing_ok=True)
with duckdb.connect(str(out)) as c:
    c.execute("create table model(sex text primary key, fit json)")
    c.executemany("insert into model values (?, ?)", [(k, json.dumps(v)) for k, v in fits.items()])
