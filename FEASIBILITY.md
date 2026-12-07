# Feasibility

- Hardware: this laptop, Apple Silicon, CPU only. No model inference, no API calls.
- Tools: uv 0.11.31 (Homebrew), CPython 3.12.13 (uv managed), numpy 2.1.3, pandas 2.2.3, pytest 8.3.4.
- Install commands used: `cd environment && uv lock && uv sync`. Lockfile: environment/uv.lock (sha256 37d2280f4879aa34f2094fd644f8ca830bc975bcb78073d26d1a8d6ab03fc248).
- Inputs: https://github.com/nicolemeister/benchmarking-distributional-alignment at commit 36869b56b214b5ddce13dc234d62b4cbce3706cd, shallow clone in the shared cache. results/eval_disagreement_bootstrapping.csv sha256 9fac419d425e18d4ea5683b325ef79c474c9563205d7ad9df0ab385ca9cea2d2. No license, so the clone stays out of public files; our scorer is written fresh.
- Preflight: 8 of 8 tests pass (results/baseline/pytest-pre-seal.log). The baseline replay over 60 rows and the power check each finished well inside the 600 s timeout (actual local execution; wall time not recorded).
- Not feasible here: regenerating model outputs (needs paid OpenAI and Anthropic keys).
