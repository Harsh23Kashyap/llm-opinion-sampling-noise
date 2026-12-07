# Data and licenses

- Our code (src/, scripts/, tests/, validate/, website/ source): MIT, see LICENSE.
- Paper: Meister, Guestrin, Hashimoto, arXiv 2411.05403v1, https://arxiv.org/abs/2411.05403v1, under the license posted on arXiv. Cited, not redistributed.
- Released model outputs: https://github.com/nicolemeister/benchmarking-distributional-alignment at commit 36869b56b214b5ddce13dc234d62b4cbce3706cd. The repository has no license file. Nothing from it is copied into this release; results/ holds numbers we computed from those outputs (per-pair TVs, summaries, receipts). Codex clones it locally to rerun.
- GlobalOpinionQA: https://huggingface.co/datasets/Anthropic/llm_global_opinions, CC BY-NC-SA 4.0. Only aggregate distances appear; questions are shown by number.
- NYT Book Opinions: the authors' preprocessed dataset in the nytimes/ folder of the repository above, under the same no-license status. Only aggregate distances and book titles as cluster names appear.
- OpinionQA: source named in the repository README, https://worksheets.codalab.org/worksheets/0x6fb693719477478aac73fc07db333f69. No license file found. Used only as the development slice; not part of the published cohort.
- Python dependencies (environment/uv.lock): numpy 2.1.3 (BSD 3-Clause), pandas 2.2.3 (BSD 3-Clause), pytest 8.3.4 (MIT).
- Site build tools: Vite and TypeScript, see THIRD_PARTY_NOTICES.md.
