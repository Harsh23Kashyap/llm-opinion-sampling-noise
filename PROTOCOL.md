# Protocol: how much of the knowledge-to-simulation gap is 30-draw sampling noise

## Status at registration
UNRUN; locally frozen on 2026-12-02 by `python3 -m prt seal` (results/freeze.json). Only the development slice has been scored (results/exposure-ledger.md).

## Question
Table 1 of arXiv 2411.05403v1 reports that sampled 30-token sequences (Seq) align worse with human opinion distributions than verbalized distributions (V) for 5 of 5 models. How much of that V to Seq gap would appear even if each model sampled exactly from its own verbalized distribution?

## Hypothesis
A Seq distribution is a 30-draw histogram, so its total variation (TV) to the target carries multinomial noise. Let D = observed Seq TV minus the expected TV of a 30-draw histogram sampled from the same model's V distribution, for the same question and group. H1: pooled over the 5 models, D is above the equivalence margin of 0.015, so a gap remains after sampling noise. Development slice estimate: pooled D 0.037 (per model 0.008 to 0.066), with sampling noise accounting for 33% to 64% of the gap for 4 of 5 models.

## Data
Released outputs at commit 36869b56b214b5ddce13dc234d62b4cbce3706cd of https://github.com/nicolemeister/benchmarking-distributional-alignment: parsed V (express_distribution) and Seq (sequence) distributions with the matching human distribution per question, for GPT-3.5-Turbo-0125, GPT-4, Claude 3 Haiku, Claude 3 Opus and Llama 3 70B. No new generation.

## Evaluation cohort
- Rule, fixed now: NYT Book Opinions and GlobalOpinionQA, persona (task1) and few-shot (task3_easy_hard) steering, every (group, demographic) file present for both V and Seq, every question with a non-empty model and human distribution in both files. Independent unit: the question (cluster key dataset plus question id); 235 NYT plus 100 GlobalOpinionQA = 335 clusters.
- Development slice used before the seal: OpinionQA, persona steering, 5 models, 599 (group, question) pairs per model over 100 questions. It is not part of the cohort. OpinionQA few-shot is left unused, which keeps the whole of OpinionQA out of the evaluation.
- Smallest cohort that clears the precision floor: the largest development standard deviation of per-question D is 0.116 (Llama 3 70B); a 95% half-width of at most 0.0125 per model needs (1.96 x 0.116 / 0.0125)^2 = 331.5, so 332 clusters. NYT plus GlobalOpinionQA gives 335, so nothing is dropped.

## Methods
- TV on key-matched answer options (src/tvscore.py); a key missing on one side counts as 0; questions with an empty human distribution are skipped, as in the released lists.
- Resampled V: normalize the V distribution (negative values clipped to 0), draw 200 multinomial histograms of 30 answers, average their TV to the human distribution.
- Per model, per cluster: mean over groups and tasks of tv_v, tv_seq, tv_resampled_v; D = tv_seq minus tv_resampled_v.
- Runner: src/runner.py, run name `run-1`. It checks the seal, refuses an existing run directory, writes progress.jsonl, summary.json and pairs.jsonl.

## Control
The paper's own comparison on the same cohort and clusters: Seq TV minus V TV (the raw gap), reported next to D, plus the share of the gap that resampling explains, (tv_resampled_v minus tv_v) / (tv_seq minus tv_v). The paper's human-side discretization floor (0.115) is cited, not recomputed.

## Primary endpoint
Pooled D: the mean over the 5 models of per-model mean D over clusters, with a 95% cluster bootstrap interval. Numerical target for H1: lower bound above 0.015.

## Analysis plan
- Independent unit: question cluster; groups and steering methods within a question are averaged before resampling.
- Bootstrap: 2000 resamples of the 335 clusters, the same draw for all 5 models; percentile interval. Seed 20261202 for the multinomial draws and the bootstrap.
- Minimum detectable effect: with a half-width of at most 0.0125, H1 is supported when pooled D is about 0.028 or more.
- Discordant-pair floor: not applicable (continuous endpoint). Analogous floor: each model must have at least 300 of 335 clusters scored, or the model is reported as incomplete.
- Equivalence margin for a tie: 0.015 TV. Tie: the whole interval lies within plus or minus 0.015. Gap remains: lower bound above 0.015. Sampling beats V: upper bound below minus 0.015. Anything else is inconclusive.

## Secondary measures
- Per-model D with intervals, the raw gap and the share explained.
- Mechanism check (positive control, run name `run-positive-control`, flag `--positive-control`): Seq is replaced by one 30-draw sample from V. The pooled D must fall within plus or minus 0.015 (tie). If it does not, the estimator is biased and the primary result is not interpreted.
- Key-order audit: count of (distribution, question) pairs where stored-order TV differs from key-matched TV.
- Ordering: V below Seq per model on the cohort, against Table 1a.

## Costs
CPU only, no API spend. The development slice (1 of 6 dataset-task cells, 5 models) ran well inside a 600 s timeout; the cohort is about 4 times larger. Estimate under 15 minutes for both runs (not timed).

## Rerun tolerance
Same seed: identical summary.json. A clean rerun with seed 20261203 must give a pooled D within 0.003 of run-1 and the same verdict.

## Failure handling
A crashed or partial run keeps its directory and logs; the fix is written up as AMENDMENT-<n>.md and a new run name is used. If the positive control fails, the primary is reported as not interpretable.

## Validation scope
Re-scoring of released outputs only. Claims cover these 5 models, these 2 datasets and these 2 steering methods at the released 30-token Seq length. No claim about other sequence lengths, newer models, or regenerated outputs.

## Unrun
- Primary run: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./src/runner.py run-1`
- Positive control: same command with `run-positive-control --positive-control`.
- Clean rerun: same command with `run-rerun --seed 20261203`.
