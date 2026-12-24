"""Rebuild data.duckdb from the source repository.

    python projects/reports/build_data.py /path/to/News-and-Market-Sentiment-Analytics

The per-report answers are not in the repository, but its notebooks keep their
printed results. This script reads those tables, turns every share back into a
count, and stops if the totals do not match the tables printed in the report.
"""
import json
import re
import sys
from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent
CLAUDE = "claude-opus-5-5_subagent"
RUNS = {  # name in the notebooks: (id, method, thinking)
    "qwen3.8-27b_think-false": ("full", "full", False),
    "qwen3.8-27b_think-medium": ("full_think", "full", True),
    "qwen3.8-27b_think-false_rag": ("rag", "rag", False),
    "qwen3.8-27b_think-medium_rag": ("rag_think", "rag", True),
    CLAUDE: ("claude", "full", None),
}
SAMPLES = {"ordinary": "", "long": "testing_20_more/"}

# Tables 2 to 5 of the report, typed in from the images: numbers, other, overall (%), total minutes.
REPORT = {
    "ordinary": {"full": (96.8, 95.5, 96.0, 209), "full_think": (96.9, 95.5, 96.0, 264), "rag": (96.0, 96.1, 96.0, 129),
                 "rag_think": (96.3, 95.3, 95.7, 183), "claude": (99.4, 99.2, 99.3, None)},
    "long": {"full": (90.3, 70.0, 77.8, 289), "full_think": (93.5, 74.0, 81.5, 260), "rag": (88.7, 71.0, 77.8, 28),
             "rag_think": (93.5, 73.0, 80.9, 62), "claude": (98.4, 92.3, 97.3, None)},
}
# Names, descriptions and order follow Table 1 of the report.
QUESTIONS = [
    ("profit_loss", "Profit or loss", "number", "The result for the year."),
    ("equity", "Equity", "number", "Total equity at the end of the year."),
    ("total_assets", "Total assets", "number", "Total assets at the end of the year."),
    ("gross_profit", "Gross profit", "number", "Gross profit or loss for the year."),
    ("cash", "Cash", "number", "Cash and cash equivalents at the end of the year."),
    ("short_term_liabilities", "Short-term liabilities", "number", "Total short-term liabilities, without provisions."),
    ("avg_employees", "Average employees", "number", "Average number of full-time employees, if the report gives one."),
    ("auditor_assistance", "Auditor assistance", "text", "Audit, extended review, review, compilation or none."),
    ("going_concern_uncertainty", "Going concern uncertainty", "text", "Is there real doubt that the company can continue?"),
    ("assets_pledged", "Assets pledged", "text", "Are assets given as security for debt?"),
    ("pledge_amounts", "Pledge amounts", "text", "Every pledged amount. All of them must match."),
    ("lease_obligation", "Lease obligation", "text", "Does the company have lease or rental obligations?"),
    ("annual_lease_amount", "Annual lease amount", "text", "The yearly lease or rent payment, if stated."),
    ("operating_status", "Operating status", "text", "Active, holding company only, dormant or winding down."),
    ("funding_dependency", "Funding dependency", "text", "Who the company depends on for money. The whole list must match."),
    ("risk_factors", "Risk factors", "text", "The risks the report names. The whole list must match."),
    ("outlook", "Outlook", "text", "What management expects: positive, neutral, negative or not stated."),
]


def printed(path):
    """All text output of a notebook."""
    out = []
    for cell in json.loads(path.read_text(encoding="utf-8"))["cells"]:
        for o in cell.get("outputs", []):
            out.append("".join(o.get("text", []) or o.get("data", {}).get("text/plain", [])))
    return "\n".join(out)


def table(text, title):
    """A printed question by run table: {(question, run): value}."""
    lines = text[text.index(title):].splitlines()[1:]
    runs, found = lines[0].split()[1:], {}
    for line in lines[2:]:
        if not line.strip():
            break
        field, *values = line.split()
        found |= {(field, run): float(v) for run, v in zip(runs, values, strict=True)}
    return found


