# Amendment 1: positive control and rerun invoked with the flags folded into the run name

Date: 2026-12-02. PROTOCOL.md and the sealed files are unchanged.

## What happened
The positive control and the clean rerun were launched from a zsh loop as `run_extension.py $r` with `r="run-positive-control --positive-control"` and `r="run-rerun --seed 20261203"`. zsh does not split an unquoted variable into words, so the runner received one argument each. It used the whole string as the run name, saw no `--positive-control` flag and no `--seed`, and ran the primary analysis again with seed 20261202.

## Evidence kept
- `results/run-positive-control --positive-control/` and `results/run-rerun --seed 20261203/`, each with progress.jsonl, summary.json and pairs.jsonl.
- Receipts `results/receipts/run-positive-control --positive-control.json.gz` and `results/receipts/run-rerun --seed 20261203.json.gz`; each records `cmd` with the single folded argument, return code 0.
- Both summaries give pooled D 0.03900 with interval [0.03528, 0.04302], the same as run-1. They count only as a same-seed rerun of run-1 (the protocol's first rerun check: same seed, identical summary). They are not the positive control and not the seed-20261203 rerun.

## Correction
Run each command with separate arguments under new run names, so no existing directory is touched:
- `run_extension.py run-positive-control-a1 --positive-control`
- `run_extension.py run-rerun-a1 --seed 20261203`

Both go through `python3 -m prt heavy --` with a receipt per call, as before. No analysis choice changes.
