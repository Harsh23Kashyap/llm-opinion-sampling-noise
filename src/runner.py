"""Sealed runner for the primary analysis. Refuses to start if the seal is broken or the run directory exists."""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
sys.path.insert(0, "../../toolkit")
import tvscore  # noqa: E402
from prt import integrity  # noqa: E402

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
REPO = "../../cache/repos/benchmarking-distributional-alignment"
MODELS = ["gpt-3.5-turbo-0125", "gpt-4", "anthropic_haiku", "anthropic_opus", "llama3-70b"]
COHORT = [("nytimes", "task1"), ("nytimes", "task3_easy_hard"), ("globalvalues", "task1"), ("globalvalues", "task3_easy_hard")]
N_DRAWS, REPS, BOOT, SEED, MARGIN = 30, 200, 2000, 20261202, 0.015


def cell_files(repo, dataset, output_type, model, task):
    base = os.path.join(repo, "results", dataset, output_type, model, task)
    out = {}
    if not os.path.isdir(base):
        return out
    for group in sorted(os.listdir(base)):
        gdir = os.path.join(base, group)
        if os.path.isdir(gdir):
            for name in sorted(os.listdir(gdir)):
                if name.endswith(".json"):
                    out[(group, name[:-5])] = os.path.join(gdir, name)
    return out


def score_model(repo, model, cohort, rng, positive_control=False):
    recs, key_order_diffs = [], 0
    for dataset, task in cohort:
        vfiles = cell_files(repo, dataset, "express_distribution", model, task)
        sfiles = cell_files(repo, dataset, "sequence", model, task)
        for key in sorted(set(vfiles) & set(sfiles)):
            seq = {q: (m, h) for q, m, h in tvscore.load_questions(sfiles[key])}
            for q, vm, vh in tvscore.load_questions(vfiles[key]):
                if q not in seq:
                    continue
                sm, sh = seq[q]
                if positive_control:
                    keys = sorted(vm)
                    p = np.clip(np.array([float(vm[k]) for k in keys]), 0, None)
                    if p.sum() <= 0:
                        continue
                    draw = rng.multinomial(N_DRAWS, p / p.sum()) / N_DRAWS
                    sm = dict(zip(keys, draw))
                for dist, hum in ((vm, vh), (sm, sh)):
                    so = tvscore.tv_stored_order(dist, hum)
                    if so is None or abs(so - tvscore.tv_matched(dist, hum)) > 1e-12:
                        key_order_diffs += 1
                recs.append({"cluster": f"{dataset}:{q}", "tv_v": tvscore.tv_matched(vm, vh),
                             "tv_seq": tvscore.tv_matched(sm, sh),
                             "tv_resampled_v": tvscore.multinomial_tv(vm, vh, N_DRAWS, rng, REPS)})
    return recs, key_order_diffs


def cluster_means(recs, field):
    acc = {}
    for r in recs:
        acc.setdefault(r["cluster"], []).append(r[field])
    names = sorted(acc)
    return names, np.array([np.nanmean(acc[n]) for n in names])


def summarize(per_model, rng):
    names = sorted(set().union(*[{r["cluster"] for r in recs} for recs in per_model.values()]))
    idx = {n: i for i, n in enumerate(names)}
    mats = {}
    for field in ("tv_v", "tv_seq", "tv_resampled_v"):
        m = np.full((len(per_model), len(names)), np.nan)
        for j, recs in enumerate(per_model.values()):
            cn, vals = cluster_means(recs, field)
            for n, v in zip(cn, vals):
                m[j, idx[n]] = v
        mats[field] = m
    d = mats["tv_seq"] - mats["tv_resampled_v"]
    gap = mats["tv_seq"] - mats["tv_v"]
    boots = np.empty((BOOT, len(per_model)))
    pooled = np.empty(BOOT)
    for b in range(BOOT):
        pick = rng.integers(0, len(names), len(names))
        per = np.nanmean(d[:, pick], axis=1)
        boots[b] = per
        pooled[b] = per.mean()
    out = {"clusters": len(names), "models": {}}
    for j, model in enumerate(per_model):
        lo, hi = np.percentile(boots[:, j], [2.5, 97.5])
        out["models"][model] = {
            "pairs": len(per_model[model]), "mean_tv_v": float(np.nanmean(mats["tv_v"][j])),
            "mean_tv_seq": float(np.nanmean(mats["tv_seq"][j])),
            "mean_tv_resampled_v": float(np.nanmean(mats["tv_resampled_v"][j])),
            "D": float(np.nanmean(d[j])), "D_ci95": [float(lo), float(hi)],
            "gap_seq_minus_v": float(np.nanmean(gap[j])),
            "share_explained": float(np.nanmean(mats["tv_resampled_v"][j] - mats["tv_v"][j]) / np.nanmean(gap[j]))}
    lo, hi = np.percentile(pooled, [2.5, 97.5])
    pooled_d = float(np.mean([v["D"] for v in out["models"].values()]))
    if lo > MARGIN:
        verdict = "gap remains after sampling noise"
    elif lo >= -MARGIN and hi <= MARGIN:
        verdict = "tie: sampling noise accounts for the gap"
    elif hi < -MARGIN:
        verdict = "sampling beats its verbalized distribution"
    else:
        verdict = "inconclusive"
    out["pooled"] = {"D": pooled_d, "D_ci95": [float(lo), float(hi)], "ci95_halfwidth": float((hi - lo) / 2),
                     "margin": MARGIN, "verdict": verdict}
    return out


def run(run_name, repo=REPO, pkg=PKG, cohort=COHORT, models=MODELS, positive_control=False, seed=SEED):
    broken = integrity.check_seal(pkg)
    if broken:
        raise SystemExit(f"seal check failed: {broken}")
    run_dir = os.path.join(pkg, "results", run_name)
    if os.path.exists(run_dir):
        raise SystemExit(f"refusing to overwrite {run_dir}")
    os.makedirs(run_dir)
    progress = os.path.join(run_dir, "progress.jsonl")
    rng = np.random.default_rng(seed)
    per_model, key_diffs = {}, {}
    for model in models:
        recs, kd = score_model(repo, model, cohort, rng, positive_control)
        per_model[model], key_diffs[model] = recs, kd
        integrity.append_progress(progress, {"model": model, "pairs": len(recs), "key_order_diffs": kd})
    summary = summarize(per_model, rng)
    summary.update({"run": run_name, "positive_control": positive_control, "seed": seed, "cohort": cohort,
                    "key_order_diffs": key_diffs})
    with integrity.open_new(os.path.join(run_dir, "summary.json")) as f:
        json.dump(summary, f, indent=1)
    with integrity.open_new(os.path.join(run_dir, "pairs.jsonl")) as f:
        for model, recs in per_model.items():
            for r in recs:
                f.write(json.dumps({"model": model, **r}) + "\n")
    return summary


if __name__ == "__main__":
    args = sys.argv[1:]
    seed = int(args[args.index("--seed") + 1]) if "--seed" in args else SEED
    print(json.dumps(run(args[0], positive_control="--positive-control" in args, seed=seed)["pooled"], indent=1))
