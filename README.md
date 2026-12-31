# Sequential release of delayed hits: does LRU-MAD's gain over LRU change?

[Study website](https://harsh23kashyap.github.io/delayed-hits-sequential-release/)

An independent study of "Caching with Delayed Hits" (Atre, Sherry, Wang, Berger, SIGCOMM 2020); not affiliated with or endorsed by its authors.

Built by Harsh Kashyap.

## The question
The paper's latency model releases all requests queued behind an in-flight fetch at once (batch release). Section 6 notes that many systems serve them one after another, which adds queueing delay. We asked whether LRU-MAD's relative latency improvement over LRU (RI) grows when queued delayed hits are released one per timestep (sequential release).

## The finding
On the held-out half of the artifact's example trace (2,500 requests to 931 objects, 6 cache entries) at Z = 20:

- Sequential release raised RI by delta = 0.0029, 95% object-bootstrap CI 0.0007 to 0.0055 (2,000 resamples). The sealed rule reads this as support for the hypothesis.
- Control, same slice and Z: RI = 0.0224 under batch release (the paper's rule) and 0.0253 under sequential release.
- 25 of 931 objects were discordant between the two policies.
- The effect is small, about one sixteenth of the planned minimum detectable effect of 0.046. It clears the sealed rule on one slice; it does not show an effect that matters in practice.
- Z = 5: delta 0.0018, CI -0.0006 to 0.0040 (tie). Z = 100: delta 0.0005, CI -0.0002 to 0.0019 (inconclusive, 17 discordant objects, below the floor of 20).

## What was reproduced, extended and built
- Reproduced (direction only): on the development slice (lines 1 to 2,500, 903 objects, 5 cache entries) LRU-MAD beat LRU at 3 of 3 Z values (RI 0.033, 0.051, 0.050 at Z = 5, 20, 100), the same direction as the paper's Figures 16 to 18. The Section 2.4 toy example matched the winning policy at 4 of 4 Z values, but 0 of 12 cell values were within 0.05 ms of the printed table.
- Extended: a sequential-release arm, sealed in `PROTOCOL.md` before the evaluation ran once.
- Built: `src/dhsim.py`, a standard-library Python reimplementation of the authors' C++ request path; a separate validator; and a static site with a latency bench, an evidence sheet and a JSON export.

## Run it
From this folder (macOS or Linux, Python 3.12 or newer, uv, Node 20 or newer):

```
cd environment && uv sync && cd ..
environment/.venv/bin/pytest -q tests                   # 12 tests
python3 validate/validate_eval.py                        # 44 checks, 6 planted corruptions
python3 website/tools/check_export.py qa/exports/delayed-hits-z20-vs-z5.json
cd website && npm ci && npm run build && npm run check && npm run preview
```

The trace comes from https://github.com/cmu-snap/Delayed-Hits at commit 450e6f0d1b44229f37838709cf99094634efb300; `environment/README.md` gives the expected path and sha256. The evaluation runner refuses to overwrite `results/eval/evaluation.json`; the clean rerun record is `results/rerun.json` (52 of 52 fields matched).

## Evidence labels
- `actual local execution`: baseline, evaluation (`results/eval/evaluation.json`).
- `locally frozen`: `results/freeze.json`, 9 files sealed before the run.
- `separately implemented local validation`: `results/eval-validation.json`, 44 of 44 checks passed.
- `clean rerun`: `results/rerun.json`.
- `locally QA checked`: `qa/qa-report.json`, 40 passed, 0 failed.
- `unrun`: cross-check against the authors' C++ binary, see `FINDINGS.md`.

## Limits
- One public trace of 5,000 requests and 1,606 objects. The paper's CDN, CAIDA and storage traces were not used.
- Z of 5 to 100 timesteps against the paper's thousands to millions; one fully associative set, not 64-way sets.
- The Python simulator has not been compared with the compiled C++ binary on the same trace.
- The object bootstrap ignores interaction between objects through the shared cache.
- The study tests a release rule the paper names as a limitation; it does not contradict the paper's batch-release results.

## Licenses and credits
Our code is MIT (`LICENSE`). The trace and the cited artifact are The Clear BSD License, Copyright (c) 2020 Carnegie Mellon University. See `DATA_AND_LICENSES.md` and `THIRD_PARTY_NOTICES.md`.
