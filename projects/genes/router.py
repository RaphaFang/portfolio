from pathlib import Path

import duckdb
from fastapi import APIRouter, HTTPException

router = APIRouter()
db = duckdb.connect(str(Path(__file__).parent / "data.duckdb"), read_only=True)


def rows(sql, *args):
    return db.cursor().execute(sql, args).fetchall()


def dicts(sql):
    c = db.cursor().execute(sql)
    return [dict(zip([d[0] for d in c.description], r)) for r in c.fetchall()]


@router.get("/sets")
def sets():
    """All 50 gene sets from the saved run, the five in the report, and the two extra checks."""
    return {"patients": {"relapse": 69, "no_relapse": 217}, "ranked_genes": rows("select count(*) from gene")[0][0],
            "sets": dicts("select * from gene_set order by id"), "report": dicts("select * from report"), "checks": dicts('select * from "check"')}


@router.get("/size")
def size():
    """T2 by number of genes for 69 and 217 patients: its average when the groups do not differ, and the 5% limit."""
    return {k: [r[i] for r in rows("select genes, round(average, 1), round(needed, 1) from size order by genes")] for i, k in enumerate(("genes", "average", "needed"))}


@router.get("/curve/{set_id}")
def curve(set_id: str):
    """The running enrichment score, computed here from the ranked list (compute_enrichment_score in GSEA_functions.R)."""
    hits = rows("select rank, gene, score from member join gene using (rank) where id = ? order by rank", set_id)
    if not hits:
        raise HTTPException(404, "Unknown gene set")
    n = rows("select count(*) from gene")[0][0]
    total, down = sum(abs(s) for _, _, s in hits), 1 / (n - len(hits))
    points, up, last = [[0, 0.0]], 0.0, 0
    for i, (rank, _, score) in enumerate(hits):
        # Only the corners are needed: the line falls evenly between two genes of the set
        if rank - 1 > last:
            points.append([rank - 1, up - (rank - 1 - i) * down])
        up += abs(score) / total
        points.append([rank, up - (rank - 1 - i) * down])
        last = rank
    if last < n:
        points.append([n, 0.0])
    peak = max(points, key=lambda p: abs(p[1]))
    return {"id": set_id, "ranked_genes": n, "points": [[r, round(e, 5)] for r, e in points], "peak": {"rank": peak[0], "es": peak[1]},
            "ranks": [r for r, _, _ in hits]}
