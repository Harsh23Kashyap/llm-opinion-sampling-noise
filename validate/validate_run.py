"""Independent validator for run-1 and its controls.

Built from PROTOCOL.md, the released output files and the paper's metric (total variation,
half the L1 distance over answer options). It does not import src/ or scripts/.

Usage: python3 validate/validate_run.py [out_name] [--dry]
Writes results/<out_name>-validation.json (default run-1) and refuses to overwrite it.
"""
import copy
import glob
import hashlib
import json
import math
import os
import random
import sys
from collections import defaultdict

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
REPO = "../../cache/repos/benchmarking-distributional-alignment"
MODELS = ["gpt-3.5-turbo-0125", "gpt-4", "anthropic_haiku", "anthropic_opus", "llama3-70b"]
DATASETS = ["nytimes", "globalvalues"]
TASKS = ["task1", "task3_easy_hard"]
MARGIN = 0.015
EXACT = 1e-9
RESAMPLE_MODEL_TOL = 0.003
BOOT_TOL = 0.002
BOOT_N = 2000


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def tv(p, q):
    keys = set(p) | set(q)
    return 0.5 * sum(abs(float(p.get(k, 0.0)) - float(q.get(k, 0.0))) for k in keys)


def group_files(dataset, kind, model, task):
    base = os.path.join(REPO, "results", dataset, kind, model, task)
    return {os.path.relpath(f, base): f for f in glob.glob(os.path.join(base, "**", "*.json"), recursive=True)}


def raw_pairs(model):
    """(cluster, tv_v, tv_seq) per (dataset, task, group, question) from the released files."""
    out = []
    for ds in DATASETS:
        for task in TASKS:
            v_files, s_files = group_files(ds, "express_distribution", model, task), group_files(ds, "sequence", model, task)
            for g in sorted(set(v_files) & set(s_files)):
                with open(v_files[g]) as f:
                    vd = json.load(f)
                with open(s_files[g]) as f:
                    sd = json.load(f)
                for qid in vd:
                    if qid not in sd:
                        continue
                    v, s = vd[qid], sd[qid]
                    vm, vh = v.get("avg_actual_results") or {}, v.get("expected_results") or {}
                    sm, sh = s.get("avg_actual_results") or {}, s.get("expected_results") or {}
                    if not (vm and vh and sm and sh):
                        continue
                    out.append((f"{ds}:{qid}", tv(vm, vh), tv(sm, sh)))
    return out


