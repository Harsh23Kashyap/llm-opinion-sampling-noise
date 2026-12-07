# src

- tvscore.py: total variation between two answer distributions, matched by answer key.
- runner.py: the sealed primary analysis (D per model, pooled D, cluster bootstrap). It refuses to start if the seal in results/freeze.json is broken or the run folder exists. Its REPO constant points at the local clone of the released outputs.

Run through scripts/run_extension.py, which keeps a receipt: `environment/.venv/bin/python scripts/run_extension.py <run name> [--positive-control] [--seed N]`.
