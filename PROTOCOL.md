# Protocol: does sequential release of delayed hits change LRU-MAD's gain over LRU?

## Status at registration
UNRUN; locally frozen on 2026-12-01 by `python3 -m prt seal` (results/freeze.json). The development slice was used for the baseline and the discriminating-power check (BASELINE_FIDELITY.md, results/exposure-ledger.md). The evaluation slice and the sequential-release arm have not been run.

## Question
The paper's simulator releases every queued delayed hit at once when a fetch completes (Section 6 names this as a limitation). If queued requests are instead served one per timestep, does LRU-MAD's relative latency improvement over LRU grow, shrink, or stay the same?

## Hypothesis
It grows. Each request queued behind a miss adds one timestep under sequential release, so the cost of a miss rises with the number of requests in its window. MAD ranks objects by that window delay and misses bursty objects less often than LRU, so it absorbs less of the added latency. Predicted: delta = RI(sequential) minus RI(batch) > 0 at Z = 20.

## Data
`data/trace.csv` from cmu-snap/Delayed-Hits at commit 450e6f0d1b44229f37838709cf99094634efb300 (Clear BSD License), sha256 1e4c512925a1eec51fba18d0bca09e96a6cbcdf8d069a39475233983171cd400, 5,000 requests, one per timestep, 1,606 objects. The paper's own traces are not public and are not used.

## Evaluation cohort
Rule fixed now: lines 2,501 to 5,000 of the trace (the held-out half), simulated from a cold cache with no warm-up. Lines 1 to 2,500 were the development slice and are not part of the evaluation. This is the smallest cohort available that still clears the precision floor at the primary Z (half-width bound 0.032 against a floor of 0.04, from the development slice); it is also the largest the public data allows, so no smaller cohort is considered.

## Methods
- Simulator: `src/dhsim.py`, Python reimplementation of the C++ request path (penalised insertions, miss cost Z, delayed hit cost T minus t plus 1, insertion at fetch completion, cache size round(max concurrent objects x 5 / 100), one fully associative set).
- Policies: LRU and LRU-MAD (Algorithm 1 records, payoff = (cumulative delay / windows) / (clk minus last access plus 1), evict the minimum; ties go to the earliest inserted entry).
- Arms: release = batch (paper) and release = sequential (k-th queued request waits k more timesteps; requests arriving after the fetch completes are hits).
- Z values: 20 (primary), 5 and 100 (secondary).
- Runner: `scripts/run_evaluation.py`, run once as `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_evaluation.py`. It checks the seal, refuses to overwrite `results/eval/evaluation.json`, and logs progress to `results/eval/progress.jsonl`.

## Control
LRU under the same release rule, same slice, same cache size and same Z. LRU is the base policy MAD modifies, so it has the same information except the window-delay record. The batch-release arm is the control for the release rule.

## Primary endpoint
delta at Z = 20, where RI = 1 minus (total latency of LRU-MAD) / (total latency of LRU) summed over all requests in the evaluation slice. Numerical target for support: the 95% CI of delta lies above 0.

## Analysis plan
- Independent unit: the object. Requests to one object are correlated, and objects interact only through the shared cache, which the bootstrap ignores (stated limitation).
- Clustering: object-level bootstrap, 2,000 resamples with replacement over objects, seed 20 + Z, percentile 95% CI. The same resampled objects enter both arms, so the comparison is paired.
- Minimum detectable effect: 0.046 at 80% power and two-sided 0.05, from the development-slice bound SE(delta) at most 0.0162 at Z = 20. Sample size is fixed by the data (2,500 requests).
- Discordant-pair floor: at least 20 objects whose batch totals differ between LRU and LRU-MAD (37 of 903 on the development slice). Below 20, the result is inconclusive.
- Equivalence margin for a tie: plus or minus 0.04 in delta.
- Precision floor: CI half-width at most 0.04 on either side; otherwise inconclusive.
- Classification (in the runner): CI above 0 supports; CI below 0 refutes; CI inside the margin is a tie; anything else is inconclusive.
- Mechanism check: total added latency (sequential minus batch) is lower for LRU-MAD than for LRU at Z = 20. A supporting delta with a failed mechanism check is reported as supporting the outcome but not the mechanism.
- The simulator is deterministic, so the only seed is the bootstrap seed.

## Secondary measures
delta, RI per arm and the mechanism check at Z = 5 and Z = 100; mean latency per arm and policy; added queueing latency per policy. Secondary results are descriptive and do not change the primary verdict.

## Costs
About 12 simulations of 2,500 requests and 6,000 bootstrap resamples; the baseline equivalent took 2.67 s. No GPU, no network, no paid service.

## Rerun tolerance
The simulator is deterministic and the bootstrap is seeded, so a rerun on the same inputs must reproduce every number in `results/eval/evaluation.json` exactly. Any difference is a bug to investigate, not noise.

## Failure handling
A crashed or interrupted run keeps its partial `results/eval/` directory and log. A correction is written as `AMENDMENT-1.md` with the reason, and the rerun writes to a new directory; the sealed files are not edited in place.

## Validation scope
Validated: simulator semantics against hand-computed cases and Algorithm 1 (`tests/test_dhsim.py`), runner refusal paths (`tests/test_runners.py`), and the paper's Section 2.4 ordering and LRU-MAD versus LRU direction on the development slice (BASELINE_FIDELITY.md). Not validated: equality with the authors' compiled C++ simulator on the same trace; the Section 2.4 absolute values (0 of 12 cells matched); any of the paper's own traces.

## Unrun
- The evaluation itself (command in Methods).
- Cross-check against the authors' simulator on a scratch copy, leaving the shared cache untouched: `command cp -R <workspace>/cache/study-035/Delayed-Hits /tmp/dh-build && cd /tmp/dh-build && sed -i '' 's/^add_subdirectory(belatedly)/# add_subdirectory(belatedly)/' CMakeLists.txt && mkdir -p build && cd build && cmake .. && make cache_lru cache_lru_aggdelay && ./bin/cache_lru --trace ../data/trace.csv --cscale 5 --zfactor 20 && ./bin/cache_lru_aggdelay --trace ../data/trace.csv --cscale 5 --zfactor 20`. This runs on the full 5,000-request trace, so compare it with a full-trace Python run, not with either slice.
- Candidates 2 and 3 in IDEAS.md (latency jitter, randomised eviction).
- Novelty search of later work.
