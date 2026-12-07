# Substance

## What an expert learns
On 335 NYT and GlobalOpinionQA questions, about 39% of the pooled gap between verbalized and 30-token sampled distributions is what a 30-draw sample from the verbalized distribution would add anyway; the remaining pooled gap of 0.039 [0.035, 0.043] is real, and it is carried mostly by Claude 3 Opus and Llama 3 70B, while GPT-3.5-Turbo's gap is fully inside the noise.

## Strongest objection
Opus drives the pooled result, and 139 of its 2480 pairs have an all-zero verbalized distribution that the runner drops from the resampled mean but keeps in the Seq and V means; that rule is not in the protocol, and no sensitivity run has checked how much of the Opus D of 0.117 depends on it.

## Auditor verdict
Accept (auditor, 2026-12-02). 12 of 12 claims trace to evidence; control is a tie and the rerun is within 0.0001. The all-zero V rule for 139 of 2480 Opus pairs is a stated, unmeasured limit, not a reason to park.
