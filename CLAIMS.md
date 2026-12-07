# Claims

Every sentence and number planned for the site or the email. Machine copy with evidence pointers: claims.json.

- C1 (released-output replay): Pooled over 5 models and 335 question clusters, sampled sequences are 0.039 TV further from human opinions than a 30-draw sample of the model's own verbalized distribution, 95% interval 0.035 to 0.043.
  Evidence: results/run-1/summary.json#/pooled/D, results/run-1/summary.json#/pooled/D_ci95, results/run-1-validation.json#/passed
- C2 (released-output replay): The lower bound is above the preregistered 0.015 margin, so a gap remains after sampling noise.
  Evidence: results/run-1/summary.json#/pooled/D_ci95, results/run-1/summary.json#/pooled/verdict, results/freeze.json
- C3 (released-output replay): Per model, the gap left after noise is -0.018 for GPT-3.5-Turbo, 0.012 for GPT-4, 0.022 for Claude 3 Haiku, 0.117 for Claude 3 Opus and 0.062 for Llama 3 70B.
  Evidence: results/run-1/summary.json#/models/gpt-3.5-turbo-0125/D, results/run-1/summary.json#/models/gpt-4/D, results/run-1/summary.json#/models/anthropic_haiku/D, results/run-1/summary.json#/models/anthropic_opus/D, results/run-1/summary.json#/models/llama3-70b/D
- C4 (released-output replay): The raw gap the paper reports, sampled minus verbalized TV, is 0.064 pooled on the same clusters, and verbalized beats sampled for 5 of 5 models.
  Evidence: results/run-1/summary.json#/models/gpt-4/gap_seq_minus_v, results/run-1/summary.json#/models/anthropic_opus/gap_seq_minus_v
- C5 (released-output replay): 30-draw resampling explains 0.025 of the 0.064 pooled raw gap, about 39%.
  Evidence: results/run-1/summary.json#/models/gpt-4/mean_tv_resampled_v, results/run-1/summary.json#/models/gpt-4/mean_tv_v
- C6 (released-output replay): For GPT-3.5-Turbo the raw gap of 0.009 is smaller than the noise a 30-draw sample adds.
  Evidence: results/run-1/summary.json#/models/gpt-3.5-turbo-0125/gap_seq_minus_v, results/run-1/summary.json#/models/gpt-3.5-turbo-0125/D
- C7 (released-output replay): When sampled sequences are replaced by draws from the verbalized distribution, the estimator returns -0.0002, interval -0.0016 to 0.0012, a tie.
  Evidence: results/run-positive-control-a1/summary.json#/pooled/D, results/run-positive-control-a1/summary.json#/pooled/D_ci95
- C8 (clean rerun): A rerun with a second seed gives 0.0391, within 0.0001 of the first run, and a clean rerun reproduces 3 of 3 runs byte for byte.
  Evidence: results/rerun.json#/comparisons, results/run-rerun-a1/summary.json#/pooled/D
- C9 (separately implemented local validation): A separately written validator passes 278 of 278 checks and rejects 7 of 7 planted corruptions.
  Evidence: results/run-1-validation.json#/checks_total, results/run-1-validation.json#/corruption_tests
- C10 (released-output replay): In the released scores, 1 of 5989 per-question values on the OpinionQA development slice pairs answer options by stored order instead of by key, giving 0.3395 where the key-matched value is 0.2768.
  Evidence: results/baseline/baseline_dev.json, BASELINE_FIDELITY.md
- C11 (released-output replay): Limit: 139 of 2480 Opus pairs have an all-zero verbalized distribution and are left out of the resampled mean only; no sensitivity run has measured the effect.
  Evidence: results/run-1-validation.json#/checks
- C12 (released-output replay): Scope: 5 models, NYT Book Opinions and GlobalOpinionQA, persona and few-shot steering, at the released 30-token sequence length; no new generation.
  Evidence: PROTOCOL.md, results/run-1/summary.json#/cohort
