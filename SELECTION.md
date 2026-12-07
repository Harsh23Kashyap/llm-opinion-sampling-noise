# Paper selection

Quick depth: two candidates shortlisted. Candidate 1 passed the feasibility gate, so candidate 2 was not gated in full.

## Candidate 1: Benchmarking Distributional Alignment of Large Language Models

- Venue and year: arXiv 2411.05403v1, 8 Nov 2024 (cs.CL)
- Authors: Nicole Meister, Carlos Guestrin, Tatsunori Hashimoto. Guestrin is author 2 of 3. Affiliation: the faculty group page lists Nicole Meister as "PhD student, co-advised by Tatsu Hashimoto" in Guestrin's group at Stanford.
- Open access: https://arxiv.org/abs/2411.05403 (PDF and LaTeX source bundle)
- Code: https://github.com/nicolemeister/benchmarking-distributional-alignment, commit 36869b56b214b5ddce13dc234d62b4cbce3706cd. License: none. The repository has no LICENSE file (checked in a shallow clone). Its code stays in private/ and the scoring mechanism gets a fresh reimplementation.
- Data: the repository ships the preprocessed human distributions (OpinionQA 100-question subset, NYT Book Opinions, GlobalOpinionQA 100-question subset) and 628 files of released model outputs under results/. GlobalOpinionQA on Hugging Face (Anthropic/llm_global_opinions) is CC-BY-NC-SA-4.0. OpinionQA derives from Pew surveys via the OpinionQA release; no license file was found at tatsu-lab/opinions_qa (raw LICENSE returned 404). NYT Book Opinions was collected by the authors and has no stated license. Use: local re-scoring only, with only aggregate numbers in public files.
- Feasibility gate:
  - Authorship: pass (arXiv author list, group page)
  - Access: pass (arXiv PDF and source)
  - Artifact: pass for re-scoring (released model distributions plus human ground truth); generating new outputs needs OpenAI and Anthropic API keys, so that is out of scope
  - Data: pass, with the license caveats above
  - Compute fit: pass. The primary result (Table 1a, mean total variation per model and expression method) is recomputed from released outputs with numpy and pandas on a CPU. Estimate: under 5 minutes per run including the 1000-sample bootstrap, so under 15 minutes with the clean rerun (estimate, not yet run)
  - Scale: pass; full scale, nothing shrunk
- Substance scores: scientific value 22/30, centrality 18/25 (Guestrin is the middle author; the work comes from his group), headroom 15/20 (log-probability versus verbalized gap and the temperature-scaling choice are open to a controlled re-test on released outputs), scale invariance 15/15 (re-scoring needs no model), application and fit 7/10 (LLM evaluation matches his HAI and LLM work; less direct to LIME or XGBoost). Total 77/100.

## Candidate 2: Optimizing generative AI by backpropagating language model feedback

- Venue and year: Nature, 2025, DOI 10.1038/s41586-025-08661-4
- Authors: not verified, because candidate 1 passed first.
- Feasibility gate: not evaluated (candidate 1 passed first).
- Substance scores: not scored.

## Chosen paper

Chosen paper: Benchmarking Distributional Alignment of Large Language Models (arXiv 2411.05403v1). It passed the gate first, its primary result can be recomputed from released outputs on a CPU with pip-installable tools, and it needs no model inference.
