# Environment

1. Install uv (https://docs.astral.sh/uv/).
2. `cd environment && uv sync` creates `.venv` from uv.lock (Python 3.12, numpy 2.1.3, pandas 2.2.3, pytest 8.3.4).
3. Clone the released outputs at the pinned commit into the shared cache:
   `git clone https://github.com/nicolemeister/benchmarking-distributional-alignment cache/repos/benchmarking-distributional-alignment && git -C cache/repos/benchmarking-distributional-alignment checkout 36869b56b214b5ddce13dc234d62b4cbce3706cd`
   The repository has no license; use it locally only.
4. Tests: `.venv/bin/python -m pytest -q ../tests`.
5. Runs go through the toolkit lock: `cd toolkit && python3 -m prt heavy -- <pkg>/environment/.venv/bin/python <pkg>/src/runner.py <run name>`.
