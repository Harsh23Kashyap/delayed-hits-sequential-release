# scripts

- `common.py`: trace path (`../../cache/study-035/Delayed-Hits/data/trace.csv` from the package) and sha256, slice bounds, cache scale, relative improvement and the object bootstrap shared by both runners.
- `run_baseline.py`: development-slice baseline (lines 1 to 2,500) and the Section 2.4 toy example; writes `results/baseline/`.
- `run_evaluation.py`: the sealed evaluation (lines 2,501 to 5,000, Z = 5, 20, 100). It checks `results/freeze.json` first and refuses to overwrite `results/eval/evaluation.json`.

Both runners refuse to overwrite their outputs. Run them through the heavy-job queue as recorded in `PROTOCOL.md`.
