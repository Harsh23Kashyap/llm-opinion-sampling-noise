# Exposure ledger

What was opened for scoring before the seal, and why.

| Date | Data | Scope | Purpose |
|---|---|---|---|
| 2026-12-02 | results/eval_disagreement_bootstrapping.csv | header and first two rows printed; OpinionQA task1 rows of the 5 models scored | locate format; baseline replay |
| 2026-12-02 | OpinionQA task1 V and Seq raw JSON, 5 models | all 60 rows, per-question TV, resampled-V TV, D | baseline replay and discriminating-power check |
| 2026-12-02 | one OpinionQA task1 V file (GPT-4 Democrat) and one Seq file | first record printed | format |
| 2026-12-02 | nytimes and globalvalues GPT-4 task1 Seq files | question counts only (235, 100), no values | cohort size |
| 2026-12-02 | eval_utils.py, utils.py (compute_tv, calc_total_variation) | read | bootstrap unit and TV definition |

Not opened for scoring before the seal: any nytimes or globalvalues values, OpinionQA task3_easy_hard values. Table 1a means over all three datasets are public in the paper, so the V and Seq means of the evaluation cohort are partly known through the paper; the resampled-V term is not.
