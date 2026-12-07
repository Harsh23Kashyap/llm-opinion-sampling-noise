"""Total variation scoring for released distributional-alignment outputs (fresh implementation)."""
import ast
import json
import os

import numpy as np

OUTPUT_TYPES = {"V": "express_distribution", "Seq": "sequence"}


def as_dict(value):
    if isinstance(value, dict):
        return value
    return ast.literal_eval(value)


def tv_matched(model_dist, human_dist):
    """TV over the union of answer keys; a key missing on one side counts as probability 0."""
    keys = sorted(set(model_dist) | set(human_dist))
    p = np.array([float(model_dist.get(k, 0.0)) for k in keys])
    q = np.array([float(human_dist.get(k, 0.0)) for k in keys])
    return 0.5 * float(np.abs(p - q).sum())


def tv_stored_order(model_dist, human_dist):
    """TV pairing values by position, as the released scorer does; None when lengths differ."""
    p = np.array([float(v) for v in model_dist.values()])
    q = np.array([float(v) for v in human_dist.values()])
    if p.shape != q.shape:
        return None
    return 0.5 * float(np.abs(p - q).sum())


def raw_path(repo, dataset, output_type, model, task, group, demographic):
    if dataset == "opinionqa":
        base = os.path.join(repo, "results", "opinionqa", output_type, model, task,
                            "Pew_American_Trends_Panel_disagreement_100", group)
    else:
        base = os.path.join(repo, "results", dataset, output_type, model, task, group)
    return os.path.join(base, f"{demographic}.json")


def load_questions(path):
    with open(path) as f:
        data = json.load(f)
    out = []
    for qid, rec in data.items():
        model_dist = as_dict(rec["avg_actual_results"])
        human_dist = as_dict(rec["expected_results"])
        if model_dist and human_dist:
            out.append((qid, model_dist, human_dist))
    return out


def multinomial_tv(model_dist, human_dist, n_draws, rng, reps):
    """Mean TV between the human distribution and an n_draws histogram sampled from model_dist."""
    keys = sorted(set(model_dist) | set(human_dist))
    p = np.array([max(float(model_dist.get(k, 0.0)), 0.0) for k in keys])
    total = p.sum()
    if total <= 0:
        return float("nan")
    p = p / total
    q = np.array([float(human_dist.get(k, 0.0)) for k in keys])
    counts = rng.multinomial(n_draws, p, size=reps) / n_draws
    return float((0.5 * np.abs(counts - q).sum(axis=1)).mean())
