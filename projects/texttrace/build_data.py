"""Repacks the trained detector and counts its answers on the test texts.

Usage: python -m projects.texttrace.build_data PATH_TO/TextTrace-AI-or-Human
The weights are not changed. They are only stored in a form that needs less memory when loaded.
None of the test texts are stored, only how many got each answer.
"""
import pathlib
import sys

import duckdb
import joblib
import numpy as np

src, here = pathlib.Path(sys.argv[1]), pathlib.Path(__file__).parent
union = joblib.load(src / "data/tfidf_features/tfidf_clean.joblib")
five, six = (joblib.load(src / f"models/lr_baseline_{n}_clean.joblib") for n in ("5class", "q3_6class"))
assert [n for n, _ in union.transformer_list] == ["word", "char"] and not union.transformer_weights
out = {}
for name, vec in union.transformer_list:
    terms = sorted(vec.vocabulary_, key=vec.vocabulary_.get)
    assert [vec.vocabulary_[t] for t in terms] == list(range(len(terms))) and not any("\n" in t for t in terms)
    out[name + "_terms"] = np.frombuffer("\n".join(terms).encode(), np.uint8)
    out[name + "_idf"] = vec.idf_
for name, m in (("five", five), ("six", six)):
    out |= {name + "_coef": m.coef_, name + "_start": m.intercept_, name + "_classes": m.classes_.astype(str)}
np.savez_compressed(here / "model.npz", **out)

(here / "data.duckdb").unlink(missing_ok=True)
with duckdb.connect(str(here / "data.duckdb")) as db:
    # Only the conference reviews have a year. It is in their id, such as ICLR2017-...
    db.execute("""create table answers as
        select case when source = 'peer_review' then regexp_extract(id, '^(ICLR|NeurIPS)[0-9]{4}-', 1) when source like 'aita%' then 'Reddit posts'
                    when source = 'oeq' then 'Questions' when source = 'mirage_dig' then 'MIRAGE DIG' when source = 'mirage_sig' then 'MIRAGE SIG' end as source,
               nullif(regexp_extract(id, '^(?:ICLR|NeurIPS)([0-9]{4})-', 1), '')::smallint as year,
               label, task, case when label = 'human' then 'human' else model end as writer, case when p_ai >= 0.5 then 'ai' else 'human' end as said, pred_task, pred_model, count(*)::int as texts
        from read_parquet(?) group by all order by all""", [str(src / "data/app_inputs/corpus_predictions.parquet")])
    print(db.sql("select sum(texts), count(*), avg(((said = 'human') = (label = 'human'))::int) from answers"))
