"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import math
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


MODELS = [("gpt-3.5-turbo-0125", "GPT-3.5-Turbo"), ("gpt-4", "GPT-4"), ("anthropic_haiku", "Claude 3 Haiku"),
          ("anthropic_opus", "Claude 3 Opus"), ("llama3-70b", "Llama 3 70B")]


def nanmean(xs):
    xs = [x for x in xs if not math.isnan(x)]
    return sum(xs) / len(xs) if xs else None


def cluster_label(cluster, gv_index):
    source, name = cluster.split(":", 1)
    if source == "nytimes":
        return "NYT Book Opinions", name
    # GlobalOpinionQA question text is shown by number only.
    return "GlobalOpinionQA", f"Question {gv_index[cluster]}"


def project_results():
    """Per-cluster, per-model means of the three distances from the validated run-1 pairs, plus the run-1 model D values."""
    summary = json.load(open(os.path.join(PKG, "results", "run-1", "summary.json")))
    rows = [json.loads(line) for line in open(os.path.join(PKG, "results", "run-1", "pairs.jsonl"))]
    order, groups = [], {}
    for r in rows:
        if r["cluster"] not in groups:
            order.append(r["cluster"])
            groups[r["cluster"]] = {}
        groups[r["cluster"]].setdefault(r["model"], []).append(r)
    gv = [c for c in order if c.startswith("globalvalues:")]
    gv_index = {c: i + 1 for i, c in enumerate(gv)}
    order = sorted(order, key=lambda c: (not c.startswith("nytimes:"), gv_index.get(c, 0), c))
    clusters = []
    for i, c in enumerate(order):
        source, name = cluster_label(c, gv_index)
        models = []
        for key, label in MODELS:
            rs = groups[c][key]
            res = nanmean([r["tv_resampled_v"] for r in rs])
            models.append({"model": key, "label": label, "pairs": len(rs),
                           "skipped_resampled": sum(1 for r in rs if math.isnan(r["tv_resampled_v"])),
                           "tv_v": round(sum(r["tv_v"] for r in rs) / len(rs), 5),
                           "tv_seq": round(sum(r["tv_seq"] for r in rs) / len(rs), 5),
                           "tv_resampled_v": None if res is None else round(res, 5)})
        clusters.append({"id": f"c{i + 1:03d}", "source": source, "name": name, "models": models})
    model_d = [{"model": key, "label": label, "D": summary["models"][key]["D"]} for key, label in MODELS]
    return {"run": summary["run"], "clusters": clusters, "model_d": model_d,
            "pooled_D": summary["pooled"]["D"], "pooled_D_ci95": summary["pooled"]["D_ci95"], "margin": summary["pooled"]["margin"]}


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    data.update(project_results())
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
