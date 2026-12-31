# Sampling noise in verbalized vs sampled opinion distributions

[Study website](https://harsh23kashyap.github.io/llm-opinion-sampling-noise/)

An independent study of "Benchmarking Distributional Alignment of Large Language Models" (Meister, Guestrin, Hashimoto, arXiv 2411.05403v1), rescored from the authors' released outputs.

## Question
Table 1 of the paper finds that a model's verbalized distribution (V) is closer to human opinions than 30 sampled answer sequences (Seq). How much of that gap is the noise of drawing only 30 answers?

## Finding
- Cohort: 335 question clusters (235 NYT Book Opinions, 100 GlobalOpinionQA), persona and few-shot steering, 2480 pairs per model, 5 models.
- D is Seq TV minus the expected TV of a 30-draw histogram sampled from the same model's V. Pooled D = 0.0390, 95% cluster bootstrap interval [0.0353, 0.0430] (2000 resamples). The lower bound is above the preregistered 0.015 margin, so a gap remains after sampling noise.
- Raw gap (Seq TV minus V TV) on the same clusters: 0.064 pooled. Resampling explains 0.025 of it, about 39%.
- Per model D: GPT-3.5-Turbo -0.018, GPT-4 0.012, Claude 3 Haiku 0.022, Claude 3 Opus 0.117, Llama 3 70B 0.062. For GPT-3.5-Turbo the raw gap of 0.009 is smaller than 30-draw noise.
- Control: with Seq replaced by one 30-draw sample from V, pooled D = -0.0002 [-0.0016, 0.0012], a tie.
- Full numbers are in FINDINGS.md; each number on the site maps to a claim in CLAIMS.md and claims.json.

## What was reproduced, extended and built
- Reproduced: per-question TVs on the OpinionQA persona development slice; 5988 of 5989 match the released lists by question id (BASELINE_FIDELITY.md). The one miss is a key-order pairing in the released scorer.
- Extended and measured: the 30-draw noise estimate D on a held-out cohort, under the protocol sealed in results/freeze.json (PROTOCOL.md, AMENDMENT-1.md).
- Checked: a separately written validator (278 of 278 checks pass, 7 of 7 planted corruptions rejected), a rerun with seed 20261203 (pooled D 0.0391), and a clean rerun that reproduces 3 of 3 same-seed runs byte for byte.
- Built: a static site (website/) with a cluster bench to pick a question cluster, compare two models, step through readings and export a reading that tools/check_export.py verifies.

## How to run
1. Environment: see environment/README.md (`cd environment && uv sync`, Python 3.12, numpy 2.1.3, pandas 2.2.3, pytest 8.3.4).
2. Released outputs: clone https://github.com/nicolemeister/benchmarking-distributional-alignment at commit 36869b56b214b5ddce13dc234d62b4cbce3706cd. src/runner.py and validate/validate_run.py read it from the path set in their REPO constant.
3. Tests: `environment/.venv/bin/python -m pytest -q tests` (8 tests).
4. Primary run, control and rerun: `environment/.venv/bin/python scripts/run_extension.py <new run name>`, with `--positive-control` or `--seed 20261203`. Runs refuse to overwrite an existing results folder.
5. Validator: `python3 validate/validate_run.py <new name>` writes results/<name>-validation.json; `--dry` prints without writing.
6. Site: `cd website && npm ci && npm run build && npm run check`, then `npm run preview` (binds 127.0.0.1).

## Evidence labels
Every result number is `released-output replay`. The validator is `separately implemented local validation`; the clean rerun is `clean rerun`; the site is `locally QA checked` (39 of 39 checks) and `awaiting deployment`.

## Limits
- Pairs whose V is all zero have no defined resampled TV. The runner skips them in the resampled mean while their V TV and Seq TV still count; PROTOCOL.md does not state this rule. It affects 139 of 2480 Opus pairs, 5 Llama 3 70B pairs, 1 GPT-3.5-Turbo pair, 1 Haiku pair and 0 GPT-4 pairs. No sensitivity run has measured the effect on the Opus D of 0.117.
- Scope: 5 models, 2 datasets, 2 steering methods, the released 30-token Seq length. OpinionQA was the development slice only, so these are not Table 1 numbers.
- The human-side discretization floor (0.115 in the paper) is cited, not recomputed. The paper's Majority Vote figure (0.707 in the text, 0.712 in the table) was not resolved.

## Licenses and credits
Our code is MIT (LICENSE). Data and upstream terms: DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md. The released outputs repository has no license, so none of its code is copied here.

Built by Harsh Kashyap.
An independent study of "Benchmarking Distributional Alignment of Large Language Models"; not affiliated with or endorsed by its authors.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