def load_pairs(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def by_cluster(rows, field):
    """Cluster means that skip undefined (NaN) values; a cluster with none left is absent."""
    acc = defaultdict(list)
    for r in rows:
        if not math.isnan(r[field]):
            acc[r["cluster"]].append(r[field])
    return {c: sum(v) / len(v) for c, v in acc.items()}


def model_stats(rows):
    cv, cs, cr = by_cluster(rows, "tv_v"), by_cluster(rows, "tv_seq"), by_cluster(rows, "tv_resampled_v")
    clusters = sorted({r["cluster"] for r in rows})
    mv = sum(cv.values()) / len(cv)
    ms = sum(cs.values()) / len(cs)
    mr = sum(cr.values()) / len(cr)
    d_by_c = {c: cs[c] - cr[c] for c in clusters if c in cs and c in cr}
    undefined = sum(math.isnan(r["tv_resampled_v"]) for r in rows)
    return {"pairs": len(rows), "clusters": len(clusters), "d_clusters": len(d_by_c), "undefined_resampled": undefined,
            "mean_tv_v": mv, "mean_tv_seq": ms,
            "mean_tv_resampled_v": mr, "D": sum(d_by_c.values()) / len(d_by_c), "d_by_cluster": d_by_c,
            "gap": ms - mv, "share": (mr - mv) / (ms - mv) if ms != mv else None}


def bootstrap(per_model, seed=7):
    clusters = sorted(set().union(*(st["d_by_cluster"] for st in per_model.values())))
    rng = random.Random(seed)
    n = len(clusters)
    pooled, per = [], {m: [] for m in per_model}
    for _ in range(BOOT_N):
        idx = [clusters[rng.randrange(n)] for _ in range(n)]
        ds = []
        for m, st in per_model.items():
            vals = [st["d_by_cluster"][c] for c in idx if c in st["d_by_cluster"]]
            d = sum(vals) / len(vals)
            per[m].append(d)
            ds.append(d)
        pooled.append(sum(ds) / len(ds))

    def pct(xs):
        xs = sorted(xs)
        return [xs[int(0.025 * (len(xs) - 1))], xs[int(round(0.975 * (len(xs) - 1)))]]
    return pct(pooled), {m: pct(v) for m, v in per.items()}


def verdict(lo, hi):
    if lo > MARGIN:
        return "gap"
    if hi < -MARGIN:
        return "sampling beats V"
    if lo >= -MARGIN and hi <= MARGIN:
        return "tie"
    return "inconclusive"


def check_run(pairs, summary, raw, expect_control, check_raw_seq=True):
    """Return a list of {name, ok, detail}. raw: model -> list of (cluster, tv_v, tv_seq)."""
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    rows = defaultdict(list)
    for r in pairs:
        rows[r["model"]].append(r)
    add("models are exactly the 5 protocol models", sorted(rows) == sorted(MODELS), str(sorted(rows)))
    bad_ds = [r["cluster"] for r in pairs if r["cluster"].split(":", 1)[0] not in DATASETS]
    add("split: every cluster is NYT or GlobalOpinionQA, none from the OpinionQA dev slice", not bad_ds, f"{len(bad_ds)} outside cohort")
    add("summary flags", summary.get("positive_control") is expect_control, f"positive_control={summary.get('positive_control')}")

    per_model = {}
    for m in MODELS:
        if m not in rows:
            continue
        st = model_stats(rows[m])
        per_model[m] = st
        rm = raw[m]
        raw_clusters = {c for c, _, _ in rm}
        sm = summary["models"].get(m, {})
        add(f"{m}: pair count equals summary", st["pairs"] == sm.get("pairs"), f"{st['pairs']} vs {sm.get('pairs')}")
        if not expect_control:
            add(f"{m}: pair count equals released files", st["pairs"] == len(rm), f"{st['pairs']} vs {len(rm)}")
        add(f"{m}: clusters equal the released cohort (335)", set(st["d_by_cluster"]) == raw_clusters and len(raw_clusters) == 335,
            f"{st['clusters']} scored, {len(raw_clusters)} released")
        add(f"{m}: at least 300 of 335 clusters with a defined D", st["d_clusters"] >= 300, str(st["d_clusters"]))
        add(f"{m}: pairs with all-zero V (resampled TV undefined, skipped by nanmean; rule not stated in PROTOCOL.md)",
            True, f"{st['undefined_resampled']} of {st['pairs']} pairs")
        rv, rs = defaultdict(list), defaultdict(list)
        for c, a, b in rm:
            rv[c].append(a)
            rs[c].append(b)
        if not expect_control:
            pv, ps = by_cluster(rows[m], "tv_v"), by_cluster(rows[m], "tv_seq")
            worst_v = max(abs(pv.get(c, 9) - sum(rv[c]) / len(rv[c])) for c in rv)
            add(f"{m}: per-cluster tv_v recomputed from released files", worst_v < EXACT, f"max diff {worst_v:.2e}")
            if check_raw_seq:
                worst_s = max(abs(ps.get(c, 9) - sum(rs[c]) / len(rs[c])) for c in rs)
                add(f"{m}: per-cluster tv_seq recomputed from released files", worst_s < EXACT, f"max diff {worst_s:.2e}")
            pvl = sorted(round(r["tv_v"], 9) for r in rows[m])
            rvl = sorted(round(a, 9) for _, a, _ in rm)
            add(f"{m}: per-pair tv_v multiset equals released files", pvl == rvl, "")
        for key, mine in (("mean_tv_v", st["mean_tv_v"]), ("mean_tv_seq", st["mean_tv_seq"]),
                          ("mean_tv_resampled_v", st["mean_tv_resampled_v"]), ("D", st["D"]),
                          ("gap_seq_minus_v", st["gap"]), ("share_explained", st["share"])):
            add(f"{m}: {key} recomputed from pairs", sm.get(key) is not None and abs(sm[key] - mine) < EXACT,
                f"{mine} vs {sm.get(key)}")
        add(f"{m}: identity D = mean_tv_seq - mean_tv_resampled_v",
            abs(sm.get("D", 9) - (sm.get("mean_tv_seq", 0) - sm.get("mean_tv_resampled_v", 0))) < EXACT, "")
        lo, hi = sm.get("D_ci95", [9, -9])
        add(f"{m}: interval contains D", lo <= sm.get("D", 9) <= hi, f"[{lo}, {hi}]")
        if not expect_control:
            add(f"{m}: ordering V below Seq (Table 1a)", st["mean_tv_v"] < st["mean_tv_seq"], "")
        if summary.get("key_order_diffs", {}).get(m) is None:
            add(f"{m}: key-order audit count present", False, "")

    if len(per_model) == len(MODELS):
        pooled = sum(st["D"] for st in per_model.values()) / len(MODELS)
        sp = summary["pooled"]
        add("pooled D = mean of 5 per-model D", abs(sp["D"] - pooled) < EXACT, f"{pooled} vs {sp['D']}")
        add("pooled D = mean of summary per-model D",
            abs(sp["D"] - sum(summary["models"][m]["D"] for m in MODELS) / 5) < EXACT, "")
        add("summary cluster count", summary.get("clusters") == 335, str(summary.get("clusters")))
        (blo, bhi), per_ci = bootstrap(per_model)
        rlo, rhi = sp["D_ci95"]
        add("pooled bootstrap interval reproduced by an independent bootstrap",
            abs(blo - rlo) < BOOT_TOL and abs(bhi - rhi) < BOOT_TOL, f"mine [{blo:.5f}, {bhi:.5f}] vs [{rlo:.5f}, {rhi:.5f}]")
        worst = max(max(abs(per_ci[m][0] - summary["models"][m]["D_ci95"][0]), abs(per_ci[m][1] - summary["models"][m]["D_ci95"][1])) for m in MODELS)
        add("per-model bootstrap intervals reproduced", worst < BOOT_TOL, f"max bound diff {worst:.5f}")
        add("half-width identity", abs(sp["ci95_halfwidth"] - (rhi - rlo) / 2) < EXACT, "")
        v = verdict(rlo, rhi)
        word = {"gap": "gap remains", "tie": "tie", "sampling beats V": "sampling beats", "inconclusive": "inconclusive"}[v]
        add("verdict follows the protocol margin rule", word in sp["verdict"], f"rule gives '{v}', summary says '{sp['verdict']}'")
        if expect_control:
            add("positive control lands in the tie band", v == "tie", v)
        else:
            add("H1 target: pooled lower bound above 0.015", rlo > MARGIN, str(rlo))
        return checks, {"pooled_D": pooled, "pooled_ci95_independent": [blo, bhi],
                        "per_model_D": {m: per_model[m]["D"] for m in MODELS}}
    return checks, {}


def own_resampled_means():
    """Recompute model-level mean of tv_resampled_v with an independent RNG (pure Python)."""
    rng = random.Random(20261202)
    out = {}
    for m in MODELS:
        per_c = defaultdict(list)
        for ds in DATASETS:
            for task in TASKS:
                vf, sf = group_files(ds, "express_distribution", m, task), group_files(ds, "sequence", m, task)
                for g in sorted(set(vf) & set(sf)):
                    with open(vf[g]) as f:
                        vd = json.load(f)
                    with open(sf[g]) as f:
                        sd = json.load(f)
                    for qid, v in vd.items():
                        s = sd.get(qid)
                        if s is None:
                            continue
                        vm, vh = v.get("avg_actual_results") or {}, v.get("expected_results") or {}
                        if not (vm and vh and (s.get("avg_actual_results") or {}) and (s.get("expected_results") or {})):
                            continue
                        keys = list(vm)
                        w = [max(float(vm[k]), 0.0) for k in keys]
                        tot = sum(w)
                        if tot <= 0:
                            continue
                        acc = 0.0
                        for _ in range(200):
                            draw = rng.choices(keys, weights=w, k=30)
                            hist = {k: draw.count(k) / 30 for k in keys}
                            acc += tv(hist, vh)
                        per_c[f"{ds}:{qid}"].append(acc / 200)
        cm = [sum(v) / len(v) for v in per_c.values()]
        out[m] = sum(cm) / len(cm)
    return out


def corrupt(pairs, summary, kind):
    p, s = copy.deepcopy(pairs), copy.deepcopy(summary)
    if kind == "reorder":
        a = next(i for i, r in enumerate(p) if r["model"] == MODELS[1])
        b = next(i for i, r in enumerate(p) if r["model"] == MODELS[1] and r["cluster"] != p[a]["cluster"]
                 and abs(r["tv_seq"] - p[a]["tv_seq"]) > 1e-6)
        p[a]["tv_seq"], p[b]["tv_seq"] = p[b]["tv_seq"], p[a]["tv_seq"]
    elif kind == "score change":
        p[5]["tv_v"] += 0.01
    elif kind == "summary score change":
        s["pooled"]["D"] += 0.001
    elif kind == "membership change":
        drop = p[0]["cluster"]
        p = [r for r in p if not (r["model"] == p[0]["model"] and r["cluster"] == drop)]
    elif kind == "membership swap to dev slice":
        p[0]["cluster"] = "opinionqa:" + p[0]["cluster"].split(":", 1)[1]
    elif kind == "label flip (model)":
        i = next(i for i, r in enumerate(p) if r["model"] == MODELS[0])
        p[i]["model"] = MODELS[4]
    elif kind == "label flip (verdict)":
        s["pooled"]["verdict"] = "tie: sampling noise accounts for the gap"
    return p, s


def main():
    names = [a for a in sys.argv[1:] if not a.startswith("--")]
    out_name = names[0] if names else "run-1"
    out_path = os.path.join(PKG, "results", f"{out_name}-validation.json")
    if os.path.exists(out_path):
        sys.exit(f"refusing to overwrite {out_path}")
    runs = {"run-1": False, "run-positive-control-a1": True, "run-rerun-a1": False}
    inputs = {}
    for r in runs:
        for f in ("pairs.jsonl", "summary.json"):
            rel = f"results/{r}/{f}"
            inputs[rel] = sha256(os.path.join(PKG, rel))
    raw = {m: raw_pairs(m) for m in MODELS}

    checks, recomputed = [], {}
    with open(os.path.join(PKG, "results", "freeze.json")) as f:
        seal = json.load(f)
    for rel, h in seal["files"].items():
        checks.append({"name": f"seal hash {rel}", "ok": sha256(os.path.join(PKG, rel)) == h, "detail": ""})

    loaded = {}
    for r, ctl in runs.items():
        pairs = load_pairs(os.path.join(PKG, "results", r, "pairs.jsonl"))
        with open(os.path.join(PKG, "results", r, "summary.json")) as f:
            summary = json.load(f)
        loaded[r] = (pairs, summary)
        c, rec = check_run(pairs, summary, raw, ctl)
        checks += [{**x, "name": f"{r}: {x['name']}"} for x in c]
        recomputed[r] = rec
        checks.append({"name": f"{r}: seed recorded", "ok": summary.get("seed") == (20261203 if r == "run-rerun-a1" else 20261202),
                       "detail": str(summary.get("seed"))})

    own = own_resampled_means()
    s1 = loaded["run-1"][1]
    for m in MODELS:
        diff = abs(own[m] - s1["models"][m]["mean_tv_resampled_v"])
        checks.append({"name": f"run-1: {m}: mean tv_resampled_v reproduced by independent resampling",
                       "ok": diff < RESAMPLE_MODEL_TOL, "detail": f"mine {own[m]:.5f}, diff {diff:.5f}"})
    recomputed["independent_mean_tv_resampled_v"] = own

    p1, s1 = loaded["run-1"]
    corruption_tests = []
    for kind in ("reorder", "score change", "summary score change", "membership change",
                 "membership swap to dev slice", "label flip (model)", "label flip (verdict)"):
        cp, cs = corrupt(p1, s1, kind)
        c, _ = check_run(cp, cs, raw, False)
        failed = [x["name"] for x in c if not x["ok"]]
        corruption_tests.append({"name": kind, "rejected": bool(failed), "failed_checks": failed[:4]})

    clean_ok = all(x["ok"] for x in checks)
    record = {
        "validator": "validate/validate_run.py",
        "label": "separately implemented local validation",
        "inputs": inputs,
        "released_outputs": f"{REPO} at commit 36869b56b214b5ddce13dc234d62b4cbce3706cd",
        "tolerances": {"exact": EXACT, "bootstrap_bound": BOOT_TOL, "resampled_model_mean": RESAMPLE_MODEL_TOL},
        "passed": clean_ok and all(t["rejected"] for t in corruption_tests),
        "checks_total": len(checks),
        "checks_failed": sum(not x["ok"] for x in checks),
        "checks": checks,
        "corruption_tests": corruption_tests,
        "recomputed": {"primary_endpoint": recomputed["run-1"].get("pooled_D"), **recomputed},
    }
    if "--dry" not in sys.argv:
        with open(out_path, "x") as f:
            json.dump(record, f, indent=1)
    print(json.dumps({"passed": record["passed"], "checks_total": len(checks), "checks_failed": record["checks_failed"],
                      "corruption": {t["name"]: t["rejected"] for t in corruption_tests},
                      "primary": record["recomputed"]["primary_endpoint"]}, indent=1))
    for x in checks:
        if not x["ok"]:
            print("FAIL", x["name"], x["detail"])


if __name__ == "__main__":
    main()
