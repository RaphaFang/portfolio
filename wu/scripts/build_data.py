"""Turns the original project files into the small JSON files the site shows.

Only reads the originals, never changes them, and writes totals only: no cardholder,
no single survey answer and not the name of the thesis case company.

Run:  /opt/anaconda3/bin/python3 scripts/build_data.py     (needs pandas, openpyxl and statsmodels)
"""
import gzip
import json
import random
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

OUT = Path(__file__).resolve().parent.parent / "app" / "data"
HOME = Path.home()
MSC = HOME / "Library/Mobile Documents/com~apple~CloudDocs/SDU_MSc in Economics and Business Administration_Data Driven Business Development"
STUDY = HOME / "Projects/shortlisted/website/seed"  # the thesis answers, already anonymised
PCARDS = MSC / "S2/Data Analytics in Accounting/SQL 2_Pcards/pcards.db"
BANK = MSC / "S2/Methodologies for Business Research/Final Exam/Retail_Banking.csv"
EV = HOME / "Jupyter_Visualization/Final Project - EV/Session_data.xlsx"
BBA = HOME / "Library/Mobile Documents/com~apple~CloudDocs/Kedge_International Bachelor of Business Administration (IBBA)"
HAIR = BBA / "Bachelor Dissertation/Selection of Green Hair Products - Clean Cosmetics.csv"


def save(name, data):
    (OUT / f"{name}.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")))


def visibility():
    study = json.loads(gzip.decompress((STUDY / "study.json.gz").read_bytes()))
    questions = {p["id"]: p for p in study["prompts"]}
    rows = [{
        "q": r["p"], "model": r["m"], "try": r["run"],
        "language": questions[r["p"]]["lang"], "area": questions[r["p"]]["biz"],
        "companies": r["v"], "case": "c" in r,
        # The thesis also counted two former brands of the case company. They stay in the counts, without their names.
        "former": [ord(name[-1]) - ord("A") for name in r.get("former", [])],
    } for r in study["rows"]]

    # The three tries of one question are not independent, so whole questions are drawn again, not single answers.
    tries = defaultdict(list)
    for r in rows:
        if r["model"] == "gemini":
            tries[r["q"]].append(r["case"])
    rng, groups = random.Random(1), list(tries.values())
    shares = sorted(sum(sum(rng.choice(groups)) for _ in groups) / 96 for _ in range(20_000))
    save("visibility", {"rows": rows, "range": [round(shares[500], 3), round(shares[19_499], 3)]})

    named = Counter(name for r in rows for name in r["companies"])
    return {
        "companies": [n for _, n in named.most_common(60)],
        # one row for each model and try, one column for each question: 1 if the answer names the case company
        "answers": [[int(r["case"]) for r in sorted(rows, key=lambda r: r["q"]) if (r["model"], r["try"]) == (m, t)]
                    for m in ("gpt", "gemini", "claude", "mistral") for t in (1, 2, 3)],
    }


CHECKS = [
    ("year", "Too much in a year", "More than $50,000 on one card in 2014", "people",
     """SELECT FullName, SUM(Amount) AS Total
FROM pcards
WHERE Year = 2014
GROUP BY FullName
HAVING SUM(Amount) > 50000"""),
    ("month", "Too much in a month", "More than $10,000 on one card in a month", "person-months",
     """SELECT FullName, Month, SUM(Amount) AS Total
FROM pcards
WHERE Year = 2014
GROUP BY FullName, Month
HAVING SUM(Amount) > 10000"""),
    ("single", "Too much at once", "One purchase above $5,000", "purchases",
     """SELECT FullName, Vendor, Amount
FROM pcards
WHERE Year = 2014 AND Amount > 5000"""),
    ("split", "Split by one person", "Same person, same shop, same day: several purchases that add up to more than $5,000", "cases",
     """SELECT FullName, Vendor, TransactionDate, SUM(Amount) AS Total
FROM pcards
WHERE Year = 2014
GROUP BY Vendor, FullName, TransactionDate
HAVING SUM(Amount) > 5000 AND COUNT(ID) > 1"""),
    ("people", "Split between people", "Same shop, same day, different people: more than $5,000 together", "cases",
     """SELECT Vendor, TransactionDate, SUM(Amount) AS Total
FROM pcards
WHERE Year = 2014
GROUP BY Vendor, TransactionDate
HAVING SUM(Amount) > 5000 AND COUNT(DISTINCT FullName) > 1"""),
    ("shops", "Split between shops", "Same person, same day, different shops: more than $5,000 together", "cases",
     """SELECT FullName, TransactionDate, SUM(Amount) AS Total
FROM pcards
WHERE Year = 2014
GROUP BY FullName, TransactionDate
HAVING SUM(Amount) > 5000 AND COUNT(DISTINCT Vendor) > 1"""),
    ("hotel", "Food on hotel days", "Hotel purchases on a day when the same person also bought food", "purchases",
     """WITH Food AS (
  SELECT DISTINCT TransactionDate, FullName
  FROM pcards
  WHERE Year = 2014 AND (MCC LIKE '%food%' OR MCC LIKE '%restaurant%')
)
SELECT p.FullName, p.TransactionDate, p.Vendor, p.Amount
FROM pcards AS p
JOIN Food AS f ON p.TransactionDate = f.TransactionDate AND p.FullName = f.FullName
WHERE p.Year = 2014
  AND (p.MCC LIKE '%hotel%' OR p.MCC LIKE '%motel%' OR p.MCC LIKE '%resort%' OR p.MCC LIKE '%inn%')"""),
]


