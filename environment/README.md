# Environment for study-035

Fresh machine setup (macOS or Linux, no Docker, no network beyond the first fetch):

1. Install uv (https://docs.astral.sh/uv/) and make sure a CPython 3.12 or newer is available; uv picks one.
2. From this directory run `uv sync`. It reads `pyproject.toml` and `uv.lock` and creates `.venv` with pytest 8.4.2. The simulator itself needs only the standard library.
3. Fetch the input trace: `git clone https://github.com/cmu-snap/Delayed-Hits` and check out commit 450e6f0d1b44229f37838709cf99094634efb300, placed at `../../../cache/study-035/Delayed-Hits` relative to the package (the path in `scripts/common.py`). Check `sha256sum data/trace.csv` against 1e4c512925a1eec51fba18d0bca09e96a6cbcdf8d069a39475233983171cd400.
4. Run the tests from the package root: `environment/.venv/bin/pytest -q tests`.
5. The baseline runner (`scripts/run_baseline.py`) and the sealed evaluation runner (`scripts/run_evaluation.py`) both refuse to overwrite their outputs; the evaluation runner also refuses to start unless `results/freeze.json` matches.
