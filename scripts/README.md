# scripts

- run_extension.py: runs src/runner.py once and writes a gzip receipt to results/receipts/<run>.json.gz. It imports the toolkit from a path set at the top of the file.
- baseline_dev.py: replays the per-question TVs on the OpinionQA persona development slice (results/baseline/).
- power_dev.py: discriminating-power check on the development slice, used to size the cohort before the seal.
- male_row_check.py: checks whether the Male V row mismatch on the development slice is one dropped question shifting the released list.

Usage: `environment/.venv/bin/python scripts/<file>.py`; run_extension.py takes a run name and optional `--positive-control` or `--seed N`.
