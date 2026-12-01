# validate

`validate_eval.py` rechecks the sealed evaluation without importing `src/` or `scripts/`. It recomputes RI, delta, added queueing latency and the verdict at each Z from integer latency totals, checks the trace sha256, the receipt and the 9 sealed hashes, and runs 6 planted corruptions that it must reject. It writes `results/eval-validation.json`. Run: `python3 validate/validate_eval.py`.
