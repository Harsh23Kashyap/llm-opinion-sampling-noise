# validate

validate_run.py is a separately written validator. It does not import src/ or scripts/. It re-reads the released outputs, recomputes every per-cluster TV, count, mean, D and the bootstrap interval, checks the seal hashes, cohort split, seeds and verdicts of run-1 and its controls, and rejects 7 planted corruptions.

Usage: `python3 validate/validate_run.py [out_name] [--dry]`. It writes results/<out_name>-validation.json and refuses to overwrite it. Its REPO constant points at the local clone of the released outputs.
