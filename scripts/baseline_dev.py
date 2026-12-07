"""Released-output replay on the development slice: OpinionQA, persona steering, V and Seq."""
import ast
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import tvscore  # noqa: E402

MODELS = ["gpt-3.5-turbo-0125", "gpt-4", "anthropic_haiku", "anthropic_opus", "llama3-70b"]
REPO = "../../cache/repos/benchmarking-distributional-alignment"
OUT = os.path.join(os.path.dirname(__file__), "..", "results", "baseline", "baseline_dev.json")


def main():
    df = pd.read_csv(os.path.join(REPO, "results", "eval_disagreement_bootstrapping.csv"))
    sl = df[(df["Dataset"] == "opinionqa") & (df["Task Type"] == "task1")
            & (df["Output Type"].isin(tvscore.OUTPUT_TYPES.values())) & (df["Model"].isin(MODELS))]
    pairs = within = order_diff = released_nan = 0
    misses, rows = [], []
    for _, r in sl.iterrows():
        path = tvscore.raw_path(REPO, "opinionqa", r["Output Type"], r["Model"], "task1",
                                r["Demographic Group/Avg"], r["Demographic/Avg"])
        qs = tvscore.load_questions(path)
        ours = [tvscore.tv_matched(m, h) for _, m, h in qs]
        stored = [tvscore.tv_stored_order(m, h) for _, m, h in qs]
        released = [None if x is None else float(x) for x in ast.literal_eval(r["all_tvs"].replace("nan", "None"))]
        if len(released) != len(ours):
            misses.append({"row": [r["Model"], r["Output Type"], r["Demographic/Avg"]],
                           "reason": f"length {len(ours)} vs released {len(released)}"})
        for i, (a, b) in enumerate(zip(ours, released)):
            pairs += 1
            if b is None:
                released_nan += 1
                if len(misses) < 50:
                    misses.append({"row": [r["Model"], r["Output Type"], r["Demographic/Avg"]], "q": qs[i][0],
                                   "ours": a, "released": "nan", "stored_order": stored[i]})
            elif abs(a - b) <= 1e-9:
                within += 1
            elif len(misses) < 50:
                misses.append({"row": [r["Model"], r["Output Type"], r["Demographic/Avg"]], "q": qs[i][0],
                               "ours": a, "released": b, "stored_order": stored[i]})
        order_diff += sum(1 for a, s in zip(ours, stored) if s is None or abs(a - s) > 1e-12)
        rows.append({"model": r["Model"], "output": r["Output Type"], "group": r["Demographic/Avg"],
                     "n": len(ours), "ours_mean": float(np.mean(ours)), "released_TV": float(r["TV"])})
    rdf = pd.DataFrame(rows)
    by_model = rdf.groupby(["model", "output"])["ours_mean"].mean().unstack()
    result = {"slice": "opinionqa task1 V and Seq", "rows": len(rows), "pairs": pairs, "within_1e-9": within, "released_nan": released_nan,
              "stored_order_differs": order_diff,
              "max_row_mean_diff": float((rdf["ours_mean"] - rdf["released_TV"]).abs().max()),
              "model_means": by_model.round(5).to_dict(orient="index"),
              "v_below_seq": int((by_model["express_distribution"] < by_model["sequence"]).sum()),
              "models": int(len(by_model)), "row_table": rows, "misses": misses}
    with open(OUT, "x") as f:
        json.dump(result, f, indent=1)
    print(json.dumps({k: v for k, v in result.items() if k not in ("row_table",)}, indent=1))


if __name__ == "__main__":
    main()