def rows_by_run(text, start):
    """Printed lines that begin with a run name, after `start`: {run: [cells]}."""
    found = {}
    for line in text[text.index(start):].splitlines():
        cells = line.split()
        if cells and cells[0] in RUNS and cells[0] not in found:
            found[cells[0]] = cells[1:]
    return found


def build(source):
    question_rows, score_rows, quote_rows = [], [], []
    for sample, folder in SAMPLES.items():
        books = source / folder / "notebooks"
        numbers, other = printed(books / "09_evaluate_numbers.ipynb"), printed(books / "10_evaluate_non_numbers.ipynb")
        share, cells = table(numbers, "Share correct per question and run:"), table(numbers, "Compared cells per question and run:")
        x_share, x_cells = table(other, "Share agree, XBRL as reference:"), table(other, "Rows, XBRL as reference:")
        c_share = table(other, "Share agree with Claude (Claude not scored):")
        n_reports = {"ordinary": 100, "long": 10}[sample]
        seconds = rows_by_run(printed(books / "07_collect_results.ipynb"), "wall_s")
        quotes = rows_by_run(printed(books / "12_check_evidence.ipynb").split("\n\n")[1], "level")
        search = re.findall(r"characters, ([\d.]+) s", printed(books / "05_retrieve_rag.ipynb"))
        assert len(search) == n_reports

        for run, (rid, _, _) in RUNS.items():
            total = {"number": [0, 0], "text": [0, 0]}
            for field, _, kind, _ in QUESTIONS:
                if kind == "number":
                    n = int(cells[field, run])
                    right = round(share[field, run] * n)
                    from_key = n
                else:
                    from_key = int(x_cells.get((field, run), 0))
                    right = round(x_share.get((field, run), 0) * from_key)
                    n = from_key
                    if run != CLAUDE and n < n_reports:  # Claude is the reference for the rest
                        right += round(c_share[field, run] * (n_reports - from_key))
                        n = n_reports
                total[kind][0] += right
                total[kind][1] += n
                question_rows.append((sample, rid, field, right, n, from_key))
            (a, b), (c, d) = total["number"], total["text"]
            minutes = float(seconds[run][0]) / 60 if run in seconds else None
            mine = tuple(round(100 * x, 1) for x in (a / b, c / d, (a + c) / (b + d))) + (minutes and round(minutes),)
            assert mine == REPORT[sample][rid], (sample, rid, mine, REPORT[sample][rid])
            search_minutes = sum(map(float, search)) / 60 if "rag" in rid else None
            score_rows.append((sample, rid, a, b, c, d, minutes, search_minutes))
            quote_rows.append((sample, rid, *map(int, quotes[run])))

    hand = printed(source / "notebooks/11_hand_check_claude.ipynb")
    checked = int(re.search(r"of (\d+) cells marked", hand)[1])
    right = round(float(re.search(r"Claude correct: ([\d.]+)", hand)[1]) * checked)

    target = HERE / "data.duckdb"
    target.unlink(missing_ok=True)
    with duckdb.connect(str(target)) as db:
        db.execute("create table runs(id text, method text, thinking boolean)")
        db.executemany("insert into runs values (?,?,?)", list(RUNS.values()))
        db.execute("create table questions(pos int, id text, name text, kind text, about text)")
        db.executemany("insert into questions values (?,?,?,?,?)", [(i, *q) for i, q in enumerate(QUESTIONS, 1)])
        db.execute("create table scores(sample text, run text, number_right int, number_n int, text_right int, text_n int, minutes double, search_minutes double)")
        db.executemany("insert into scores values (?,?,?,?,?,?,?,?)", score_rows)
        db.execute("create table by_question(sample text, run text, question text, n_right int, n int, n_xbrl int)")
        db.executemany("insert into by_question values (?,?,?,?,?,?)", question_rows)
        db.execute("create table quotes(sample text, run text, exact int, spaces int, close int, not_found int)")
        db.executemany("insert into quotes values (?,?,?,?,?,?)", quote_rows)
        db.execute("create table hand_check(n_right int, n int)")
        db.execute("insert into hand_check values (?,?)", [right, checked])
    print(f"wrote {target}: {len(question_rows)} question rows, totals match the report")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    build(Path(sys.argv[1]))
