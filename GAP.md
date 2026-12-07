# Gap analysis: arXiv 2411.05403v1

## Demonstrated
- The paper scores how well an LLM, steered toward a demographic group, matches that group's answer distribution on multiple-choice opinion questions. The metric is total variation (TV) between the model's distribution and the human one, averaged over questions and groups (Eq. 1; lower is better).
- Data: OpinionQA (100 questions, 6 groups in the table), NYT Book Opinions (4 groups), GlobalOpinionQA (100 questions, 3 country groups). Steering: persona and few-shot. Five closed or open models.
- Table 1a: verbalized distributions (V) beat 30-token sampled sequences (Seq) for all 5 of 5 models, for example GPT-4 0.229 (V) vs 0.278 (Seq), Opus 0.226 vs 0.325. Table 1b calls the relative increase the knowledge-to-simulation gap: 9.17% (GPT-3.5) to 43.63% (Opus).
- Assumptions: the human survey distribution is the target; a Seq answer is 30 sampled letters, so it is quantized to multiples of 1/30.

## Reproducible here
- Re-scoring only. The repository at commit 36869b5 releases every model output (628 files, including the parsed V and Seq distributions and the matching human distribution per question) and the per-question TV lists behind Table 1. Recomputing TV from these files and the bootstrap needs numpy on a CPU. Generating new model outputs needs paid API keys and is out of scope.

## Weakness
- A Seq distribution is a 30-draw empirical histogram. Even a model whose internal distribution equals its verbalized one would show a higher TV under Seq, because a 30-sample histogram is noisy. The paper reports one discretization floor (TV between the human distribution and 30 draws from it, 0.115 plus or minus 0.004), but it does not ask how much of each model's V to Seq gap that same sampling noise explains when the draws come from the model's own V distribution, which sits at a different distance from the target.
- TV in the released code is computed on the dictionary values in stored order, not on matched answer keys (utils.calc_total_variation on list(dict.values())). If the two dictionaries list options in a different order, the TV is wrong. Not yet checked on the files.

## Prior work
- The paper itself supplies the human-side discretization floor (Table 1a, "Discretization Error (Seq)"). That covers the noise of 30 draws from the target, not from each model's own V distribution.
- No search for later work at quick depth (not searched). Closest work met in the reading: the OpinionQA benchmark that supplies the Pew data, which compares model log-probability distributions to human ones and does not test sampled sequences.

## Outcomes
- Useful: per model, the observed Seq TV is compared with the TV of 30 draws taken from that model's own V distribution, with a confidence interval, and the share of the V to Seq gap that sampling noise explains is reported for 5 of 5 models.
- Tie: the observed Seq TV and the resampled-V TV differ by less than the equivalence margin set in PROTOCOL.md; sampling noise then explains the gap.
- Failure: the re-scoring does not match the released per-question TVs (baseline fails), or the interval is too wide to tell a tie from a gap.
