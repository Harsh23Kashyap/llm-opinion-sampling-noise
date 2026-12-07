# Findings

Paper: Meister, Guestrin, Hashimoto, "Benchmarking Distributional Alignment of Large Language Models", arXiv 2411.05403v1. Question: how much of the gap between verbalized distributions (V) and 30-token sampled sequences (Seq) in Table 1 is sampling noise from drawing only 30 answers? Evidence label for every number below: released-output replay, rescored on the released outputs at commit 36869b5 with our own scorer. No new model generation.

## Primary result

- Cohort: 335 question clusters (235 NYT Book Opinions, 100 GlobalOpinionQA), persona and few-shot steering, 2480 (group, question, steering) pairs per model, 5 models.
- D is the Seq TV minus the expected TV of a 30-draw histogram sampled from the same model's V. Pooled over the 5 models, D = 0.0390, 95% cluster bootstrap interval [0.0353, 0.0430] (2000 resamples of 335 clusters).
- The lower bound is above the preregistered margin of 0.015, so the protocol verdict is "gap remains after sampling noise". The interval half-width is 0.0039, inside the precision floor of 0.0125.
- Per model D: GPT-3.5-Turbo -0.018 [-0.026, -0.011], GPT-4 0.012 [0.004, 0.021], Claude 3 Haiku 0.022 [0.015, 0.029], Claude 3 Opus 0.117 [0.109, 0.126], Llama 3 70B 0.062 [0.055, 0.069].
- For GPT-3.5-Turbo, Seq is closer to the human distribution than its own resampled V (D below zero), so its raw V to Seq gap of 0.009 is smaller than the noise a 30-draw sample would add.

## Control beside it

- Raw gap (Seq TV minus V TV, the paper's comparison) on the same 335 clusters: pooled 0.064; per model 0.009 (GPT-3.5-Turbo), 0.042 (GPT-4), 0.047 (Haiku), 0.132 (Opus), 0.089 (Llama 3 70B). V is below Seq for 5 of 5 models, the same ordering as Table 1a.
- Share of the raw gap that 30-draw resampling explains: 0.71 for GPT-4, 0.54 for Haiku, 0.31 for Llama 3 70B, 0.11 for Opus; above 1 (2.99) for GPT-3.5-Turbo. Pooled, resampling accounts for 0.025 of the 0.064 raw gap, about 39%.
- Positive control (Seq replaced by one 30-draw sample from V): pooled D = -0.0002 [-0.0016, 0.0012], within the 0.015 margin, so the estimator returns a tie when the noise is the whole story.

## Checks that passed

- Rerun with seed 20261203: pooled D 0.0391, 0.0001 from run 1 (tolerance 0.003), same verdict.
- Clean rerun in the same locked environment with bytecode off: 3 of 3 same-seed runs give identical summaries and byte-identical per-pair files.
- Separately written validator: 278 of 278 checks pass, 7 of 7 planted corruptions rejected.
- Key-order audit on the cohort: 0 pairs where stored-order TV differs from key-matched TV, for 5 of 5 models.

## What failed or went wrong

- On the development slice (OpinionQA, persona), 1 of 5989 per-question TVs in the released lists does not match ours: for Llama 3 70B, Republican, question NEIGHINTERA_W32, the released scorer pairs options by stored order (B, C, D, G, A, E, F against A to G) and reports 0.3395; key-matched TV is 0.2768.
- The first launch of the positive control and the seed rerun passed their flags inside the run name, so both ran the primary analysis again. They are kept and count only as same-seed reruns; the corrected runs are documented in AMENDMENT-1.md.

## Limits

- Pairs where V is all zero have no defined resampled TV. The runner skips them in the resampled mean while their V TV (0.5) and Seq TV still count. This rule is not in PROTOCOL.md. It affects 139 of 2480 Opus pairs, 5 Llama 3 70B pairs, 1 GPT-3.5-Turbo pair, 1 Haiku pair and 0 GPT-4 pairs. The Opus D of 0.117 is the number most exposed to it. The positive control drops those pairs instead (Opus 2341 pairs).
- Claims cover these 5 models, 2 datasets (NYT Book Opinions, GlobalOpinionQA) and 2 steering methods at the released 30-token Seq length. OpinionQA was used only as the development slice and is not in the cohort, so the numbers here are not Table 1 numbers.
- The human-side discretization floor (0.115 in the paper) is cited, not recomputed.

## Unrun

- Sensitivity run that drops all-zero V pairs from every term for every model in the primary analysis (no command written yet; it needs an amendment and a new run name).
- Other Seq lengths, newer models and regenerated outputs: out of scope, not run.
- The paper's Majority Vote figure (0.707 in the text, 0.712 in the table) was not resolved.
