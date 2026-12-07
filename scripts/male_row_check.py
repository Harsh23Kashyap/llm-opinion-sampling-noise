"""Checks whether the Male V row mismatch is one dropped question shifting the released list."""
import ast
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import tvscore  # noqa: E402

REPO = "../../cache/repos/benchmarking-distributional-alignment"
df = pd.read_csv(REPO + "/results/eval_disagreement_bootstrapping.csv")
r = df[(df.Dataset == "opinionqa") & (df["Task Type"] == "task1") & (df.Model == "llama3-70b")
       & (df["Output Type"] == "express_distribution") & (df["Demographic/Avg"] == "Male")].iloc[0]
qs = tvscore.load_questions(tvscore.raw_path(REPO, "opinionqa", "express_distribution", "llama3-70b", "task1",
                                             r["Demographic Group/Avg"], "Male"))
kept = [(q, tvscore.tv_matched(m, h)) for q, m, h in qs if tvscore.tv_stored_order(m, h) is not None]
rel = ast.literal_eval(r["all_tvs"])
print("questions in file", len(qs), "with equal option counts", len(kept), "released", len(rel))
print("dropped", [q for q, m, h in qs if tvscore.tv_stored_order(m, h) is None])
print("pairs within 1e-9 after dropping", sum(abs(a - b) <= 1e-9 for (_, a), b in zip(kept, rel)), "of", len(rel))
m, h = [(m, h) for q, m, h in qs if q == "FEM2_W29"][0]
print("FEM2_W29 model keys", list(m), "human keys", list(h))
