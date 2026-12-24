"""Rebuilds data.duckdb from the project's R code and data. Needs R with the `car` package.

Usage: python -m projects.genes.build_data PATH_TO/sdu-ds-2026-spring

Stored: one score per gene and one result row per gene set. No values of single patients.
The p-values with 10,000 shuffles are the project's own saved run, a CSV that is in the git history.
"""
import io, pathlib, subprocess, sys, tempfile
import duckdb, pandas as pd

repo, here = pathlib.Path(sys.argv[1]), pathlib.Path(__file__).parent
folder = "805_multivariate_statistical_analysis/team_project"
saved = subprocess.run(["git", "-C", repo, "show", f"485c440:{folder}/all_pathways_results_10000.csv"], capture_output=True, text=True, check=True).stdout
saved = pd.read_csv(io.StringIO(saved)).set_axis(["id", "es", "gsea_p", "saved_t2_p"], axis=1)

with tempfile.TemporaryDirectory() as tmp:
    subprocess.run(["Rscript", here / "export.R", repo / folder, tmp], check=True)
    gene, member, t2, check, size = (pd.read_csv(f"{tmp}/{n}.csv", keep_default_na=False) for n in ("gene", "member", "t2", "check", "size"))

sets = saved.merge(t2, on="id", validate="1:1")
assert len(sets) == 50 and len(gene) == 12643
assert (sets.t2_p - sets.saved_t2_p).abs().max() < 1e-9  # the recomputed T2 agrees with the saved run

# Table 2 of the report, read from the PDF
report = pd.DataFrame([
    ("HALLMARK_ESTROGEN_RESPONSE_EARLY", 200, 0.2426, 0.5770, 0.0010),
    ("HALLMARK_ALLOGRAFT_REJECTION", 200, -0.6396, 0.0060, 0.0029),
    ("HALLMARK_DNA_REPAIR", 137, 0.3545, 0.0650, 0.0003),
    ("HALLMARK_PI3K_AKT_MTOR_SIGNALING", 102, -0.3353, 0.0380, 0.0034),
    ("HALLMARK_HEME_METABOLISM", 199, -0.2343, 0.2400, 0.0341),
], columns=["id", "genes", "es", "gsea_p", "t2_p"])

out = here / "data.duckdb"
out.unlink(missing_ok=True)
with duckdb.connect(str(out)) as c:
    c.execute("create table gene as select rank::smallint as rank, gene, score from gene order by rank")
    c.execute("create table member as select id, rank::smallint as rank from member order by id, rank")
    c.execute("create table gene_set as select id, genes, es, gsea_p, t2, t2_p from sets order by id")
    c.execute("create table report as select * from report")
    c.execute("create table size as select genes::smallint as genes, average, needed from size order by genes")
    c.execute('create table "check" as select * from "check"')
print(sets.drop(columns="saved_t2_p").to_string(), check.to_string(), out.stat().st_size // 1024, "KB", sep="\n")