def pcards():
    db = sqlite3.connect(f"file:{PCARDS}?mode=ro&immutable=1", uri=True)
    checks = [dict(id=i, title=t, rule=r, unit=u, sql=s, n=len(db.execute(s).fetchall())) for i, t, r, u, s in CHECKS]
    d = pd.read_sql("SELECT FullName, Month, Amount, TransactionDate FROM pcards WHERE Year = 2014", db)
    totals = {"single": d.Amount, "month": d.groupby(["FullName", "Month"]).Amount.sum(), "year": d.groupby("FullName").Amount.sum()}
    steps = {"single": range(1000, 10001, 500), "month": range(2000, 20001, 1000), "year": range(10000, 100001, 5000)}
    limits = {k: [[x, int((totals[k] > x).sum())] for x in steps[k]] for k in steps}
    size = d.Amount[(d.Amount > 2000) & (d.Amount <= 7000)]
    amounts = pd.cut(size, range(2000, 7001, 250)).value_counts(sort=False).tolist()  # 2,000 to 2,250, and so on
    save("pcards", {"checks": checks, "limits": limits, "amounts": amounts, "purchases": len(d), "spent": round(d.Amount.sum()), "people": d.FullName.nunique(),
                    "split_small": len(db.execute(CHECKS[3][4] + " AND MAX(Amount) <= 5000").fetchall())})
    day = pd.to_datetime(d.TransactionDate, format="%m/%d/%Y %H:%M:%S").dt.dayofyear
    return {"weeks": [round(x) for x in d.groupby(((day - 1) // 7).clip(upper=51)).Amount.sum()]}


def ev():
    d = pd.read_excel(EV)
    d.columns = ["id", "plug", "arrival", "departure", "stay", "wh", "given", "asked", "limited", "total", "bulk", "start", "end", "capacity"]
    d["kwh"], d["gain"], hour = d.wh / 1000, d.end - d.start, d.arrival.dt.hour
    d["time"] = np.select([hour.between(5, 11), hour.between(12, 17), hour.between(18, 22)], ["Morning", "Afternoon", "Evening"], "Night")
    d["driver"] = np.select([d.start < 20, d.start <= 60], ["Nearly empty", "Routine"], "Top-up")
    d["band"] = pd.cut(d.stay, [0, 15, 30, 45, 60, 999], labels=["5 to 15", "16 to 30", "31 to 45", "46 to 60", "Over 60"])
    views = {}
    for key, part in (("all", d), ("limited", d[d.limited == 1]), ("free", d[d.limited == 0])):
        views[key] = {
            "sessions": len(part), "kwh": round(part.kwh.median(), 1), "stay": round(part.stay.median()),
            "asked": round(part.asked.median() / 1000), "given": round(part.given.median() / 1000),
            "arrival": np.histogram(part.start, bins=range(0, 101, 5))[0].tolist(),
            "stays": [round(x, 1) for x in part.groupby("band", observed=False).kwh.median()],
            "gain": {t: [round(x) for x in part[part.time == t].gain.quantile([.25, .5, .75])] + [int((part.time == t).sum())] for t in ("Morning", "Afternoon", "Evening", "Night")},
        }
    drivers = [{"name": n, "sessions": len(g), "share": round(len(g) / len(d), 3), "limited": round(g.limited.mean(), 3), "kwh": round(g.kwh.median(), 1), "gain": round(g.gain.median())}
               for n, g in ((n, d[d.driver == n]) for n in ("Nearly empty", "Routine", "Top-up"))]
    save("ev", {"views": views, "drivers": drivers, "limited_share": round(d.limited.mean(), 3)})
    return {"hours": [int((hour == h).sum()) for h in range(24)]}


def bank():
    d = pd.read_csv(BANK)
    for name, start in (("records", "CRM"), ("service", "ServQ"), ("satisfaction", "Satisfaction"), ("loyalty", "Loyalty"), ("responsibility", "CSR_Ass")):
        d[name] = d[[c for c in d if c.startswith(start)]].mean(axis=1)
    labels = {"service": "Service quality", "responsibility": "Social responsibility", "records": "Relationship management", "loyalty": "Loyalty", "satisfaction": "Satisfaction"}
    outcomes = {}
    for y, xs in (("satisfaction", ["service", "responsibility", "records", "loyalty"]), ("loyalty", ["responsibility", "service", "satisfaction", "records"])):
        m = smf.ols(f"{y} ~ {' + '.join(xs)}", d).fit()
        outcomes[y] = {"r2": round(m.rsquared, 3), "drivers": [
            {"name": labels[x], "effect": round(m.params[x], 4), "low": round(m.conf_int().loc[x, 0], 3), "high": round(m.conf_int().loc[x, 1], 3)} for x in xs]}
    t = smf.ols("satisfaction ~ service * CustomerTenure", d).fit()
    lines = {"new": [t.params.Intercept, t.params.service],
             "regular": [t.params.Intercept + t.params.CustomerTenure, t.params.service + t.params["service:CustomerTenure"]]}
    save("bank", {"n": len(d), "regular": int(d.CustomerTenure.sum()), "outcomes": outcomes, "tenure_p": round(t.pvalues["service:CustomerTenure"], 4),
                  "lines": {k: [round(a, 3), round(b, 3)] for k, (a, b) in lines.items()}})
    return {"satisfaction": np.histogram(d.satisfaction, bins=np.arange(0.9, 5.2, 0.2))[0].tolist()}


# The 19 statements of the dissertation in short: number in the survey, words on the page. Same groups as in the dissertation.
STATEMENTS = {
    "product": [(1, "No toxic ingredients"), (2, "Good for my health"), (6, "Good for the environment"), (5, "Recyclable containers")],
    "others": [(4, "It has the safe ingredients I want"), (3, "I heard about harmful ingredients"), (11, "Friends use or recommend it"), (10, "Family use or recommend it"),
               (8, "Ranks higher in online shops"), (7, "Advertising"), (9, "Celebrities use or recommend it")],
    "ease": [(12, "Fits my lifestyle"), (14, "Easy to get"), (13, "Enough to choose from")],
    "buy": [(15, "To avoid harmful ingredients"), (18, "If it has a certificate"), (16, "Also for the environment"), (17, "If the brand is known as clean"), (19, "Because the price is about the same")],
}


def hair():
    d = pd.read_csv(HAIR)
    d.columns = ["time", "country", "gender", "age", "education", *range(1, 20)]
    d = d[d.country.isin(["Denmark", "Sweden", "Finland", "Norway"])].dropna()
    for group, items in STATEMENTS.items():
        d[group] = d[[n for n, _ in items]].mean(axis=1)
    m = smf.ols("buy ~ product + others + ease", d).fit()
    # Statements 3 and 4 are about ingredients. Does the result change when they count as opinion of the product?
    other = d.assign(product=d[[1, 2, 3, 4, 5, 6]].mean(axis=1), others=d[[7, 8, 9, 10, 11]].mean(axis=1))
    moved = smf.ols("buy ~ product + others + ease", other).fit()
    alpha = {g: len(i) / (len(i) - 1) * (1 - d[[n for n, _ in i]].var().sum() / d[[n for n, _ in i]].sum(axis=1).var()) for g, i in STATEMENTS.items()}
    people = {"all": d, "women": d[d.gender == "Female"], "men": d[d.gender == "Male"]}
    save("hair", {
        "n": len(d), "countries": d.country.value_counts().to_dict(), "young": round((d.age == "18 - 26").mean(), 3),
        "people": {k: len(p) for k, p in people.items()},
        # For everyone together. Split by gender, the answers of the one person who gave none could be worked out.
        "agree": {g: [[name, int((d[n] >= 4).sum())] for n, name in items] for g, items in STATEMENTS.items()},
        "average": {g: round(d[g].mean(), 2) for g in STATEMENTS}, "buy": {k: round(p.buy.mean(), 2) for k, p in people.items()},
        "model": {k: round(v, 4) for k, v in m.params.items()}, "p": {k: round(v, 4) for k, v in m.pvalues.items()}, "r2": round(m.rsquared, 3),
        "moved": {k: [round(moved.params[k], 4), round(moved.pvalues[k], 4)] for k in ("product", "others", "ease")},
        "alpha": {k: round(v, 2) for k, v in alpha.items()},
    })
    # Four blocks of 3 x 34 dots, one dot for each person. The number that agrees is filled from the left, so no single answer can be read.
    agree = [int((d[n] >= 4).sum()) for n in (11, 10, 7, 9)]
    return {"reasons": [[int(column * 3 + row < n) for column in range(34)] for n in agree for row in range(3)]}


if __name__ == "__main__":
    hero = visibility() | pcards() | ev() | bank() | hair()
    save("hero", hero)
    print({f.name: f.stat().st_size for f in OUT.glob("*.json")})
    print(hero)
