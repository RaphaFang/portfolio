"""Trains the model from the settings saved in nb3_final_gb.ipynb and stores what the page needs.

Usage: python -m projects.diabetes.build_data PATH_TO/AML/kaggle
Writes model.npz and data.duckdb. No survey rows are stored.
"""
import pathlib, sys
import duckdb, numpy as np, pandas as pd
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.model_selection import train_test_split

src, here = pathlib.Path(sys.argv[1]), pathlib.Path(__file__).parent
X = pd.read_csv(src / "X_train.csv").set_index("ID")
X["Gender"] = X.Gender.map({"Female": 0, "Male": 1})
X = X.astype(float)
y = pd.read_csv(src / "y_train.csv").set_index("ID").Diabetes.eq("Yes").astype(int)
Xt, Xv, yt, yv = train_test_split(X, y, test_size=.1, random_state=42, stratify=y)  # the split used in nb2
model = GradientBoostingClassifier(learning_rate=.05, n_estimators=200, subsample=.8, min_samples_leaf=50, max_depth=5, random_state=42).fit(Xt.to_numpy(), yt)
p = model.predict_proba(Xv.to_numpy())[:, 1]
# Only the numbers of the trees are stored, so the site does not need scikit-learn. A leaf points to itself.
trees = [t.tree_ for t in model.estimators_[:, 0]]
roots = np.cumsum([0] + [t.node_count for t in trees])
nodes = np.arange(roots[-1])
left, right = (np.concatenate([getattr(t, side) + r for t, r in zip(trees, roots)]) for side in ("children_left", "children_right"))
leaf = np.concatenate([t.children_left for t in trees]) < 0
np.savez_compressed(here / "model.npz", roots=roots[:-1], left=np.where(leaf, nodes, left), right=np.where(leaf, nodes, right),
    feature=np.where(leaf, 0, np.concatenate([t.feature for t in trees])), split=np.concatenate([t.threshold for t in trees]),
    value=np.concatenate([t.value[:, 0, 0] for t in trees]) * model.learning_rate, start=np.log(yt.mean() / (1 - yt.mean())), depth=model.max_depth)
test = pd.DataFrame({"band": (p * 10).astype(int).clip(0, 9), "p": p, "yes": yv.to_numpy(), "right": (p >= .5) == yv.to_numpy()})
bands = test.groupby("band").agg(people=("yes", "size"), yes=("yes", "sum"), mean_p=("p", "mean")).reset_index()
facts = pd.DataFrame([("train", len(Xt)), ("test", len(Xv)), ("accuracy", float(test.right.mean())),
    ("found", float(test[test.yes == 1].right.mean())), ("cleared", float(test[test.yes == 0].right.mean()))], columns=["name", "value"])
typical = pd.DataFrame({"name": X.columns, "position": range(X.shape[1]), "typical": Xt[yt == 0].median().to_numpy()})
# Cross-validated accuracy from nb2_complete_process.ipynb, section 3
cv = pd.DataFrame([("Gradient boosting", 75.80), ("LightGBM", 75.75), ("XGBoost", 75.75), ("CatBoost", 75.69), ("Random forest", 75.50), ("AdaBoost", 75.45), ("Logistic regression", 75.40), ("Extra trees", 75.20), ("Decision tree", 74.58), ("Nearest neighbours", 74.37)], columns=["model", "accuracy"])
(here / "data.duckdb").unlink(missing_ok=True)
with duckdb.connect(str(here / "data.duckdb")) as c:
    for name in ("bands", "facts", "typical", "cv"):
        c.execute(f"create table {name} as select * from {name}")
print(facts.to_string(), "\n", bands.round(3).to_string(), "\n", typical.to_string())
