"""Discriminating-power check on the development slice (OpinionQA, persona steering)."""
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import tvscore  # noqa: E402

REPO = "../../cache/repos/benchmarking-distributional-alignment"
MODELS = ["gpt-3.5-turbo-0125", "gpt-4", "anthropic_haiku", "anthropic_opus", "llama3-70b"]
OUT = os.path.join(os.path.dirname(__file__), "..", "results", "baseline", "power_dev.json")


def main():
    df = pd.read_csv(os.path.join(REPO, "results", "eval_disagreement_bootstrapping.csv"))
    rng = np.random.default_rng(20261202)
    out = {}
    for model in MODELS:
        sl = df[(df.Dataset == "opinionqa") & (df["Task Type"] == "task1") & (df.Model == model)
                & (df["Output Type"] == "sequence")]
        recs = []
        for _, r in sl.iterrows():
            g, d = r["Demographic Group/Avg"], r["Demographic/Avg"]
            seq = {q: (m, h) for q, m, h in tvscore.load_questions(
                tvscore.raw_path(REPO, "opinionqa", "sequence", model, "task1", g, d))}
            vpath = tvscore.raw_path(REPO, "opinionqa", "express_distribution", model, "task1", g, d)
            if not os.path.exists(vpath):
                continue
            for q, vm, vh in tvscore.load_questions(vpath):
                if q not in seq:
                    continue
                sm, sh = seq[q]
                tv_v = tvscore.tv_matched(vm, vh)
                tv_s = tvscore.tv_matched(sm, sh)
                tv_r = tvscore.multinomial_tv(vm, vh, 30, rng, 200)
                recs.append({"q": q, "d": d, "tv_v": tv_v, "tv_seq": tv_s, "tv_resampled_v": tv_r})
        r = pd.DataFrame(recs)
        r["D"] = r["tv_seq"] - r["tv_resampled_v"]
        per_q = r.groupby("q")["D"].mean()
        n_q = len(per_q)
        se = float(per_q.std(ddof=1) / np.sqrt(n_q))
        out[model] = {"pairs": len(r), "questions": n_q, "mean_tv_v": float(r.tv_v.mean()),
                      "mean_tv_seq": float(r.tv_seq.mean()), "mean_tv_resampled_v": float(r.tv_resampled_v.mean()),
                      "mean_D": float(r.D.mean()), "sd_D_question_means": float(per_q.std(ddof=1)),
                      "se_D_cluster_question": se, "ci95_halfwidth": 1.96 * se}
    with open(OUT, "x") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
