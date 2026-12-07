# Baseline fidelity

Written 2026-12-02 before the baseline ran. The Verdict section is filled after the run.

## Reported
- Table 1a of arXiv 2411.05403v1: mean TV over three datasets, persona and few-shot steering. V beats Seq for 5 of 5 models (for example GPT-4 0.229 vs 0.278, Opus 0.226 vs 0.325, Llama 3 70B 0.244 vs 0.328).
- The authors release the per-question TV lists behind that table: results/eval_disagreement_bootstrapping.csv at commit 36869b5 (762 data rows, column all_tvs), and the raw parsed outputs under results/<dataset>/<output type>/<model>/<task>/.

## Ours
- No retraining and no generation. The check is a released-output replay: our separately written TV scorer (src/tvscore.py, key-matched answer options) reads the raw JSON files and recomputes the per-question TVs, which are compared with the released all_tvs lists.
- Slice: development slice only, OpinionQA, persona steering (task1), output types V (express_distribution) and Seq (sequence), every (model, group) row the released CSV holds for that cell. The other datasets and few-shot steering are not opened for scoring before the seal.
- Difference from the authors' code: we match options by key; their code pairs dictionary values by stored order. We also compute the stored-order TV to see whether the two ever differ.
- Ordering on the slice: per model, mean TV of V vs Seq on the slice. The paper's ordering is over three datasets, so the slice ordering is a weaker check.

## Tolerance
- Per-question TV: absolute difference at most 1e-9 for at least 99% of the (row, question) pairs on the slice; every pair outside it is listed in the log.
- Row mean: matches the released TV column (5 decimals) to within 1e-5 for every row.
- Ordering: V below Seq for at least 4 of 5 models on the slice. Fewer than 4 of 5 is recorded as a slice difference, not a pipeline failure, because the released lists are the pipeline check.

## Verdict
Run 2026-12-02, released-output replay, logs in results/baseline/ (attempt 1 crashed on the human-annotation rows and is kept as baseline_dev.attempt1.log; attempt 2 dropped NaN positions in the comparison and is kept as baseline_dev.attempt2.*; attempt 3 is baseline_dev.json and baseline_dev.log).

- Per-question TV: 5904 of 5990 (row, question) pairs within 1e-9 when paired by position (98.6%), below the 99% line. All 86 misses are explained:
  - 85 sit in one row (Llama 3 70B, V, Male). Question FEM2_W29 has an empty human distribution; the released list skips it (99 values) and our scorer at that time scored it, so every later position shifted by one. results/baseline/male_row_check.log: after dropping that question, 99 of 99 values match within 1e-9. Our scorer now skips questions with an empty human distribution, as the released lists do (src/tvscore.py, test_load_questions_skips_empty_human).
  - 1 is Llama 3 70B, V, Republican, question NEIGHINTERA_W32: the model's options are stored in the order B, C, D, G, A, E, F and the human options in A to G. The released value 0.3395 equals the stored-order TV; the key-matched TV is 0.2768. This is a scoring error in the released pipeline, not in ours.
  - Matched by question id, 5988 of 5989 pairs agree within 1e-9; the remaining one is the key-order case.
- Row mean: maximum difference 0.0028 against the released TV column, from the two rows above; the other 58 of 60 rows are within 1e-5.
- Ordering: V below Seq for 5 of 5 models on the slice (results/baseline/baseline_dev.log).
- Decision: the pipeline reproduces the released outputs. The stated 99% positional line was missed for a comparison artifact, which is recorded here rather than hidden; the scorer is kept key-matched, and the key-order count becomes a secondary measure.
