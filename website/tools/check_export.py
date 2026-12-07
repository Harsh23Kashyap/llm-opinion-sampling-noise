"""Accept an exported cluster reading only if every value matches data.json and its provenance is current."""
import hashlib
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_CANDIDATES = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]


def fail(msg):
    print("FAIL", msg)
    sys.exit(1)


def main(path):
    exp = json.load(open(path))
    data_path = next((p for p in DATA_CANDIDATES if os.path.exists(p)), None)
    if not data_path:
        fail("no data.json next to the site")
    data = json.load(open(data_path))
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        fail("data.json does not match its own sha256")
    if exp.get("data_sha256") != data["data_sha256"]:
        fail("export data_sha256 differs from data.json")
    if exp.get("package_version") != data["package_version"] or exp.get("run") != data["run"]:
        fail("package version or run differs")
    ids = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= ids:
        fail("claim ids missing or unknown")
    cluster = next((c for c in data["clusters"] if c["id"] == exp.get("cluster_id")), None)
    if cluster is None:
        fail("unknown cluster id")
    if exp.get("cluster") != f"{cluster['source']}: {cluster['name']}":
        fail("cluster name differs")
    models = [m["model"] for m in cluster["models"]]
    if len(exp.get("compare", [])) != 2 or not set(exp["compare"]) <= set(models):
        fail("compare pair is not two known models")
    if [r["model"] for r in exp.get("readings", [])] != models:
        fail("readings do not list the cluster's models in order")
    for r, m in zip(exp["readings"], cluster["models"]):
        for k in ("pairs", "tv_v", "tv_seq", "tv_resampled_v"):
            if r[k] != m[k]:
                fail(f"{m['model']} {k} differs")
        want = None if m["tv_resampled_v"] is None else m["tv_seq"] - m["tv_resampled_v"]
        if (want is None) != (r["D"] is None) or (want is not None and not math.isclose(r["D"], want, abs_tol=1e-9)):
            fail(f"{m['model']} D is not Seq minus the 30-draw value")
    print(f"PASS export {exp['cluster_id']}: {len(models)} readings match data.json {data['data_sha256'][:12]}")


if __name__ == "__main__":
    main(sys.argv[1])
